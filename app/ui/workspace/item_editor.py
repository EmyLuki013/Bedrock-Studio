"""Editor visual em blocos de itens e blocos, no estilo Scratch/Pocket Code."""

from __future__ import annotations

from typing import Any

from PySide6.QtCore import QMimeData, Qt, Signal
from PySide6.QtGui import QDrag
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from core.api_catalog import (
    FORMAT_VERSIONS,
    ComponentSpec,
    all_component_specs,
    catalog_for,
    friendly_name,
)
from core.item_groups import ITEM_GROUPS
from core.item_service import (
    ItemData,
    extract_field_values,
    format_value_for_edit,
    is_valid_identifier,
    serialize_known_component,
    smart_parse_value,
)
from core.project import Project
from core.texture_catalog import texture_identifiers

COMPONENT_MIME = "application/x-bedrock-component"
MATERIAL_FACES = ("all", "up", "down", "north", "south", "east", "west")
RENDER_METHODS = ("opaque", "alpha_test", "alpha_test_single_sided", "blend", "double_sided")

FIELD_LABELS = {
    "value": "Valor",
    "display_name": "Nome exibido",
    "texture": "Textura",
    "damage": "Dano",
    "nutrition": "Nutrição",
    "saturation_modifier": "Saciedade",
    "can_always_eat": "Pode comer sempre",
    "using_converts_to": "Converte ao comer em",
    "max_stack_size": "Pilha máxima",
    "max_durability": "Durabilidade máxima",
    "damage_chance_min": "Chance mínima de dano",
    "damage_chance_max": "Chance máxima de dano",
    "category": "Categoria",
    "duration": "Duração",
    "protection": "Proteção",
    "slot": "Slot",
    "block": "Bloco",
    "entity": "Entidade",
    "use_on": "Usar em",
    "dispense_on": "Dispensar em",
    "tags": "Tags",
    "ammunition": "Munição",
    "charge_on_draw": "Carregar ao puxar",
    "launch_power_scale": "Escala de força",
    "max_draw_duration": "Duração máxima ao puxar",
    "min_draw_duration": "Duração mínima ao puxar",
    "max_launch_power": "Força máxima",
    "minimum_critical_power": "Força crítica mínima",
    "projectile_entity": "Entidade do projétil",
    "do_swing_animation": "Animar golpe",
    "scale_power_by_draw_duration": "Escala por duração",
    "movement_modifier": "Modificador de movimento",
    "use_duration": "Duração de uso",
    "use_efficiency": "Usar eficiência",
    "sound_event": "Evento de som",
    "comparator_signal": "Sinal do comparador",
    "is_hidden_in_commands": "Ocultar em comandos",
    "is_collidable": "Colidível",
    "is_selectable": "Selecionável",
    "size": "Tamanho",
    "origin": "Origem",
    "explosion_resistance": "Resistência a explosão",
    "seconds_to_destroy": "Segundos para destruir",
    "friction": "Atrito",
    "loot_table": "Tabela de saque",
    "color": "Cor",
    "light_dampening": "Atenuação de luz",
    "light_emission": "Emissão de luz",
    "is_flammable": "Inflamável",
    "catch_chance_modifier": "Chance de pegar fogo",
    "destroy_chance_modifier": "Chance de destruir",
    "render_method": "Método de renderização",
    "ambient_occlusion": "Oclusão ambiente",
    "face_dimming": "Escurecimento de face",
    "geometry": "Geometria",
    "rotation": "Rotação",
    "scale": "Escala",
    "translation": "Translação",
}


class ComponentPalette(QListWidget):
    """Paleta de blocos disponíveis na API; arrastar ou duplo clique adiciona."""

    def __init__(self, on_add, parent=None):
        super().__init__(parent)
        self._on_add = on_add
        self.setDragEnabled(True)
        self.setDragDropMode(QListWidget.DragDropMode.DragOnly)
        self.setAlternatingRowColors(False)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.itemDoubleClicked.connect(lambda item: self._on_add(item.data(Qt.ItemDataRole.UserRole)))

    def startDrag(self, supportedActions) -> None:
        item = self.currentItem()
        if item is None:
            return
        identifier = str(item.data(Qt.ItemDataRole.UserRole))
        drag = QDrag(self)
        mime = QMimeData()
        mime.setData(COMPONENT_MIME, identifier.encode("utf-8"))
        drag.setMimeData(mime)
        drag.exec(supportedActions)


