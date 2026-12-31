"""Janela principal do Bedrock Studio: tela inicial de gerenciamento de projetos."""

from __future__ import annotations

from PySide6.QtCore import QStandardPaths, Qt, QUrl, Signal
from PySide6.QtGui import QDesktopServices, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QStatusBar,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from core.project import Project
from core.project_manager import ProjectManager
from ui.dialogs import ProjectDialog
from ui.flow_layout import FlowLayout
from ui.widgets import ProjectCard
from ui.workspace import WorkspaceWindow


class ProjectsCanvas(QWidget):
    """Área da grade de projetos; clique no fundo deseleciona o projeto ativo."""

    background_clicked = Signal()

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.background_clicked.emit()
        super().mousePressEvent(event)


class BedrockStudioWindow(QMainWindow):
    def __init__(self, manager: ProjectManager, parent=None):
        super().__init__(parent)
        self.manager = manager
        self._selected_id: str | None = None
        self._cards: list[ProjectCard] = []
        self._workspace: WorkspaceWindow | None = None

        self.setWindowTitle("Bedrock Studio")
        self.setMinimumSize(900, 600)
        self.resize(1180, 760)

        self._build_ui()
        self._register_shortcuts()
        self.refresh()

    def _build_ui(self) -> None:
        central = QWidget()
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addWidget(self._build_sidebar())
        root.addWidget(self._build_content(), 1)
        self.setCentralWidget(central)

        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

    def _build_sidebar(self) -> QFrame:
        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(218)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(16, 22, 16, 16)
        layout.setSpacing(6)

        brand = QHBoxLayout()
        brand.setSpacing(11)
        mark = QLabel("B")
        mark.setObjectName("BrandMark")
        mark.setFixedSize(38, 38)
        mark.setAlignment(Qt.AlignmentFlag.AlignCenter)
        titles = QVBoxLayout()
        titles.setSpacing(1)
        name = QLabel("Bedrock Studio")
        name.setObjectName("BrandTitle")
        subtitle = QLabel("Ambiente de Addons")
        subtitle.setObjectName("BrandSubtitle")
        titles.addWidget(name)
        titles.addWidget(subtitle)
        brand.addWidget(mark)
        brand.addLayout(titles)
        layout.addLayout(brand)

        layout.addSpacing(22)
        section = QLabel("ESPAÇO DE TRABALHO")
        section.setObjectName("SidebarSection")
        layout.addWidget(section)

        self.nav_projects = QPushButton("  Projetos")
        self.nav_projects.setObjectName("navActive")
        self.nav_projects.setCursor(Qt.CursorShape.ArrowCursor)
        layout.addWidget(self.nav_projects)

        for label in ("  Modelos", "  Configurações"):
            button = QPushButton(label)
            button.setObjectName("nav")
            button.setEnabled(False)
            button.setToolTip("Disponível em breve")
            layout.addWidget(button)

        layout.addStretch()
        footer = QLabel("v0.1.0  ·  BedrockAPI")
        footer.setObjectName("Footer")
        layout.addWidget(footer)
        return sidebar

    def _build_content(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(28, 24, 28, 14)
        layout.setSpacing(16)

        header = QHBoxLayout()
        header.setSpacing(12)

        titles = QVBoxLayout()
        titles.setSpacing(3)
        page_title = QLabel("Projetos")
        page_title.setObjectName("PageTitle")
        page_subtitle = QLabel("Crie, organize e abra seus addons do Minecraft Bedrock")
        page_subtitle.setObjectName("PageSubtitle")
        titles.addWidget(page_title)
        titles.addWidget(page_subtitle)
        header.addLayout(titles)
        header.addStretch()

        self.search_edit = QLineEdit()
        self.search_edit.setObjectName("search")
        self.search_edit.setPlaceholderText("Buscar projetos...")
        self.search_edit.setClearButtonEnabled(True)
        self.search_edit.setFixedWidth(240)
        self.search_edit.textChanged.connect(self.refresh)
        header.addWidget(self.search_edit)

        self.new_button = QPushButton("+ Novo Projeto")
        self.new_button.setObjectName("primary")
        self.new_button.clicked.connect(self.create_project)
        header.addWidget(self.new_button)

        self.import_button = QPushButton("Importar")
        self.import_button.setObjectName("secondary")
        self.import_button.clicked.connect(lambda: self.import_project())
        header.addWidget(self.import_button)
        layout.addLayout(header)

        layout.addWidget(self._build_toolbar())

        self.scroll_area = QScrollArea()
        self.scroll_area.setObjectName("ProjectScroll")
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)

        container = ProjectsCanvas()
        container.background_clicked.connect(self._clear_selection)
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(12)
        self.flow_layout = FlowLayout(spacing=16)
        container_layout.addLayout(self.flow_layout)
        self.empty_state = self._build_empty_state()
        container_layout.addWidget(self.empty_state)
        container_layout.addStretch()
        self.scroll_area.setWidget(container)
        layout.addWidget(self.scroll_area, 1)
        return widget

    def _build_toolbar(self) -> QFrame:
        toolbar = QFrame()
        toolbar.setObjectName("Toolbar")
        layout = QHBoxLayout(toolbar)
        layout.setContentsMargins(10, 7, 10, 7)
        layout.setSpacing(6)

        self.open_action = self._toolbar_button("Abrir", self.open_project)
        self.edit_action = self._toolbar_button("Editar", self.edit_project)
        self.delete_action = self._toolbar_button("Excluir", self.delete_project)
        self.folder_action = self._toolbar_button("Abrir Pasta", self.open_folder)
        self.import_json_action = self._toolbar_button("Importar .json", lambda: self.import_project(file=True))
        self.refresh_action = self._toolbar_button("Atualizar", self.refresh)

        for button in (self.open_action, self.edit_action, self.delete_action, self.folder_action):
            layout.addWidget(button)
        layout.addWidget(self._separator())
        layout.addWidget(self.import_json_action)
        layout.addWidget(self.refresh_action)
        layout.addStretch()

        self.selection_label = QLabel("Nenhum projeto selecionado")
        self.selection_label.setObjectName("CardMeta")
        layout.addWidget(self.selection_label)
        return toolbar

    def _toolbar_button(self, text: str, callback) -> QPushButton:
        button = QPushButton(text)
        button.setObjectName("cardActionDanger" if text == "Excluir" else "cardAction")
        button.clicked.connect(lambda _checked=False: callback())
        return button

    @staticmethod
    def _separator() -> QFrame:
        line = QFrame()
        line.setFrameShape(QFrame.Shape.VLine)
        line.setStyleSheet("color: #2d3446;")
        return line

    def _build_empty_state(self) -> QFrame:
        frame = QFrame()
        layout = QVBoxLayout(frame)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(10)

        icon = QLabel("▣")
        icon.setStyleSheet("font-size: 42px; color: #3c4761;")
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon)

        self.empty_title = QLabel("Nenhum projeto ainda")
        self.empty_title.setObjectName("EmptyTitle")
        self.empty_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.empty_title)

        self.empty_hint = QLabel("Crie seu primeiro addon ou importe um projeto existente.")
        self.empty_hint.setObjectName("EmptyHint")
        self.empty_hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.empty_hint)

        buttons = QHBoxLayout()
        buttons.setSpacing(10)
        buttons.addStretch()
        create = QPushButton("Criar projeto")
        create.setObjectName("primary")
        create.clicked.connect(self.create_project)
        import_button = QPushButton("Importar projeto")
        import_button.setObjectName("secondary")
        import_button.clicked.connect(lambda: self.import_project())
        buttons.addWidget(create)
        buttons.addWidget(import_button)
        buttons.addStretch()
        layout.addLayout(buttons)
        return frame

    def _register_shortcuts(self) -> None:
        QShortcut(QKeySequence("Ctrl+N"), self, activated=self.create_project)
        QShortcut(QKeySequence("Ctrl+I"), self, activated=lambda: self.import_project())
        QShortcut(QKeySequence("Ctrl+O"), self, activated=lambda: self._open_shortcut())
        QShortcut(QKeySequence("F2"), self, activated=lambda: self._edit_shortcut())
        QShortcut(QKeySequence("Delete"), self, activated=lambda: self._delete_shortcut())

    @staticmethod
    def _focus_in_text_field() -> bool:
        return isinstance(QApplication.focusWidget(), (QLineEdit, QTextEdit))

    def _open_shortcut(self) -> None:
        if not self._focus_in_text_field():
            self.open_project()

    def _edit_shortcut(self) -> None:
        if not self._focus_in_text_field():
            self.edit_project()

    def _delete_shortcut(self) -> None:
        if not self._focus_in_text_field():
            self.delete_project()

    def _selected_project(self) -> Project | None:
        return self.manager.get(self._selected_id) if self._selected_id else None

    def _select_project(self, project: Project) -> None:
        self._selected_id = project.id
        self._update_card_selection()
        self._update_actions()

    def _clear_selection(self) -> None:
        if self._selected_id is None:
            return
        self._selected_id = None
        self._update_card_selection()
        self._update_actions()

    def _update_card_selection(self) -> None:
        for card in self._cards:
            card.set_selected(card.project.id == self._selected_id)

    def _update_actions(self) -> None:
        project = self._selected_project()
        enabled = project is not None
        for button in (self.open_action, self.edit_action, self.delete_action, self.folder_action):
            button.setEnabled(enabled)
        self.selection_label.setText(
            f"{project.name}  ·  {project.namespace}" if project else "Nenhum projeto selecionado"
        )

    def refresh(self, *_args) -> None:
        while self.flow_layout.count():
            item = self.flow_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

        self._cards = []
        query = self.search_edit.text().strip().lower()
        projects = sorted(self.manager.projects, key=lambda item: item.updated_at, reverse=True)
        visible = [
            project for project in projects
            if not query
            or query in project.name.lower()
            or query in project.namespace.lower()
            or query in project.description.lower()
        ]

        for project in visible:
            card = ProjectCard(project)
            card.selected.connect(self._select_project)
            card.open_requested.connect(self.open_project)
            card.edit_requested.connect(self.edit_project)
            card.delete_requested.connect(self.delete_project)
            card.folder_requested.connect(self.open_folder)
            self.flow_layout.addWidget(card)
            self._cards.append(card)

        self.empty_state.setVisible(not visible)
        if not projects:
            self.empty_title.setText("Nenhum projeto ainda")
            self.empty_hint.setText("Crie seu primeiro addon ou importe um projeto existente.")
        elif not visible:
            self.empty_title.setText("Nenhum resultado")
            self.empty_hint.setText("Nenhum projeto corresponde à busca.")

        if self._selected_id and not any(item.id == self._selected_id for item in visible):
            self._selected_id = None
        self._update_card_selection()
        self._update_actions()
        self.status_bar.showMessage(f"{len(projects)} projeto(s)  ·  {len(visible)} exibido(s)")

    def create_project(self) -> None:
        dialog = ProjectDialog(parent=self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        try:
            project = self.manager.create(dialog.project, icon_source=dialog.icon_source)
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, "Não foi possível criar o projeto", str(exc))
            return
        self.search_edit.clear()
        self._selected_id = project.id
        self.refresh()
        self.status_bar.showMessage(f"Projeto '{project.name}' criado em {project.path}", 6000)

    def edit_project(self, project: Project | None = None) -> None:
        project = project or self._selected_project()
        if project is None:
            return
        dialog = ProjectDialog(project, parent=self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        try:
            self.manager.update(
                dialog.project,
                icon_source=dialog.icon_source,
                use_default_icon=dialog.use_default_icon,
            )
        except OSError as exc:
            QMessageBox.critical(self, "Não foi possível salvar o projeto", str(exc))
            return
        self._selected_id = dialog.project.id
        self.refresh()
        self.status_bar.showMessage(f"Projeto '{dialog.project.name}' atualizado", 6000)

    def delete_project(self, project: Project | None = None) -> None:
        project = project or self._selected_project()
        if project is None:
            return

        box = QMessageBox(self)
        box.setWindowTitle("Excluir projeto")
        box.setIcon(QMessageBox.Icon.Warning)
        box.setText(f"Deseja excluir '{project.name}'?")
        box.setInformativeText(
            "O projeto será removido da lista do Bedrock Studio."
            + ("\nVocê também pode apagar a pasta do disco." if project.exists else "")
        )
        cancel = box.addButton("Cancelar", QMessageBox.ButtonRole.RejectRole)
        remove = box.addButton("Remover da lista", QMessageBox.ButtonRole.AcceptRole)
        delete_files = None
        if project.exists:
            delete_files = box.addButton("Apagar pasta do disco", QMessageBox.ButtonRole.DestructiveRole)
        box.setDefaultButton(cancel)
        box.exec()

        clicked = box.clickedButton()
        if clicked == cancel:
            return
        try:
            self.manager.remove(project.id, delete_files=(clicked == delete_files))
        except OSError as exc:
            QMessageBox.critical(self, "Não foi possível excluir o projeto", str(exc))
            return
        if self._selected_id == project.id:
            self._selected_id = None
        self.refresh()
        self.status_bar.showMessage(f"Projeto '{project.name}' excluído", 6000)

    def import_project(self, file: bool = False) -> None:
        if file:
            path, _ = QFileDialog.getOpenFileName(
                self,
                "Importar arquivo de projeto",
                "",
                "Projeto Bedrock Studio (*.bedrockstudio.json);;JSON (*.json)",
            )
        else:
            path = QFileDialog.getExistingDirectory(
                self,
                "Importar pasta de projeto",
                QStandardPaths.writableLocation(QStandardPaths.DocumentsLocation),
            )
        if not path:
            return
        try:
            project = self.manager.import_from(path)
        except (OSError, ValueError) as exc:
            QMessageBox.warning(self, "Não foi possível importar o projeto", str(exc))
            return
        self.search_edit.clear()
        self._selected_id = project.id
        self.refresh()
        self.status_bar.showMessage(f"Projeto '{project.name}' importado de {project.path}", 6000)

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self.refresh()

    def open_project(self, project: Project | None = None) -> None:
        project = project or self._selected_project()
        if project is None:
            return
        if self._workspace is not None:
            self._workspace.close()
        self._workspace = WorkspaceWindow(project)
        self._workspace.destroyed.connect(lambda: setattr(self, "_workspace", None))
        self._workspace.showNormal()
        self._workspace.raise_()
        self._workspace.activateWindow()
        self.status_bar.showMessage(f"Projeto '{project.name}' aberto", 6000)

    def open_folder(self, project: Project | None = None) -> None:
        project = project or self._selected_project()
        if project is None:
            return
        if not project.exists:
            QMessageBox.warning(self, "Pasta não encontrada", f"A pasta '{project.path}' não existe mais.")
            return
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(project.folder)))
