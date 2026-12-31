"""Editor visual em blocos do arquivo manifest.json."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from core.manifest import (
    PACK_TYPES,
    Manifest,
    ManifestDependency,
    ManifestModule,
    is_valid_uuid,
    new_uuid,
)

CATEGORY_TITLES = {
    "header": "Cabeçalho do Pacote",
    "modules": "Módulos",
    "dependencies": "Dependências",
    "metadata": "Metadados",
}


class ManifestEditor(QWidget):
    modified_changed = Signal(bool)

    def __init__(self, manifest: Manifest, parent=None):
        super().__init__(parent)
        self.manifest = manifest
        self._loading = False
        self._module_rows: list[dict] = []
        self._dep_rows: list[dict] = []
        self._build_ui()
        self.reload(manifest)

    def _notify_modified(self, *_args) -> None:
        if not self._loading:
            self.modified_changed.emit(True)

    def _make_block(self, category: str, subtitle: str) -> tuple[QFrame, QVBoxLayout]:
        frame = QFrame()
        frame.setObjectName("BlockCard")
        frame.setProperty("category", category)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(18, 14, 18, 16)
        layout.setSpacing(10)

        title = QLabel(CATEGORY_TITLES[category])
        title.setObjectName("BlockTitle")
        title.setProperty("category", category)
        hint = QLabel(subtitle)
        hint.setObjectName("BlockSubtitle")
        layout.addWidget(title)
        layout.addWidget(hint)
        return frame, layout

    def _version_row(self, label: str, values: list[int], on_change) -> tuple[QHBoxLayout, list[QSpinBox]]:
        row = QHBoxLayout()
        row.setSpacing(6)
        caption = QLabel(label)
        caption.setObjectName("FieldLabel")
        row.addWidget(caption)
        spins: list[QSpinBox] = []
        for index, value in enumerate(values):
            spin = QSpinBox()
            spin.setRange(0, 99)
            spin.setValue(int(value))
            spin.setFixedWidth(58)
            spin.valueChanged.connect(on_change)
            row.addWidget(spin)
            spins.append(spin)
            if index < len(values) - 1:
                row.addWidget(QLabel("."))
        row.addStretch()
        return row, spins

    def _uuid_row(self, value: str, on_change) -> tuple[QHBoxLayout, QLineEdit]:
        row = QHBoxLayout()
        row.setSpacing(6)
        caption = QLabel("UUID")
        caption.setObjectName("FieldLabel")
        row.addWidget(caption)
        edit = QLineEdit(value)
        edit.textChanged.connect(on_change)
        row.addWidget(edit, 1)
        generate = QPushButton("Gerar")
        generate.setObjectName("cardAction")
        generate.clicked.connect(lambda: edit.setText(new_uuid()))
        row.addWidget(generate)
        return row, edit

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 24)
        root.setSpacing(16)

        title = QLabel("Manifesto do Pacote")
        title.setObjectName("PageTitle")
        subtitle = QLabel(
            "Configure os blocos abaixo. O arquivo manifest.json é gerado automaticamente ao salvar."
        )
        subtitle.setObjectName("PageSubtitle")
        subtitle.setWordWrap(True)
        root.addWidget(title)
        root.addWidget(subtitle)

        # ---- Cabeçalho ----
        header_block, header = self._make_block("header", "Identidade e versões do pacote")
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Nome exibido do addon")
        self.name_edit.textChanged.connect(self._notify_modified)
        self._add_field(header, "Nome", self.name_edit)

        self.description_edit = QLineEdit()
        self.description_edit.setPlaceholderText("Descrição exibida na lista de packs")
        self.description_edit.textChanged.connect(self._notify_modified)
        self._add_field(header, "Descrição", self.description_edit)

        version_row, self.version_spins = self._version_row("Versão", [1, 0, 0], self._notify_modified)
        header.addLayout(version_row)
        engine_row, self.engine_spins = self._version_row(
            "Engine mínima", [1, 20, 0], self._notify_modified
        )
        header.addLayout(engine_row)

        uuid_row, self.header_uuid_edit = self._uuid_row("", self._notify_modified)
        header.addLayout(uuid_row)

        format_row = QHBoxLayout()
        format_label = QLabel("Formato do manifest")
        format_label.setObjectName("FieldLabel")
        self.format_spin = QSpinBox()
        self.format_spin.setRange(1, 4)
        self.format_spin.valueChanged.connect(self._notify_modified)
        format_row.addWidget(format_label)
        format_row.addWidget(self.format_spin)
        format_row.addStretch()
        header.addLayout(format_row)
        root.addWidget(header_block)

        # ---- Módulos ----
        modules_block, modules = self._make_block("modules", "Tipos e versões registrados neste pacote")
        self.modules_layout = QVBoxLayout()
        self.modules_layout.setSpacing(8)
        modules.addLayout(self.modules_layout)
        add_module = QPushButton("+ Adicionar módulo")
        add_module.setObjectName("secondary")
        add_module.clicked.connect(lambda: self._add_module_row(None))
        modules.addWidget(add_module, alignment=Qt.AlignmentFlag.AlignLeft)
        root.addWidget(modules_block)

        # ---- Dependências ----
        deps_block, deps = self._make_block("dependencies", "Outros pacotes ou módulos exigidos")
        self.deps_layout = QVBoxLayout()
        self.deps_layout.setSpacing(8)
        deps.addLayout(self.deps_layout)
        add_dep = QPushButton("+ Adicionar dependência")
        add_dep.setObjectName("secondary")
        add_dep.clicked.connect(lambda: self._add_dep_row(None))
        deps.addWidget(add_dep, alignment=Qt.AlignmentFlag.AlignLeft)
        root.addWidget(deps_block)

        # ---- Metadados ----
        metadata_block, metadata = self._make_block("metadata", "Informações extras do pacote")
        self.authors_edit = QLineEdit()
        self.authors_edit.setPlaceholderText("Separados por vírgula")
        self.authors_edit.textChanged.connect(self._notify_modified)
        self._add_field(metadata, "Autores", self.authors_edit)

        self.license_edit = QComboBox()
        self.license_edit.setEditable(True)
        self.license_edit.addItems(["MIT", "Apache-2.0", "CC0-1.0", "Proprietary"])
        self.license_edit.currentTextChanged.connect(self._notify_modified)
        self._add_field(metadata, "Licença", self.license_edit)

        self.generated_label = QLabel()
        self.generated_label.setObjectName("Hint")
        metadata.addWidget(self.generated_label)
        root.addWidget(metadata_block)

    @staticmethod
    def _add_field(layout: QVBoxLayout, label: str, widget: QWidget) -> None:
        caption = QLabel(label)
        caption.setObjectName("FieldLabel")
        layout.addWidget(caption)
        layout.addWidget(widget)

    def reload(self, manifest: Manifest | None = None) -> None:
        if manifest is not None:
            self.manifest = manifest
        self._loading = True
        self.name_edit.setText(self.manifest.display_name)
        self.description_edit.setText(self.manifest.display_description)
        self.header_uuid_edit.setText(self.manifest.header_uuid)
        self.format_spin.setValue(int(self.manifest.format_version))
        for spin, value in zip(self.version_spins, self.manifest.version):
            spin.setValue(int(value))
        for spin, value in zip(self.engine_spins, self.manifest.min_engine_version):
            spin.setValue(int(value))
        self.authors_edit.setText(", ".join(self.manifest.authors))
        self.license_edit.setCurrentText(self.manifest.license or "MIT")

        self._clear_rows(self.modules_layout, self._module_rows)
        for module in self.manifest.modules:
            self._add_module_row(module)
        self._clear_rows(self.deps_layout, self._dep_rows)
        for dep in self.manifest.dependencies:
            self._add_dep_row(dep)

        self.generated_label.setText(f"Gerado com: {self.manifest.generated_with or 'Bedrock Studio'}")
        self._loading = False
        self.modified_changed.emit(False)

    @staticmethod
    def _clear_rows(layout: QVBoxLayout, rows: list[dict]) -> None:
        for row in rows:
            row["widget"].deleteLater()
        rows.clear()
        while layout.count():
            item = layout.takeAt(0)
            if item.widget() is not None:
                item.widget().deleteLater()

    def _add_module_row(self, module: ManifestModule | None) -> None:
        module = module or ManifestModule(type=self.manifest.pack_type)
        frame = QFrame()
        frame.setObjectName("NestedBlock")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(12, 10, 12, 12)
        layout.setSpacing(8)

        top = QHBoxLayout()
        index_label = QLabel(f"Módulo {len(self._module_rows) + 1}")
        index_label.setObjectName("BlockTitle")
        index_label.setProperty("category", "modules")
        kind = QComboBox()
        kind.addItems(PACK_TYPES)
        kind.setCurrentText(module.type)
        kind.currentTextChanged.connect(lambda _: self._refresh_module_fields(row))
        remove = QPushButton("Remover")
        remove.setObjectName("cardActionDanger")
        remove.clicked.connect(lambda: self._remove_row(self.modules_layout, self._module_rows, row))
        top.addWidget(index_label)
        top.addWidget(kind)
        top.addStretch()
        top.addWidget(remove)
        layout.addLayout(top)

        description = QLineEdit(module.description)
        description.setPlaceholderText("Descrição do módulo (opcional)")
        description.textChanged.connect(self._notify_modified)
        layout.addWidget(description)

        version_row, version_spins = self._version_row("Versão", module.version, self._notify_modified)
        layout.addLayout(version_row)

        uuid_row, uuid_edit = self._uuid_row(module.uuid, self._notify_modified)
        layout.addLayout(uuid_row)

        language = QLineEdit(module.language or "javascript")
        language.setPlaceholderText("Linguagem (ex.: javascript)")
        language.textChanged.connect(self._notify_modified)
        entry = QLineEdit(module.entry or "scripts/main.js")
        entry.setPlaceholderText("Arquivo de entrada (ex.: scripts/main.js)")
        entry.textChanged.connect(self._notify_modified)
        script_lang = QLabel("Linguagem")
        script_lang.setObjectName("FieldLabel")
        script_entry = QLabel("Entrada")
        script_entry.setObjectName("FieldLabel")
        layout.addWidget(script_lang)
        layout.addWidget(language)
        layout.addWidget(script_entry)
        layout.addWidget(entry)

        row = {
            "widget": frame,
            "kind": kind,
            "description": description,
            "version": version_spins,
            "uuid": uuid_edit,
            "language": language,
            "entry": entry,
            "language_label": script_lang,
            "entry_label": script_entry,
        }
        self._module_rows.append(row)
        self.modules_layout.addWidget(frame)
        self._refresh_module_fields(row)

    def _refresh_module_fields(self, row: dict) -> None:
        script = row["kind"].currentText() == "script"
        for key in ("language", "entry", "language_label", "entry_label"):
            row[key].setVisible(script)

    def _add_dep_row(self, dep: ManifestDependency | None) -> None:
        dep = dep or ManifestDependency()
        frame = QFrame()
        frame.setObjectName("NestedBlock")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(12, 10, 12, 12)
        layout.setSpacing(8)

        top = QHBoxLayout()
        title = QLabel("Dependência")
        title.setObjectName("BlockTitle")
        title.setProperty("category", "dependencies")
        kind = QComboBox()
        kind.addItems(["Por UUID", "Por módulo"])
        kind.setCurrentIndex(0 if dep.kind == "uuid" else 1)
        remove = QPushButton("Remover")
        remove.setObjectName("cardActionDanger")
        remove.clicked.connect(lambda: self._remove_row(self.deps_layout, self._dep_rows, row))
        top.addWidget(title)
        top.addWidget(kind)
        top.addStretch()
        top.addWidget(remove)
        layout.addLayout(top)

        value_row = QHBoxLayout()
        value = QLineEdit(dep.uuid if dep.kind == "uuid" else dep.module_name)
        value.textChanged.connect(self._notify_modified)
        generate = QPushButton("Gerar UUID")
        generate.setObjectName("cardAction")
        generate.clicked.connect(lambda: value.setText(new_uuid()))
        value_row.addWidget(value, 1)
        value_row.addWidget(generate)
        layout.addLayout(value_row)

        version_row, version_spins = self._version_row("Versão", dep.version, self._notify_modified)
        layout.addLayout(version_row)

        row = {"widget": frame, "kind": kind, "value": value, "generate": generate, "version": version_spins}
        kind.currentTextChanged.connect(lambda _: self._refresh_dep_fields(row))
        self._dep_rows.append(row)
        self.deps_layout.addWidget(frame)
        self._refresh_dep_fields(row)

    def _refresh_dep_fields(self, row: dict) -> None:
        by_uuid = row["kind"].currentIndex() == 0
        row["generate"].setVisible(by_uuid)
        row["value"].setPlaceholderText("UUID do pacote" if by_uuid else "Nome do módulo (ex.: @minecraft/server)")

    def _remove_row(self, layout: QVBoxLayout, rows: list[dict], row: dict) -> None:
        if row in rows:
            rows.remove(row)
        row["widget"].deleteLater()
        self._notify_modified()

    def apply_to_manifest(self) -> None:
        manifest = self.manifest
        manifest.format_version = self.format_spin.value()
        manifest.display_name = self.name_edit.text().strip()
        manifest.display_description = self.description_edit.text().strip()
        manifest.header_uuid = self.header_uuid_edit.text().strip()
        manifest.version = [spin.value() for spin in self.version_spins]
        manifest.min_engine_version = [spin.value() for spin in self.engine_spins]
        manifest.modules = [
            ManifestModule(
                type=row["kind"].currentText(),
                uuid=row["uuid"].text().strip(),
                version=[spin.value() for spin in row["version"]],
                description=row["description"].text().strip(),
                language=row["language"].text().strip(),
                entry=row["entry"].text().strip(),
            )
            for row in self._module_rows
        ]
        manifest.dependencies = []
        for row in self._dep_rows:
            value = row["value"].text().strip()
            version = [spin.value() for spin in row["version"]]
            if row["kind"].currentIndex() == 0:
                manifest.dependencies.append(ManifestDependency(uuid=value, version=version))
            else:
                manifest.dependencies.append(ManifestDependency(module_name=value, version=version))
        manifest.authors = [part.strip() for part in self.authors_edit.text().split(",") if part.strip()]
        manifest.license = self.license_edit.currentText().strip() or "MIT"

    def validate(self) -> str | None:
        if not is_valid_uuid(self.manifest.header_uuid):
            return "O UUID do cabeçalho é inválido. Clique em 'Gerar' para criar um novo."
        for index, module in enumerate(self.manifest.modules, 1):
            if not is_valid_uuid(module.uuid):
                return f"O UUID do módulo {index} é inválido."
        for index, dep in enumerate(self.manifest.dependencies, 1):
            if dep.kind == "uuid" and not is_valid_uuid(dep.uuid):
                return f"O UUID da dependência {index} é inválido."
            if dep.kind == "module_name" and not dep.module_name:
                return f"Informe o nome do módulo na dependência {index}."
        return None