class DropArea(QWidget):
    """Área onde os blocos do item/bloco são encaixados."""

    def __init__(self, on_drop, parent=None):
        super().__init__(parent)
        self._on_drop = on_drop
        self.setAcceptDrops(True)
        self.setObjectName("DropArea")

    def dragEnterEvent(self, event) -> None:
        if event.mimeData().hasFormat(COMPONENT_MIME):
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event) -> None:
        raw = event.mimeData().data(COMPONENT_MIME)
        identifier = bytes(raw).decode("utf-8")
        if identifier:
            self._on_drop(identifier)
        event.acceptProposedAction()


class ComponentBlock(QFrame):
    """Bloco visual de um componente (da API ou desconhecido)."""

    def __init__(
        self,
        identifier: str,
        raw_value: Any,
        spec: ComponentSpec | None,
        callbacks: dict,
        kind: str = "item",
        icon_suggestions: list[str] | None = None,
        terrain_suggestions: list[str] | None = None,
        parent=None,
    ):
        super().__init__(parent)
        self.identifier = identifier
        self.spec = spec
        self.kind = kind
        self._callbacks = callbacks
        self._icon_suggestions = icon_suggestions or []
        self._terrain_suggestions = terrain_suggestions or []
        self._fields: dict[str, QWidget] = {}
        self._material_rows: dict[str, dict] = {}
        self._unknown_rows: list[tuple[QLineEdit, QLineEdit]] = []

        self.setObjectName("ComponentBlock")
        self.setProperty("category", spec.category if spec else "unknown")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 12)
        layout.setSpacing(8)

        header = QHBoxLayout()
        header.setSpacing(8)
        title = QLabel(spec.label if spec else friendly_name(identifier))
        title.setObjectName("ComponentBlockTitle")
        title.setProperty("category", spec.category if spec else "unknown")
        header.addWidget(title)

        chip_text = identifier if spec else f"{identifier} · fora da API"
        chip = QLabel(chip_text)
        chip.setObjectName("ComponentChip")
        header.addWidget(chip)
        header.addStretch()

        for icon, tooltip, callback in (
            ("↑", "Mover para cima", lambda: callbacks["move"](self, -1)),
            ("↓", "Mover para baixo", lambda: callbacks["move"](self, 1)),
            ("✕", "Remover bloco", lambda: callbacks["remove"](self)),
        ):
            button = QPushButton(icon)
            button.setObjectName("cardActionDanger" if icon == "✕" else "cardAction")
            button.setToolTip(tooltip)
            button.setFixedWidth(28)
            button.clicked.connect(callback)
            header.addWidget(button)
        layout.addLayout(header)

        if spec is not None:
            values = extract_field_values(identifier, raw_value, catalog_for(kind))
            if identifier == "minecraft:material_instances":
                self._build_material_fields(layout, values)
            else:
                self._build_known_fields(layout, values)
        else:
            self._build_unknown_fields(layout, raw_value)

    def _notify_changed(self, *_args) -> None:
        self._callbacks["changed"]()

    def _build_material_fields(self, layout: QVBoxLayout, values: dict[str, Any]) -> None:
        for face in MATERIAL_FACES:
            face_data = values.get(face)
            row_widget = QFrame()
            row_widget.setObjectName("NestedBlock")
            row = QHBoxLayout(row_widget)
            row.setContentsMargins(10, 8, 10, 8)
            row.setSpacing(8)

            enabled = QCheckBox(face.replace("all", "todas"))
            enabled.setChecked(isinstance(face_data, dict) and any(face_data.values()))
            enabled.toggled.connect(self._notify_changed)
            row.addWidget(enabled)

            texture = QComboBox()
            texture.setEditable(True)
            texture.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
            texture.setPlaceholderText("Textura do terreno")
            texture.addItems(self._terrain_suggestions)
            current = face_data.get("texture", "") if isinstance(face_data, dict) else ""
            if current and current not in self._terrain_suggestions:
                texture.addItem(current)
            texture.setCurrentText(current)
            texture.currentTextChanged.connect(self._notify_changed)
            row.addWidget(texture, 2)

            method = QComboBox()
            method.addItems(RENDER_METHODS)
            current_method = face_data.get("render_method", "opaque") if isinstance(face_data, dict) else "opaque"
            if current_method in RENDER_METHODS:
                method.setCurrentText(current_method)
            method.currentTextChanged.connect(self._notify_changed)
            row.addWidget(method, 1)

            occlusion = QCheckBox("AO")
            occlusion.setToolTip("Ambient occlusion")
            dimming = QCheckBox("Dim")
            dimming.setToolTip("Face dimming")
            if isinstance(face_data, dict):
                occlusion.setChecked(bool(face_data.get("ambient_occlusion", False)))
                dimming.setChecked(bool(face_data.get("face_dimming", False)))
            occlusion.toggled.connect(self._notify_changed)
            dimming.toggled.connect(self._notify_changed)
            row.addWidget(occlusion)
            row.addWidget(dimming)

            layout.addWidget(row_widget)
            self._material_rows[face] = {
                "enabled": enabled,
                "texture": texture,
                "method": method,
                "occlusion": occlusion,
                "dimming": dimming,
            }

    def _build_known_fields(self, layout: QVBoxLayout, values: dict[str, Any]) -> None:
        assert self.spec is not None
        grid = QVBoxLayout()
        grid.setSpacing(6)
        for field in self.spec.fields:
            row = QHBoxLayout()
            row.setSpacing(8)
            label = QLabel(FIELD_LABELS.get(field.name, field.name.replace("_", " ").title()))
            label.setObjectName("FieldLabel")
            label.setFixedWidth(150)
            row.addWidget(label)

            value = values.get(field.name, field.default)
            widget: QWidget
            if field.kind == "bool":
                widget = QCheckBox()
                widget.setChecked(bool(value))
                widget.toggled.connect(self._notify_changed)
            elif field.kind == "int":
                widget = QSpinBox()
                widget.setRange(-999999, 999999)
                try:
                    widget.setValue(int(value))
                except (TypeError, ValueError):
                    widget.setValue(0)
                widget.valueChanged.connect(self._notify_changed)
            elif field.kind == "float":
                widget = QDoubleSpinBox()
                widget.setRange(-1000000.0, 1000000.0)
                widget.setDecimals(3)
                try:
                    widget.setValue(float(value))
                except (TypeError, ValueError):
                    widget.setValue(0.0)
                widget.valueChanged.connect(self._notify_changed)
            elif field.kind == "enum" or (
                self.identifier == "minecraft:icon"
                and field.name == "texture"
                and self._icon_suggestions
            ):
                widget = QComboBox()
                widget.setEditable(True)
                widget.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
                options = field.enum_values if field.kind == "enum" else self._icon_suggestions
                widget.addItems(options)
                if self.identifier == "minecraft:icon":
                    widget.setPlaceholderText("Ícone anexado (recomendado)")
                if str(value) and str(value) not in options:
                    widget.addItem(str(value))
                widget.setCurrentText(str(value))
                widget.currentTextChanged.connect(self._notify_changed)
            elif field.kind == "list":
                widget = QLineEdit()
                widget.setText(", ".join(str(part) for part in value) if isinstance(value, list) else str(value))
                widget.textChanged.connect(self._notify_changed)
            elif field.kind == "auto":
                widget = QLineEdit()
                widget.setText(format_value_for_edit(value) if value is not None else "")
                widget.setPlaceholderText("número, booleano ou lista")
                widget.textChanged.connect(self._notify_changed)
            else:
                widget = QLineEdit()
                widget.setText(str(value))
                widget.textChanged.connect(self._notify_changed)

            row.addWidget(widget, 1)
            self._fields[field.name] = widget
            grid.addLayout(row)
        layout.addLayout(grid)

    def _build_unknown_fields(self, layout: QVBoxLayout, raw_value: Any) -> None:
        note = QLabel("Componente de um projeto externo: editável, mas não disponível na paleta da API.")
        note.setObjectName("Hint")
        note.setWordWrap(True)
        layout.addWidget(note)

        data = raw_value if isinstance(raw_value, dict) else {"value": raw_value}
        for key, value in data.items():
            self._add_unknown_row(layout, str(key), format_value_for_edit(value))

        add = QPushButton("+ Campo")
        add.setObjectName("cardAction")
        add.clicked.connect(lambda: self._add_unknown_row(layout, "", ""))
        layout.addWidget(add, alignment=Qt.AlignmentFlag.AlignLeft)

    def _add_unknown_row(self, layout: QVBoxLayout, key: str, value: str) -> None:
        row_widget = QWidget()
        row = QHBoxLayout(row_widget)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(6)
        key_edit = QLineEdit(key)
        key_edit.setPlaceholderText("Chave")
        value_edit = QLineEdit(value)
        value_edit.setPlaceholderText("Valor (texto, número, true, lista...)")
        remove = QPushButton("✕")
        remove.setObjectName("cardActionDanger")
        remove.setFixedWidth(28)
        key_edit.textChanged.connect(self._notify_changed)
        value_edit.textChanged.connect(self._notify_changed)

        def _delete():
            self._unknown_rows.remove((key_edit, value_edit))
            row_widget.deleteLater()
            self._notify_changed()

        remove.clicked.connect(_delete)
        row.addWidget(key_edit)
        row.addWidget(value_edit, 1)
        row.addWidget(remove)
        layout.addWidget(row_widget)
        self._unknown_rows.append((key_edit, value_edit))

    def to_value(self) -> Any:
        if self.identifier == "minecraft:material_instances" and self._material_rows:
            result: dict[str, Any] = {}
            for face, widgets in self._material_rows.items():
                if not widgets["enabled"].isChecked():
                    continue
                face_data: dict[str, Any] = {}
                texture = widgets["texture"].currentText().strip()
                if texture:
                    face_data["texture"] = texture
                method = widgets["method"].currentText()
                if method and method != "opaque":
                    face_data["render_method"] = method
                if widgets["occlusion"].isChecked():
                    face_data["ambient_occlusion"] = True
                if widgets["dimming"].isChecked():
                    face_data["face_dimming"] = True
                result[face] = face_data
            return serialize_known_component(self.identifier, result, catalog_for(self.kind))

        if self.spec is not None:
            values: dict[str, Any] = {}
            for field in self.spec.fields:
                widget = self._fields[field.name]
                if field.kind == "bool":
                    values[field.name] = widget.isChecked()
                elif field.kind == "int":
                    values[field.name] = widget.value()
                elif field.kind == "float":
                    values[field.name] = widget.value()
                elif isinstance(widget, QComboBox):
                    values[field.name] = widget.currentText()
                elif field.kind == "auto":
                    values[field.name] = smart_parse_value(widget.text())
                else:
                    values[field.name] = widget.text()
            return serialize_known_component(self.identifier, values, catalog_for(self.kind))
        data: dict[str, Any] = {}
        for key_edit, value_edit in self._unknown_rows:
            key = key_edit.text().strip()
            if key:
                data[key] = smart_parse_value(value_edit.text())
        return data


