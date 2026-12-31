"""Editor visual de item_texture.json e terrain_texture.json com busca."""

from __future__ import annotations

import shutil
from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from core.project import Project
from core.texture_catalog import (
    ATLAS_INFO,
    ItemTextureData,
    TextureEntry,
    atlas_kind,
    load_item_textures,
    save_item_textures,
)


class TextureAtlasEditor(QWidget):
    modified_changed = Signal(bool)

    def __init__(self, path: Path, project: Project, parent=None):
        super().__init__(parent)
        self.project = project
        self.kind = atlas_kind(path)
        self.info = ATLAS_INFO[self.kind]
        self._loading = False
        self.data = load_item_textures(path, self.kind)
        self._rows: list[dict] = []
        self._build_ui()
        self.reload()

    def _notify_modified(self, *_args) -> None:
        if not self._loading:
            self.modified_changed.emit(True)

    def _make_block(self, category: str, title: str, subtitle: str) -> tuple[QFrame, QVBoxLayout]:
        frame = QFrame()
        frame.setObjectName("BlockCard")
        frame.setProperty("category", category)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(18, 14, 18, 16)
        layout.setSpacing(10)
        label = QLabel(title)
        label.setObjectName("BlockTitle")
        label.setProperty("category", category)
        hint = QLabel(subtitle)
        hint.setObjectName("BlockSubtitle")
        layout.addWidget(label)
        layout.addWidget(hint)
        return frame, layout

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 24)
        root.setSpacing(16)

        title = QLabel(self.info.label)
        title.setObjectName("PageTitle")
        subtitle = QLabel(
            f"Edite {self.data.path.name}. Os identificadores abaixo são recomendados no bloco "
            f"{self.info.component_hint}."
        )
        subtitle.setObjectName("PageSubtitle")
        subtitle.setWordWrap(True)
        root.addWidget(title)
        root.addWidget(subtitle)

        header, hlayout = self._make_block("header", "Cabeçalho do Atlas", "Nome do pacote e tipo de atlas")
        self.pack_edit = QLineEdit()
        self.pack_edit.setPlaceholderText("Nome do pacote")
        self.pack_edit.textChanged.connect(self._notify_modified)
        self._add_field(hlayout, "Nome do pacote", self.pack_edit)

        self.atlas_edit = QComboBox()
        self.atlas_edit.setEditable(True)
        self.atlas_edit.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.atlas_edit.addItems(["atlas.items", "atlas.terrain"])
        self.atlas_edit.currentTextChanged.connect(self._notify_modified)
        self._add_field(hlayout, "Atlas", self.atlas_edit)

        self.extra_spins: dict[str, QSpinBox] = {}
        for key in ("num_mip_levels", "padding"):
            if key not in self.data.extra_fields:
                continue
            spin = QSpinBox()
            spin.setRange(0, 64)
            try:
                spin.setValue(int(self.data.extra_fields[key]))
            except (TypeError, ValueError):
                spin.setValue(0)
            spin.valueChanged.connect(self._notify_modified)
            self._add_field(hlayout, key.replace("_", " ").title(), spin)
            self.extra_spins[key] = spin
        root.addWidget(header)

        block, blayout = self._make_block("modules", "Objetos de Textura (array)", "Cada entrada vira um objeto em texture_data")
        search = QLineEdit()
        search.setObjectName("search")
        search.setPlaceholderText("Pesquisar nome do objeto...")
        search.setClearButtonEnabled(True)
        search.setFixedWidth(300)
        search.textChanged.connect(self._filter_rows)
        blayout.addWidget(search, alignment=Qt.AlignmentFlag.AlignLeft)

        self.count_label = QLabel()
        self.count_label.setObjectName("Hint")
        blayout.addWidget(self.count_label)

        self.rows_layout = QVBoxLayout()
        self.rows_layout.setSpacing(8)
        blayout.addLayout(self.rows_layout)
        add = QPushButton("+ Adicionar textura")
        add.setObjectName("secondary")
        add.clicked.connect(lambda: self._add_row("", ""))
        blayout.addWidget(add, alignment=Qt.AlignmentFlag.AlignLeft)

        self.recommend_label = QLabel()
        self.recommend_label.setObjectName("Hint")
        self.recommend_label.setWordWrap(True)
        blayout.addWidget(self.recommend_label)
        root.addWidget(block)

    @staticmethod
    def _add_field(layout: QVBoxLayout, label: str, widget: QWidget) -> None:
        caption = QLabel(label)
        caption.setObjectName("FieldLabel")
        layout.addWidget(caption)
        layout.addWidget(widget)

    def reload(self, data: ItemTextureData | None = None) -> None:
        if data is not None:
            self.data = data
        self._loading = True
        for row in self._rows:
            row["widget"].deleteLater()
        self._rows.clear()
        while self.rows_layout.count():
            item = self.rows_layout.takeAt(0)
            if item.widget() is not None:
                item.widget().deleteLater()
        self.pack_edit.setText(self.data.resource_pack_name)
        self.atlas_edit.setCurrentText(self.data.texture_name or self.info.default_atlas)
        for key, spin in self.extra_spins.items():
            try:
                spin.setValue(int(self.data.extra_fields.get(key, 0)))
            except (TypeError, ValueError):
                spin.setValue(0)
        for entry in self.data.entries:
            self._add_row(entry.identifier, entry.textures)
        self._loading = False
        self.modified_changed.emit(False)
        self._update_recommendations()
        self._filter_rows()

    def _add_row(self, identifier: str, textures: str) -> None:
        widget = QWidget()
        widget.setObjectName("NestedBlock")
        row = QHBoxLayout(widget)
        row.setContentsMargins(10, 8, 10, 8)
        row.setSpacing(8)

        id_edit = QLineEdit(identifier)
        id_edit.setPlaceholderText("Identificador (ex.: twisted_lands:ruby)")
        tex_edit = QLineEdit(textures)
        tex_edit.setPlaceholderText(f"{self.info.dest_folder}/ruby")
        id_edit.textChanged.connect(lambda _: (self._update_recommendations(), self._filter_rows(), self._notify_modified()))
        tex_edit.textChanged.connect(lambda _: (self._filter_rows(), self._notify_modified()))

        choose = QPushButton("Imagem...")
        choose.setObjectName("cardAction")
        choose.clicked.connect(lambda: self._choose_image(tex_edit))
        remove = QPushButton("✕")
        remove.setObjectName("cardActionDanger")
        remove.setFixedWidth(28)
        remove.clicked.connect(lambda: self._remove_row(row_dict))

        row.addWidget(id_edit, 1)
        row.addWidget(tex_edit, 1)
        row.addWidget(choose)
        row.addWidget(remove)
        self.rows_layout.addWidget(widget)
        row_dict = {"widget": widget, "id": id_edit, "textures": tex_edit}
        self._rows.append(row_dict)

    def _filter_rows(self, query: str = "") -> None:
        text = query.strip().lower()
        if not text:
            for row in self._rows:
                row["widget"].setVisible(True)
        else:
            for row in self._rows:
                row["widget"].setVisible(
                    text in row["id"].text().lower() or text in row["textures"].text().lower()
                )
        visible = sum(1 for row in self._rows if not row["widget"].isHidden())
        self.count_label.setText(f"{visible} de {len(self._rows)} objeto(s)")

    def _remove_row(self, row: dict) -> None:
        if row in self._rows:
            self._rows.remove(row)
        row["widget"].deleteLater()
        self._update_recommendations()
        self._filter_rows()
        self._notify_modified()

    def _choose_image(self, tex_edit: QLineEdit) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Selecionar textura", "", "Imagens (*.png *.jpg *.jpeg *.bmp);;Todos os arquivos (*)"
        )
        if not path:
            return
        if QPixmap(path).isNull():
            QMessageBox.warning(self, "Imagem inválida", "Não foi possível ler a imagem selecionada.")
            return
        source = Path(path)
        folder_name = self.info.dest_folder.split("/")[-1]
        dest_folder = self.data.path.parent / folder_name
        dest = dest_folder / f"{source.stem}.png"
        try:
            dest_folder.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, dest)
        except OSError as exc:
            QMessageBox.critical(self, "Não foi possível copiar a textura", str(exc))
            return
        tex_edit.setText(f"{self.info.dest_folder}/{source.stem}")
        self.status_message = f"Textura copiada para {dest}"
        self._notify_modified()

    def _update_recommendations(self) -> None:
        identifiers = [row["id"].text().strip() for row in self._rows if row["id"].text().strip()]
        preview = ", ".join(identifiers[:12]) + ("..." if len(identifiers) > 12 else "")
        self.recommend_label.setText(
            f"Lista recomendada para {self.info.component_hint} ({len(identifiers)}): {preview or 'nenhuma'}"
        )

    def apply_to_data(self) -> None:
        self.data.resource_pack_name = self.pack_edit.text().strip()
        self.data.texture_name = self.atlas_edit.currentText().strip() or self.info.default_atlas
        for key, spin in self.extra_spins.items():
            self.data.extra_fields[key] = spin.value()
        self.data.entries = [
            TextureEntry(row["id"].text().strip(), row["textures"].text().strip())
            for row in self._rows
            if row["id"].text().strip()
        ]

    def validate(self) -> str | None:
        seen: set[str] = set()
        for row in self._rows:
            ident = row["id"].text().strip()
            if ident and ident in seen:
                return f"Identificador duplicado: {ident}"
            seen.add(ident)
        return None

    def save(self) -> None:
        save_item_textures(self.data)
