"""Editor básico de entidades (BP/RP), sem componentes ainda registrados na API."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from core.api_catalog import FORMAT_VERSIONS
from core.entity_service import EntityData
from core.item_service import is_valid_identifier


class EntityEditor(QWidget):
    modified_changed = Signal(bool)

    def __init__(self, entity: EntityData, path: Path, sibling_path: Path | None = None, on_open_sibling=None, parent=None):
        super().__init__(parent)
        self.entity = entity
        self.path = path
        self.sibling_path = sibling_path
        self._on_open_sibling = on_open_sibling
        self._loading = False
        self._build_ui()
        self.reload(entity)

    def _notify_modified(self, *_args) -> None:
        if not self._loading:
            self.modified_changed.emit(True)

    def _block(self, title: str) -> tuple[QFrame, QVBoxLayout]:
        frame = QFrame()
        frame.setObjectName("BlockCard")
        frame.setProperty("category", "header")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(18, 14, 18, 16)
        layout.setSpacing(10)
        label = QLabel(title)
        label.setObjectName("BlockTitle")
        label.setProperty("category", "header")
        layout.addWidget(label)
        return frame, layout

    @staticmethod
    def _add_field(layout: QVBoxLayout, label: str, widget: QWidget | QHBoxLayout) -> None:
        caption = QLabel(label)
        caption.setObjectName("FieldLabel")
        layout.addWidget(caption)
        if isinstance(widget, QHBoxLayout):
            layout.addLayout(widget)
        else:
            layout.addWidget(widget)

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 24)
        root.setSpacing(16)

        title = QLabel("Editor de Entidade")
        title.setObjectName("PageTitle")
        self.kind_chip = QLabel()
        self.kind_chip.setObjectName("CardChip")
        note = QLabel(
            "Edição básica: componentes de entidade ainda não estão registrados na API. "
            "Campos desconhecidos de projetos externos são preservados ao salvar."
        )
        note.setObjectName("PageSubtitle")
        note.setWordWrap(True)
        head = QHBoxLayout()
        head.addWidget(title)
        head.addWidget(self.kind_chip, alignment=Qt.AlignmentFlag.AlignVCenter)
        head.addStretch()
        root.addLayout(head)
        root.addWidget(note)

        block, layout = self._block("Identidade da Entidade")
        self.display_edit = QLineEdit()
        self.display_edit.textChanged.connect(self._notify_modified)
        self._add_field(layout, "Nome exibido", self.display_edit)

        row = QHBoxLayout()
        row.setSpacing(12)
        id_box = QVBoxLayout()
        id_box.setSpacing(4)
        id_label = QLabel("Identificador")
        id_label.setObjectName("FieldLabel")
        self.identifier_label = QLabel()
        self.identifier_label.setObjectName("CardChip")
        id_box.addWidget(id_label)
        id_box.addWidget(self.identifier_label)
        row.addLayout(id_box, 2)

        fmt_box = QVBoxLayout()
        fmt_box.setSpacing(4)
        fmt_label = QLabel("Versão do formato")
        fmt_label.setObjectName("FieldLabel")
        self.format_edit = QComboBox()
        self.format_edit.setEditable(True)
        self.format_edit.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.format_edit.addItems(FORMAT_VERSIONS)
        self.format_edit.setFixedWidth(120)
        self.format_edit.currentTextChanged.connect(self._notify_modified)
        fmt_box.addWidget(fmt_label)
        fmt_box.addWidget(self.format_edit)
        row.addLayout(fmt_box)
        layout.addLayout(row)
        root.addWidget(block)

        self.bp_block, bp_layout = self._block("Comportamento (BP)")
        self.spawnable = QCheckBox("Pode nascer no mundo (is_spawnable)")
        self.summonable = QCheckBox("Pode ser invocado (is_summonable)")
        self.experimental = QCheckBox("Experimental (is_experimental)")
        for check in (self.spawnable, self.summonable, self.experimental):
            check.toggled.connect(self._notify_modified)
            bp_layout.addWidget(check)
        root.addWidget(self.bp_block)

        self.rp_block, rp_layout = self._block("Aparência (RP)")
        self.texture_edit = QLineEdit()
        self.texture_edit.textChanged.connect(self._notify_modified)
        tex_row = QHBoxLayout()
        tex_row.addWidget(self.texture_edit, 1)
        choose_tex = QPushButton("Imagem...")
        choose_tex.setObjectName("cardAction")
        choose_tex.clicked.connect(self._choose_texture)
        tex_row.addWidget(choose_tex)
        self._add_field(rp_layout, "Textura", tex_row)

        self.geometry_edit = QLineEdit()
        self.geometry_edit.textChanged.connect(self._notify_modified)
        geo_row = QHBoxLayout()
        geo_row.addWidget(self.geometry_edit, 1)
        choose_geo = QPushButton("Modelo...")
        choose_geo.setObjectName("cardAction")
        choose_geo.clicked.connect(self._choose_model)
        geo_row.addWidget(choose_geo)
        self._add_field(rp_layout, "Geometria (modelo)", geo_row)

        self.material_edit = QLineEdit()
        self.material_edit.textChanged.connect(self._notify_modified)
        self._add_field(rp_layout, "Material", self.material_edit)
        root.addWidget(self.rp_block)

        if self.sibling_path is not None and self._on_open_sibling is not None:
            label = "Abrir arquivo BP" if self.sibling_path.parent.parent.name.upper() == "BP" else "Abrir arquivo RP"
            open_sibling = QPushButton(label)
            open_sibling.setObjectName("secondary")
            open_sibling.clicked.connect(lambda: self._on_open_sibling(self.sibling_path))
            root.addWidget(open_sibling, alignment=Qt.AlignmentFlag.AlignLeft)

    def _choose_texture(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Selecionar textura", "", "Imagens (*.png *.jpg *.jpeg *.bmp)")
        if not path or QPixmap(path).isNull():
            return
        self.entity.texture_path = Path(path).resolve()
        self.entity.texture = f"textures/entity/{self.entity.local_identifier}"
        self.texture_edit.setText(self.entity.texture)

    def _choose_model(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Selecionar modelo", "", "Modelos (*.json *.geo.json)")
        if not path:
            return
        try:
            import json
            json.loads(Path(path).read_text(encoding="utf-8-sig"))
        except (OSError, json.JSONDecodeError):
            QMessageBox.warning(self, "Modelo inválido", "O arquivo selecionado não é um JSON válido.")
            return
        self.entity.model_path = Path(path).resolve()
        self.entity.geometry = f"geometry.{self.entity.local_identifier}"
        self.geometry_edit.setText(self.entity.geometry)

    def reload(self, entity: EntityData | None = None) -> None:
        if entity is not None:
            self.entity = entity
        self._loading = True
        is_bp = self.path.name != "" and self.path.parent.parent.name.upper() == "BP"
        self.kind_chip.setText("BP" if is_bp else "RP")
        self.bp_block.setVisible(is_bp)
        self.rp_block.setVisible(not is_bp)
        self.display_edit.setText(self.entity.display_name)
        self.identifier_label.setText(self.entity.identifier)
        self.format_edit.setCurrentText(self.entity.format_version)
        self.spawnable.setChecked(self.entity.is_spawnable)
        self.summonable.setChecked(self.entity.is_summonable)
        self.experimental.setChecked(self.entity.is_experimental)
        self.texture_edit.setText(self.entity.texture)
        self.geometry_edit.setText(self.entity.geometry)
        self.material_edit.setText(self.entity.material or "entity_alphatest")
        self._loading = False
        self.modified_changed.emit(False)

    def apply_to_entity(self) -> None:
        self.entity.display_name = self.display_edit.text().strip()
        self.entity.format_version = self.format_edit.currentText().strip() or "1.20.80"
        self.entity.is_spawnable = self.spawnable.isChecked()
        self.entity.is_summonable = self.summonable.isChecked()
        self.entity.is_experimental = self.experimental.isChecked()
        self.entity.texture = self.texture_edit.text().strip()
        self.entity.geometry = self.geometry_edit.text().strip()
        self.entity.material = self.material_edit.text().strip()

    def validate(self) -> str | None:
        if not self.display_edit.text().strip():
            return "Informe o nome exibido da entidade."
        if not is_valid_identifier(self.entity.local_identifier):
            return "O identificador da entidade é inválido."
        return None