class EntityEditor(QWidget):
    modified_changed = Signal(bool)

    def __init__(self, item: ItemData, project: Project, kind: str = "item", parent=None):
        super().__init__(parent)
        self.item = item
        self.project = project
        self.kind = kind
        self._blocks: list[ComponentBlock] = []
        self._loading = False
        self._suggestions = texture_identifiers(project, "items" if kind == "item" else "blocks")
        self._build_ui()
        self.reload(item)

    def _notify_modified(self, *_args) -> None:
        if not self._loading:
            self.modified_changed.emit(True)

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 24)
        root.setSpacing(14)

        noun = "Item" if self.kind == "item" else "Bloco"
        title = QLabel(f"Editor de {noun}")
        title.setObjectName("PageTitle")
        subtitle = QLabel("Monte o objeto encaixando blocos da API. Nenhum JSON precisa ser escrito à mão.")
        subtitle.setObjectName("PageSubtitle")
        root.addWidget(title)
        root.addWidget(subtitle)

        # ---- Cabeçalho ----
        header = QFrame()
        header.setObjectName("BlockCard")
        header.setProperty("category", "header")
        hlayout = QVBoxLayout(header)
        hlayout.setContentsMargins(18, 14, 18, 16)
        hlayout.setSpacing(10)
        htitle = QLabel(f"Identidade do {noun}")
        htitle.setObjectName("BlockTitle")
        htitle.setProperty("category", "header")
        hlayout.addWidget(htitle)

        fields = QHBoxLayout()
        fields.setSpacing(12)
        name_box = QVBoxLayout()
        name_box.setSpacing(4)
        name_label = QLabel("Nome exibido")
        name_label.setObjectName("FieldLabel")
        self.display_edit = QLineEdit()
        self.display_edit.textChanged.connect(self._notify_modified)
        name_box.addWidget(name_label)
        name_box.addWidget(self.display_edit)
        fields.addLayout(name_box, 2)

        id_box = QVBoxLayout()
        id_box.setSpacing(4)
        id_label = QLabel("Identificador")
        id_label.setObjectName("FieldLabel")
        self.identifier_label = QLabel()
        self.identifier_label.setObjectName("CardChip")
        id_box.addWidget(id_label)
        id_box.addWidget(self.identifier_label)
        fields.addLayout(id_box, 1)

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
        fields.addLayout(fmt_box)
        hlayout.addLayout(fields)

        menu_fields = QHBoxLayout()
        menu_fields.setSpacing(12)
        cat_box = QVBoxLayout()
        cat_label = QLabel("Categoria do menu")
        cat_label.setObjectName("FieldLabel")
        self.category_edit = QComboBox()
        self.category_edit.setEditable(True)
        self.category_edit.addItems(["", "items", "equipment", "construction", "nature"])
        self.category_edit.currentTextChanged.connect(self._notify_modified)
        cat_box.addWidget(cat_label)
        cat_box.addWidget(self.category_edit)
        menu_fields.addLayout(cat_box)

        group_box = QVBoxLayout()
        group_label = QLabel("Grupo (opcional)")
        group_label.setObjectName("FieldLabel")
        self.group_edit = QComboBox()
        self.group_edit.setEditable(True)
        self.group_edit.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.group_edit.setPlaceholderText("Selecione um itemGroup...")
        self.group_edit.setMinimumWidth(200)
        self.group_edit.addItem("(nenhum)", "")
        for group in ITEM_GROUPS:
            self.group_edit.addItem(group.label, group.value)
        self.group_edit.currentTextChanged.connect(self._notify_modified)
        group_box.addWidget(group_label)
        group_box.addWidget(self.group_edit)
        menu_fields.addLayout(group_box, 1)
        hlayout.addLayout(menu_fields)
        root.addWidget(header)

        body = QHBoxLayout()
        body.setSpacing(16)
        body.addWidget(self._build_palette(), 0)
        body.addWidget(self._build_stack(), 1)
        root.addLayout(body, 1)

    def _build_palette(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("PalettePanel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(8)

        title = QLabel("BLOCOS DA API")
        title.setObjectName("SidebarSection")
        layout.addWidget(title)
        specs = all_component_specs(self.kind)
        subtitle = QLabel(f"{len(specs)} componentes disponíveis")
        subtitle.setObjectName("Hint")
        layout.addWidget(subtitle)

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Buscar bloco...")
        self.search_edit.setClearButtonEnabled(True)
        self.search_edit.textChanged.connect(self._filter_palette)
        layout.addWidget(self.search_edit)

        self.palette = ComponentPalette(self._add_component)
        for spec in specs:
            list_item = QListWidgetItem(f"▣  {spec.label}")
            list_item.setData(Qt.ItemDataRole.UserRole, spec.identifier)
            list_item.setToolTip(f"{spec.identifier}  ({spec.class_name})")
            self.palette.addItem(list_item)
        layout.addWidget(self.palette, 1)

        hint = QLabel("Arraste um bloco para a área ao lado ou dê duplo clique para encaixar.")
        hint.setObjectName("Hint")
        hint.setWordWrap(True)
        layout.addWidget(hint)
        return panel

    def _build_stack(self) -> DropArea:
        self.stack = DropArea(self._add_component)
        self.stack_layout = QVBoxLayout(self.stack)
        self.stack_layout.setContentsMargins(0, 0, 8, 12)
        self.stack_layout.setSpacing(10)

        self.stack_title = QLabel("Blocos do Item" if self.kind == "item" else "Blocos do Bloco")
        self.stack_title.setObjectName("BlockTitle")
        self.stack_title.setProperty("category", "modules")
        self.stack_layout.addWidget(self.stack_title)

        self.empty_hint = QLabel("Nenhum componente ainda. Arraste blocos da paleta para começar.")
        self.empty_hint.setObjectName("EmptyHint")
        self.stack_layout.addWidget(self.empty_hint)
        self.stack_layout.addStretch()
        return self.stack

    def _filter_palette(self, query: str) -> None:
        text = query.strip().lower()
        for index in range(self.palette.count()):
            item = self.palette.item(index)
            ident = str(item.data(Qt.ItemDataRole.UserRole))
            item.setHidden(bool(text) and text not in friendly_name(ident).lower() and text not in ident.lower())

    def reload(self, item: ItemData | None = None) -> None:
        if item is not None:
            self.item = item
        self._suggestions = texture_identifiers(self.project, "items" if self.kind == "item" else "blocks")
        self._loading = True
        for block in self._blocks:
            block.deleteLater()
        self._blocks.clear()
        while self.stack_layout.count():
            layout_item = self.stack_layout.takeAt(0)
            widget = layout_item.widget()
            if widget is not None and widget not in (self.stack_title, self.empty_hint):
                widget.deleteLater()
        self.stack_layout.addWidget(self.stack_title)
        self.empty_hint.setVisible(True)
        self.stack_layout.addWidget(self.empty_hint)
        self.stack_layout.addStretch()

        self.display_edit.setText(self.item.display_name)
        self.identifier_label.setText(self.item.identifier)
        self.format_edit.setCurrentText(self.item.format_version)
        self.category_edit.setCurrentText(self.item.menu_category)
        group_index = self.group_edit.findData(self.item.menu_group)
        if group_index >= 0:
            self.group_edit.setCurrentIndex(group_index)
        else:
            self.group_edit.setEditText(self.item.menu_group)
        for identifier, raw in self.item.components.items():
            self._add_component(identifier, raw, notify=False)
        self._loading = False
        self.modified_changed.emit(False)

    def _callbacks(self) -> dict:
        return {
            "changed": self._notify_modified,
            "remove": self._remove_block,
            "move": self._move_block,
        }

    def _add_component(self, identifier: str, raw: Any = None, notify: bool = True) -> None:
        if any(block.identifier == identifier for block in self._blocks):
            return
        spec = catalog_for(self.kind).get(identifier)
        if raw is None:
            raw = spec.build_api_component(spec.default_values()).get_obj() if spec else {}
        block = ComponentBlock(
            identifier,
            raw,
            spec,
            self._callbacks(),
            kind=self.kind,
            icon_suggestions=self._suggestions if self.kind == "item" else [],
            terrain_suggestions=self._suggestions if self.kind == "block" else [],
        )
        self._blocks.append(block)
        self.stack_layout.insertWidget(self.stack_layout.count() - 1, block)
        self.empty_hint.setVisible(False)
        if notify:
            self._notify_modified()

    def _remove_block(self, block: ComponentBlock) -> None:
        if block in self._blocks:
            self._blocks.remove(block)
        block.deleteLater()
        self.empty_hint.setVisible(not self._blocks)
        self._notify_modified()

    def _move_block(self, block: ComponentBlock, direction: int) -> None:
        index = self._blocks.index(block)
        target = index + direction
        if not 0 <= target < len(self._blocks):
            return
        self._blocks[index], self._blocks[target] = self._blocks[target], self._blocks[index]
        self.stack_layout.insertWidget(target, block)
        self._notify_modified()

    def apply_to_item(self) -> None:
        item = self.item
        item.display_name = self.display_edit.text().strip()
        item.format_version = self.format_edit.currentText().strip() or "1.20.80"
        item.menu_category = self.category_edit.currentText().strip()
        item.menu_group = self.group_edit.currentData() or self.group_edit.currentText().strip()
        components: dict[str, Any] = {block.identifier: block.to_value() for block in self._blocks}
        display_node = components.get("minecraft:display_name")
        if isinstance(display_node, dict) and display_node.get("value"):
            item.display_name = str(display_node["value"])
        elif isinstance(display_node, str) and display_node:
            item.display_name = display_node
        item.display_name = item.display_name or item.local_identifier
        components["minecraft:display_name"] = (
            item.display_name if self.kind == "block" else {"value": item.display_name}
        )
        item.components = components

    def validate(self) -> str | None:
        if not self.display_edit.text().strip():
            return "Informe o nome exibido."
        if not is_valid_identifier(self.item.local_identifier):
            return "O identificador é inválido."
        return None


class ItemEditor(EntityEditor):
    def __init__(self, item: ItemData, project: Project, parent=None):
        super().__init__(item, project, kind="item", parent=parent)


class BlockEditor(EntityEditor):
    def __init__(self, item: ItemData, project: Project, parent=None):
        super().__init__(item, project, kind="block", parent=parent)
