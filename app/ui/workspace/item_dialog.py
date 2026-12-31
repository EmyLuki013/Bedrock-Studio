"""Diálogo para criar um novo item ou bloco no addon."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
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
    QVBoxLayout,
)

from core.api_catalog import FORMAT_VERSIONS, bedrock_api
from core.block_service import find_block_files, load_block
from core.item_groups import ITEM_GROUPS
from core.item_service import ItemData, find_item_files, is_valid_identifier, load_item
from core.project import Project, slugify_namespace


class NewEntityDialog(QDialog):
    def __init__(self, project: Project, kind: str = "item", parent=None):
        super().__init__(parent)
        self.project = project
        self.kind = kind
        self.texture_path: Path | None = None
        self._identifier_edited = False

        self.setWindowTitle("Novo Item" if kind == "item" else "Novo Bloco")
        self.setMinimumWidth(520)
        self.resize(560, 430)
        self._build_ui()

    def _enum_values(self, enum_cls) -> list[str]:
        if enum_cls is None:
            return []
        return [str(member.value) for member in enum_cls]

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 22, 24, 20)
        root.setSpacing(14)

        api_name = "addon_api.Item" if self.kind == "item" else "addon_api.Block"
        intro = QLabel(f"O {self.kind} será gerado usando {api_name} e salvo na pasta BP.")
        intro.setObjectName("PageSubtitle")
        root.addWidget(intro)

        form = QFormLayout()
        form.setSpacing(10)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)

        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Ex.: Rubi" if self.kind == "item" else "Ex.: Bloco de Rubi")
        self.name_edit.textChanged.connect(self._on_name_changed)
        form.addRow("Nome exibido:", self.name_edit)

        self.identifier_edit = QLineEdit()
        self.identifier_edit.setPlaceholderText("Ex.: ruby")
        self.identifier_edit.textEdited.connect(lambda _: setattr(self, "_identifier_edited", True))
        form.addRow("Identificador:", self.identifier_edit)

        self.format_combo = QComboBox()
        self.format_combo.setEditable(True)
        self.format_combo.addItems(FORMAT_VERSIONS)
        if "1.20.80" in FORMAT_VERSIONS:
            self.format_combo.setCurrentText("1.20.80")
        self.format_combo.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        form.addRow("Versão do formato:", self.format_combo)

        self.category_combo = QComboBox()
        self.category_combo.addItem("(nenhuma)", "")
        for value in self._enum_values(getattr(bedrock_api, "MenuCategory", None)):
            if value != "none":
                self.category_combo.addItem(value, value)
        form.addRow("Categoria do menu:", self.category_combo)

        self.group_combo = QComboBox()
        self.group_combo.setEditable(True)
        self.group_combo.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.group_combo.setPlaceholderText("Selecione um itemGroup...")
        self.group_combo.addItem("(nenhum)", "")
        for group in ITEM_GROUPS:
            self.group_combo.addItem(group.label, group.value)
        form.addRow("Grupo:", self.group_combo)

        icon_row = QHBoxLayout()
        icon_row.setSpacing(10)
        self.icon_preview = QLabel("Sem textura")
        self.icon_preview.setObjectName("IconPreview")
        self.icon_preview.setFixedSize(48, 48)
        self.icon_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        choose = QPushButton("Escolher textura...")
        choose.clicked.connect(self._choose_texture)
        clear = QPushButton("Remover")
        clear.setObjectName("cardAction")
        clear.clicked.connect(self._clear_texture)
        icon_row.addWidget(self.icon_preview)
        icon_row.addWidget(choose)
        icon_row.addWidget(clear)
        icon_row.addStretch()
        form.addRow("Textura:", icon_row)
        root.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Cancel | QDialogButtonBox.StandardButton.Save
        )
        accept = buttons.button(QDialogButtonBox.StandardButton.Save)
        accept.setText("Criar item" if self.kind == "item" else "Criar bloco")
        accept.setObjectName("primary")
        buttons.accepted.connect(self._accept)
        buttons.rejected.connect(self.reject)
        root.addWidget(buttons)

    def _on_name_changed(self, name: str) -> None:
        if not self._identifier_edited:
            self.identifier_edit.setText(slugify_namespace(name))

    def _choose_texture(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Selecionar textura", "", "Imagens (*.png *.jpg *.jpeg *.bmp);;Todos os arquivos (*)"
        )
        if not path:
            return
        pixmap = QPixmap(path)
        if pixmap.isNull():
            QMessageBox.warning(self, "Imagem inválida", "Não foi possível ler a imagem selecionada.")
            return
        self.texture_path = Path(path).resolve()
        scaled = pixmap.scaled(44, 44, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        self.icon_preview.setPixmap(scaled)

    def _clear_texture(self) -> None:
        self.texture_path = None
        self.icon_preview.clear()
        self.icon_preview.setText("Sem textura")

    def _accept(self) -> None:
        display_name = self.name_edit.text().strip()
        local_id = self.identifier_edit.text().strip()
        if not display_name:
            QMessageBox.warning(self, "Campo obrigatório", "Informe o nome exibido.")
            return
        if not is_valid_identifier(local_id):
            QMessageBox.warning(
                self,
                "Identificador inválido",
                "Use apenas letras minúsculas, números e underscore, iniciando com letra.",
            )
            return
        full_id = f"{self.project.namespace}:{local_id}"
        paths = find_item_files(self.project) if self.kind == "item" else find_block_files(self.project)
        loader = load_item if self.kind == "item" else load_block
        existing = {
            loaded.identifier
            for path in paths
            if (loaded := loader(path, self.project)) is not None
        }
        if full_id in existing:
            QMessageBox.warning(self, "Já existe", f"O {self.kind} '{full_id}' já existe neste projeto.")
            return

        self.result_item = ItemData(
            path=Path(),
            identifier=full_id,
            display_name=display_name,
            format_version=self.format_combo.currentText(),
            menu_category=self.category_combo.currentData() or "",
            menu_group=self.group_combo.currentData() or self.group_combo.currentText().strip(),
            components={"minecraft:display_name": {"value": display_name}},
            texture_path=self.texture_path,
        )
        self.accept()


class NewItemDialog(NewEntityDialog):
    def __init__(self, project: Project, parent=None):
        super().__init__(project, kind="item", parent=parent)


class NewBlockDialog(NewEntityDialog):
    def __init__(self, project: Project, parent=None):
        super().__init__(project, kind="block", parent=parent)
