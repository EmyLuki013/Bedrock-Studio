"""Janela de trabalho do addon: estrutura de arquivos e editor visual do manifesto."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QStatusBar,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from core.icons import icon_for_project
from core.item_service import ItemData, create_item, is_item_path, load_item, save_item
from core.manifest import MANIFEST_FILE, Manifest, update_lang_values
from core.project import Project
from core.project_structure import LANG_FILE, TEXTS_FOLDER, FileNode, bp_folder, scan_folder
from ui.workspace.item_dialog import NewItemDialog
from ui.workspace.item_editor import ItemEditor
from ui.workspace.manifest_editor import ManifestEditor

FILE_ICONS = {
    ".json": "{}",
    ".lang": "A",
    ".png": "■",
}


class WorkspaceWindow(QMainWindow):
    def __init__(self, project: Project, parent=None):
        super().__init__(parent)
        self.project = project
        self._current_editor: ManifestEditor | ItemEditor | None = None
        self._current_manifest: Manifest | None = None
        self._current_item: ItemData | None = None
        self._dirty = False

        self.setWindowTitle(f"Bedrock Studio — {project.name}")
        self.setMinimumSize(1000, 660)
        self.resize(1220, 780)
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

        self._build_ui()
        self._populate_tree()
        self._open_bp_manifest()

    def _build_ui(self) -> None:
        central = QWidget()
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addWidget(self._build_toolbar())

        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)
        body.addWidget(self._build_sidebar())
        body.addWidget(self._build_editor_area(), 1)
        root.addLayout(body)
        self.setCentralWidget(central)

    def _build_toolbar(self) -> QFrame:
        toolbar = QFrame()
        toolbar.setObjectName("Toolbar")
        toolbar.setContentsMargins(16, 8, 16, 8)
        layout = QHBoxLayout(toolbar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        back = QPushButton("←  Projetos")
        back.setObjectName("secondary")
        back.clicked.connect(self.close)
        layout.addWidget(back)

        icon = QLabel()
        icon.setPixmap(icon_for_project(self.project, 30))
        layout.addWidget(icon)

        name = QLabel(self.project.name)
        name.setObjectName("CardTitle")
        layout.addWidget(name)
        chip = QLabel(self.project.namespace)
        chip.setObjectName("CardChip")
        layout.addWidget(chip)
        layout.addStretch()

        new_item = QPushButton("+ Novo Item")
        new_item.setObjectName("secondary")
        new_item.clicked.connect(self._create_item)
        layout.addWidget(new_item)

        self.reload_action = QPushButton("Recarregar")
        self.reload_action.setObjectName("cardAction")
        self.reload_action.clicked.connect(self._reload)
        layout.addWidget(self.reload_action)

        self.save_action = QPushButton("Salvar manifesto")
        self.save_action.setObjectName("primary")
        self.save_action.setEnabled(False)
        self.save_action.clicked.connect(self._save)
        layout.addWidget(self.save_action)
        return toolbar

    def _build_sidebar(self) -> QFrame:
        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(268)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(14, 18, 14, 16)
        layout.setSpacing(8)

        section = QLabel("ESTRUTURA DO ADDON")
        section.setObjectName("SidebarSection")
        layout.addWidget(section)

        self.tree = QTreeWidget()
        self.tree.setObjectName("FileTree")
        self.tree.setHeaderHidden(True)
        self.tree.setFrameShape(QFrame.Shape.NoFrame)
        self.tree.setIndentation(14)
        self.tree.itemClicked.connect(self._on_item_clicked)
        layout.addWidget(self.tree, 1)

        hint = QLabel("Clique em manifest.json ou em um item em BP/.../items para abrir o editor em blocos.")
        hint.setObjectName("Hint")
        hint.setWordWrap(True)
        layout.addWidget(hint)
        return sidebar

    def _build_editor_area(self) -> QScrollArea:
        self.scroll_area = QScrollArea()
        self.scroll_area.setObjectName("ProjectScroll")
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        self._show_placeholder(None)
        return self.scroll_area

    def _populate_tree(self) -> None:
        self.tree.clear()
        nodes = scan_folder(self.project.folder)
        for node in nodes:
            self.tree.addTopLevelItem(self._make_item(node))
        self.tree.expandAll()

    def _make_item(self, node: FileNode) -> QTreeWidgetItem:
        icon = "📁" if node.is_dir else FILE_ICONS.get(node.path.suffix.lower(), "•")
        item = QTreeWidgetItem([f"{icon}  {node.name}"])
        item.setData(0, Qt.ItemDataRole.UserRole, str(node.path))
        if node.path.name in (MANIFEST_FILE, "BP", "RP"):
            font = item.font(0)
            font.setBold(True)
            item.setFont(0, font)
        for child in node.children:
            item.addChild(self._make_item(child))
        return item

    def _open_bp_manifest(self) -> None:
        manifest_path = bp_folder(self.project) / MANIFEST_FILE
        if manifest_path.is_file():
            self._open_manifest(manifest_path)

    def _on_item_clicked(self, item: QTreeWidgetItem, _column: int) -> None:
        path = Path(str(item.data(0, Qt.ItemDataRole.UserRole)))
        if path.name == MANIFEST_FILE and path.is_file():
            self._open_manifest(path)
        elif is_item_path(path):
            self._open_item(path)
        else:
            self._show_placeholder(path)

    def _replace_editor(self, widget: QWidget) -> None:
        self._current_editor = None
        self._current_manifest = None
        self._current_item = None
        self.scroll_area.setWidget(widget)

    def _show_placeholder(self, path: Path | None) -> None:
        if self._dirty and not self._confirm_discard():
            return
        self._set_dirty(False)
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(8)
        title = QLabel("Editor em blocos em construção" if path else "Selecione um arquivo")
        title.setObjectName("EmptyTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint = QLabel(
            f"{path.name if path else 'manifest.json'} — a edição deste arquivo será adicionada nas próximas etapas."
        )
        hint.setObjectName("EmptyHint")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        layout.addWidget(hint)
        self._replace_editor(panel)
        self.status_bar.showMessage(str(path) if path else "Nenhum arquivo aberto")

    def _open_manifest(self, path: Path) -> None:
        if self._dirty and not self._confirm_discard():
            return
        manifest = Manifest.load(path, self.project.name)
        editor = ManifestEditor(manifest)
        editor.modified_changed.connect(self._set_dirty)
        self._replace_editor(editor)
        self._current_editor = editor
        self._current_manifest = manifest
        self.save_action.setText("Salvar manifesto")
        self._set_dirty(False)
        self.status_bar.showMessage(str(path))

    def _open_item(self, path: Path) -> None:
        if self._dirty and not self._confirm_discard():
            return
        item = load_item(path, self.project)
        if item is None:
            return
        editor = ItemEditor(item, self.project)
        editor.modified_changed.connect(self._set_dirty)
        self._replace_editor(editor)
        self._current_editor = editor
        self._current_item = item
        self.save_action.setText("Salvar item")
        self._set_dirty(False)
        self.status_bar.showMessage(
            f"{path}  ·  {len(item.known_components)} bloco(s) da API, "
            f"{len(item.unknown_components)} externo(s)"
        )

    def _create_item(self) -> None:
        if self._dirty and not self._confirm_discard():
            return
        dialog = NewItemDialog(self.project, parent=self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        try:
            path = create_item(self.project, dialog.result_item)
        except (OSError, ValueError, RuntimeError) as exc:
            QMessageBox.critical(self, "Não foi possível criar o item", str(exc))
            return
        self._populate_tree()
        self._open_item(path)
        self.status_bar.showMessage(f"Item '{dialog.result_item.identifier}' criado pela API", 6000)

    def _set_dirty(self, dirty: bool) -> None:
        self._dirty = dirty
        self.save_action.setEnabled(dirty and self._current_editor is not None)
        mark = "* " if dirty else ""
        self.setWindowTitle(f"{mark}Bedrock Studio — {self.project.name}")

    def _confirm_discard(self) -> bool:
        answer = QMessageBox.question(
            self,
            "Alterações não salvas",
            "Há alterações não salvas no manifesto. Deseja descartá-las?",
            QMessageBox.StandardButton.Discard | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Cancel,
        )
        return answer == QMessageBox.StandardButton.Discard

    def _save(self) -> bool:
        if isinstance(self._current_editor, ItemEditor) and self._current_item is not None:
            self._current_editor.apply_to_item()
            error = self._current_editor.validate()
            if error:
                QMessageBox.warning(self, "Item inválido", error)
                return False
            try:
                path = save_item(self.project, self._current_item)
            except (OSError, ValueError, RuntimeError) as exc:
                QMessageBox.critical(self, "Não foi possível salvar o item", str(exc))
                return False
            self._set_dirty(False)
            self._populate_tree()
            self.status_bar.showMessage(f"Item salvo pela API: {path}", 5000)
            return True

        if isinstance(self._current_editor, ManifestEditor) and self._current_manifest is not None:
            self._current_editor.apply_to_manifest()
            error = self._current_editor.validate()
            if error:
                QMessageBox.warning(self, "Manifesto inválido", error)
                return False
            try:
                self._current_manifest.save()
                self._sync_sibling_lang(self._current_manifest)
            except OSError as exc:
                QMessageBox.critical(self, "Não foi possível salvar", str(exc))
                return False
            self._set_dirty(False)
            self.status_bar.showMessage(f"Manifesto salvo: {self._current_manifest.path}", 5000)
            return True
        return True

    @staticmethod
    def _sync_sibling_lang(manifest: Manifest) -> None:
        """Mantém pack.name/pack.description do outro pacote alinhados."""
        parent = manifest.path.parent
        group = parent.parent.name.upper()
        if group not in ("BP", "RP"):
            return
        sibling_group = "RP" if group == "BP" else "BP"
        base_name = parent.name.rsplit(" ", 1)[0]
        lang = (
            parent.parent.parent
            / sibling_group
            / f"{base_name} {sibling_group}"
            / TEXTS_FOLDER
            / LANG_FILE
        )
        if lang.is_file():
            update_lang_values(
                lang,
                {
                    manifest.header_name: manifest.display_name,
                    manifest.header_description: manifest.display_description,
                },
            )

    def _reload(self) -> None:
        if isinstance(self._current_editor, ItemEditor) and self._current_item is not None:
            if self._dirty and not self._confirm_discard():
                return
            self._open_item(self._current_item.path)
        elif self._current_manifest is not None:
            if self._dirty and not self._confirm_discard():
                return
            self._open_manifest(self._current_manifest.path)

    def closeEvent(self, event) -> None:
        if self._dirty:
            box = QMessageBox(self)
            box.setWindowTitle("Alterações não salvas")
            box.setText(f"Salvar as alterações em '{self.project.name}' antes de sair?")
            save = box.addButton("Salvar", QMessageBox.ButtonRole.AcceptRole)
            discard = box.addButton("Descartar", QMessageBox.ButtonRole.DestructiveRole)
            cancel = box.addButton("Cancelar", QMessageBox.ButtonRole.RejectRole)
            box.setDefaultButton(save)
            box.exec()
            clicked = box.clickedButton()
            if clicked == cancel:
                event.ignore()
                return
            if clicked == save and not self._save():
                event.ignore()
                return
        event.accept()
