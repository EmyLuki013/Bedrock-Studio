"""Diálogo para criação e edição de projetos."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from PySide6.QtCore import QStandardPaths, Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from core.api_catalog import FORMAT_VERSIONS
from core.icons import (
    PACK_ICON_NAME,
    default_icon_pixmap,
    icon_for_project,
    rounded_pixmap,
)
from core.project import DEFAULT_FORMAT_VERSION, Project, slugify_namespace


class ProjectDialog(QDialog):
    def __init__(self, project: Project | None = None, parent=None):
        super().__init__(parent)
        self._is_create = project is None
        self.project = Project() if project is None else replace(project)
        self._namespace_edited = not self._is_create
        self._path_edited = not self._is_create
        self.icon_source: Path | None = None
        self.use_default_icon = self._is_create

        documents = Path(QStandardPaths.writableLocation(QStandardPaths.DocumentsLocation))
        self._default_parent = (self.project.folder.parent if not self._is_create else documents / "Bedrock Studio")

        self.setWindowTitle("Novo Projeto" if self._is_create else "Editar Projeto")
        self.setMinimumWidth(600)
        self.resize(640, 540)
        self._build_ui()
        self._update_defaults()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 22, 24, 20)
        root.setSpacing(14)

        intro = QLabel(
            "Crie um novo addon com a estrutura básica BP, RP e pack_icon.png."
            if self._is_create
            else "Atualize as informações do projeto."
        )
        intro.setObjectName("PageSubtitle")
        root.addWidget(intro)

        form = QFormLayout()
        form.setSpacing(10)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)

        self.name_edit = QLineEdit(self.project.name)
        self.name_edit.setPlaceholderText("Ex.: Twisted Lands")
        self.name_edit.textChanged.connect(self._on_name_changed)
        form.addRow("Nome:", self.name_edit)

        namespace_box = QWidget()
        namespace_layout = QVBoxLayout(namespace_box)
        namespace_layout.setContentsMargins(0, 0, 0, 0)
        namespace_layout.setSpacing(4)
        self.namespace_edit = QLineEdit(self.project.namespace)
        self.namespace_edit.setPlaceholderText("Ex.: twisted_lands")
        self.namespace_edit.textEdited.connect(lambda _: setattr(self, "_namespace_edited", True))
        self.namespace_edit.textChanged.connect(self._update_namespace_error)
        namespace_layout.addWidget(self.namespace_edit)
        self.namespace_error = QLabel("")
        self.namespace_error.setObjectName("ErrorLabel")
        self.namespace_error.setWordWrap(True)
        namespace_layout.addWidget(self.namespace_error)
        form.addRow("Namespace:", namespace_box)

        self.description_edit = QTextEdit(self.project.description)
        self.description_edit.setFixedHeight(62)
        self.description_edit.setPlaceholderText("Breve descrição do addon (opcional)")
        form.addRow("Descrição:", self.description_edit)

        self.version_combo = QComboBox()
        self.version_combo.setEditable(True)
        self.version_combo.addItems(FORMAT_VERSIONS)
        self.version_combo.setCurrentText(self.project.format_version or DEFAULT_FORMAT_VERSION)
        self.version_combo.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        form.addRow("Versão do formato:", self.version_combo)

        form.addRow("Ícone:", self._build_icon_row())

        path_row = QHBoxLayout()
        path_row.setSpacing(8)
        self.path_edit = QLineEdit(self.project.path)
        self.path_edit.setPlaceholderText("Caminho da pasta do projeto")
        self.path_edit.textEdited.connect(lambda _: setattr(self, "_path_edited", True))
        browse = QPushButton("Procurar...")
        browse.clicked.connect(self._browse_path)
        path_row.addWidget(self.path_edit, 1)
        path_row.addWidget(browse)
        form.addRow("Pasta:", path_row)

        hint = QLabel(
            "A pasta do projeto, as subpastas BP e RP e o pack_icon.png serão criados neste caminho."
            if self._is_create
            else "Alterar o caminho não move os arquivos já existentes."
        )
        hint.setObjectName("Hint")
        hint.setWordWrap(True)
        form.addRow("", hint)
        root.addLayout(form)

        self.button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Cancel | QDialogButtonBox.StandardButton.Save
        )
        accept_button = self.button_box.button(QDialogButtonBox.StandardButton.Save)
        accept_button.setText("Criar projeto" if self._is_create else "Salvar alterações")
        accept_button.setObjectName("primary")
        self.button_box.accepted.connect(self._accept)
        self.button_box.rejected.connect(self.reject)
        root.addWidget(self.button_box)

    def _build_icon_row(self) -> QWidget:
        box = QWidget()
        row = QHBoxLayout(box)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(12)

        self.icon_preview = QLabel()
        self.icon_preview.setObjectName("IconPreview")
        self.icon_preview.setFixedSize(56, 56)
        self.icon_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        row.addWidget(self.icon_preview)

        info = QVBoxLayout()
        info.setSpacing(6)
        self.icon_status = QLabel()
        self.icon_status.setObjectName("Hint")
        self.icon_status.setWordWrap(True)
        info.addWidget(self.icon_status)

        buttons = QHBoxLayout()
        buttons.setSpacing(6)
        choose = QPushButton("Escolher imagem...")
        choose.clicked.connect(self._choose_icon)
        restore = QPushButton("Usar padrão")
        restore.clicked.connect(self._restore_default_icon)
        buttons.addWidget(choose)
        buttons.addWidget(restore)
        buttons.addStretch()
        info.addLayout(buttons)
        row.addLayout(info, 1)

        self._refresh_icon_preview()
        return box

    def _refresh_icon_preview(self) -> None:
        if self.icon_source is not None:
            pixmap = QPixmap(str(self.icon_source))
            pixmap = pixmap.scaled(
                52, 52, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
            )
            self.icon_preview.setPixmap(rounded_pixmap(pixmap, 7))
            self.icon_status.setText(f"{self.icon_source.name} → {PACK_ICON_NAME}")
        elif self.use_default_icon:
            self.icon_preview.setPixmap(rounded_pixmap(default_icon_pixmap(52), 7))
            self.icon_status.setText(f"Ícone padrão do Bedrock Studio ({PACK_ICON_NAME})")
        else:
            self.icon_preview.setPixmap(icon_for_project(self.project, 52))
            self.icon_status.setText(f"Ícone atual: {self.project.icon or PACK_ICON_NAME}")

    def _choose_icon(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Selecionar ícone do projeto",
            "",
            "Imagens (*.png *.jpg *.jpeg *.bmp *.webp);;Todos os arquivos (*)",
        )
        if not path:
            return
        if QPixmap(path).isNull():
            QMessageBox.warning(self, "Imagem inválida", "Não foi possível ler a imagem selecionada.")
            return
        self.icon_source = Path(path).resolve()
        self.use_default_icon = False
        self._refresh_icon_preview()

    def _restore_default_icon(self) -> None:
        self.icon_source = None
        self.use_default_icon = True
        self._refresh_icon_preview()

    def _update_defaults(self) -> None:
        namespace = self.namespace_edit.text().strip()
        if self._is_create and not self._path_edited:
            self.path_edit.setText(str(self._default_parent / (namespace or "novo_addon")))
        self._update_namespace_error()

    def _on_name_changed(self, name: str) -> None:
        if self._is_create:
            if not self._namespace_edited:
                self.namespace_edit.setText(slugify_namespace(name))
            self._update_defaults()

    def _update_namespace_error(self, _text: str = "") -> None:
        value = self.namespace_edit.text().strip()
        if value and not Project.is_valid_namespace(value):
            self.namespace_error.setText("Use apenas letras minúsculas, números e underscore, iniciando com letra.")
        else:
            self.namespace_error.setText("")
        self.namespace_error.setVisible(bool(self.namespace_error.text()))

    def _browse_path(self) -> None:
        start = str(self._default_parent if self._default_parent.is_dir() else Path.home())
        chosen = QFileDialog.getExistingDirectory(self, "Selecionar pasta", start)
        if not chosen:
            return
        selected = Path(chosen).resolve()
        if self._is_create:
            self._default_parent = selected
            self.path_edit.setText(str(selected / (self.namespace_edit.text().strip() or "novo_addon")))
        else:
            self.path_edit.setText(str(selected))
        self._path_edited = True

    def _accept(self) -> None:
        name = self.name_edit.text().strip()
        namespace = self.namespace_edit.text().strip()
        path = self.path_edit.text().strip()

        if not name:
            QMessageBox.warning(self, "Campo obrigatório", "Informe o nome do projeto.")
            self.name_edit.setFocus()
            return
        if not namespace or not Project.is_valid_namespace(namespace):
            QMessageBox.warning(
                self,
                "Namespace inválido",
                "O namespace deve começar com uma letra minúscula e conter apenas letras minúsculas, números e underscore.",
            )
            self.namespace_edit.setFocus()
            return
        if not path:
            QMessageBox.warning(self, "Campo obrigatório", "Informe a pasta do projeto.")
            return

        target = Path(path)
        if self._is_create and target.exists() and any(target.iterdir()):
            answer = QMessageBox.question(
                self,
                "Pasta não vazia",
                f"A pasta '{target}' já existe e contém arquivos.\nDeseja criar o projeto mesmo assim?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if answer != QMessageBox.StandardButton.Yes:
                return

        self.project.name = name
        self.project.namespace = namespace
        self.project.description = self.description_edit.toPlainText().strip()
        self.project.format_version = self.version_combo.currentText().strip() or DEFAULT_FORMAT_VERSION
        self.project.path = str(target.resolve())
        self.accept()
