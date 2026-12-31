"""Editor visual em blocos de itens, no estilo Scratch/Pocket Code."""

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
    QScrollArea,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from core.api_catalog import (
    CATALOG,
    ComponentSpec,
    all_component_specs,
    friendly_name,
)
from core.item_service import (
    ItemData,
    extract_field_values,
    format_value_for_edit,
    is_valid_identifier,
    serialize_known_component,
    smart_parse_value,
)
from core.project import Project

COMPONENT_MIME = "application/x-bedrock-component"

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
    """Área onde os blocos do item são encaixados."""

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
        parent=None,
    ):
        super().__init__(parent)
        self.identifier = identifier
        self.spec = spec
        self._callbacks = callbacks
        self._fields: dict[str, QWidget] = {}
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
            self._build_known_fields(layout, extract_field_values(identifier, raw_value))
        else:
            self._build_unknown_fields(layout, raw_value)

    def _notify_changed(self, *_args) -> None:
        self._callbacks["changed"]()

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
            elif field.kind == "enum":
                widget = QComboBox()
                widget.addItems(field.enum_values)
                if str(value) in field.enum_values:
                    widget.setCurrentText(str(value))
                widget.currentTextChanged.connect(self._notify_changed)
            elif field.kind == "list":
                widget = QLineEdit()
                widget.setText(", ".join(str(part) for part in value) if isinstance(value, list) else str(value))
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
                elif field.kind == "enum":
                    values[field.name] = widget.currentText()
                else:
                    values[field.name] = widget.text()
            return serialize_known_component(self.identifier, values)
        data: dict[str, Any] = {}
        for key_edit, value_edit in self._unknown_rows:
            key = key_edit.text().strip()
            if key:
                data[key] = smart_parse_value(value_edit.text())
        return data


class ItemEditor(QWidget):
    modified_changed = Signal(bool)

    def __init__(self, item: ItemData, project: Project, parent=None):
        super().__init__(parent)
        self.item = item
        self.project = project
        self._blocks: list[ComponentBlock] = []
        self._loading = False
        self._build_ui()
        self.reload(item)

    def _notify_modified(self, *_args) -> None:
        if not self._loading:
            self.modified_changed.emit(True)

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 24)
        root.setSpacing(14)

        title = QLabel("Editor de Item")
        title.setObjectName("PageTitle")
        subtitle = QLabel("Monte o item encaixando blocos da API. Nenhum JSON precisa ser escrito à mão.")
        subtitle.setObjectName("PageSubtitle")
        root.addWidget(title)
        root.addWidget(subtitle)

        # ---- Cabeçalho do item ----
        header = QFrame()
        header.setObjectName("BlockCard")
        header.setProperty("category", "header")
        hlayout = QVBoxLayout(header)
        hlayout.setContentsMargins(18, 14, 18, 16)
        hlayout.setSpacing(10)
        htitle = QLabel("Identidade do Item")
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
        self.format_edit = QLineEdit()
        self.format_edit.setFixedWidth(100)
        self.format_edit.textChanged.connect(self._notify_modified)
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
        self.group_edit = QLineEdit()
        self.group_edit.setPlaceholderText("itemGroup.name....")
        self.group_edit.textChanged.connect(self._notify_modified)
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
        subtitle = QLabel(f"{len(CATALOG)} componentes disponíveis")
        subtitle.setObjectName("Hint")
        layout.addWidget(subtitle)

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Buscar bloco...")
        self.search_edit.setClearButtonEnabled(True)
        self.search_edit.textChanged.connect(self._filter_palette)
        layout.addWidget(self.search_edit)

        self.palette = ComponentPalette(self._add_component)
        for spec in all_component_specs():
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

    def _build_stack(self) -> QScrollArea:
        scroll = QScrollArea()
        scroll.setObjectName("ProjectScroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        self.stack = DropArea(self._add_component)
        self.stack_layout = QVBoxLayout(self.stack)
        self.stack_layout.setContentsMargins(0, 0, 8, 12)
        self.stack_layout.setSpacing(10)

        self.stack_title = QLabel("Blocos do Item")
        self.stack_title.setObjectName("BlockTitle")
        self.stack_title.setProperty("category", "modules")
        self.stack_layout.addWidget(self.stack_title)

        self.empty_hint = QLabel("Nenhum componente ainda. Arraste blocos da paleta para começar.")
        self.empty_hint.setObjectName("EmptyHint")
        self.stack_layout.addWidget(self.empty_hint)
        self.stack_layout.addStretch()
        scroll.setWidget(self.stack)
        return scroll

    def _filter_palette(self, query: str) -> None:
        text = query.strip().lower()
        for index in range(self.palette.count()):
            item = self.palette.item(index)
            ident = str(item.data(Qt.ItemDataRole.UserRole))
            item.setHidden(bool(text) and text not in friendly_name(ident).lower() and text not in ident.lower())

    def reload(self, item: ItemData | None = None) -> None:
        if item is not None:
            self.item = item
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
        self.format_edit.setText(self.item.format_version)
        self.category_edit.setCurrentText(self.item.menu_category)
        self.group_edit.setText(self.item.menu_group)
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
        spec = CATALOG.get(identifier)
        if raw is None:
            raw = spec.build_api_component(spec.default_values()).get_obj() if spec else {}
        block = ComponentBlock(identifier, raw, spec, self._callbacks())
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
        item.format_version = self.format_edit.text().strip() or "1.20.80"
        item.menu_category = self.category_edit.currentText().strip()
        item.menu_group = self.group_edit.text().strip()
        components: dict[str, Any] = {block.identifier: block.to_value() for block in self._blocks}
        display_node = components.get("minecraft:display_name")
        if isinstance(display_node, dict) and display_node.get("value"):
            item.display_name = str(display_node["value"])
        item.display_name = item.display_name or item.local_identifier
        components["minecraft:display_name"] = {"value": item.display_name}
        item.components = components

    def validate(self) -> str | None:
        if not self.display_edit.text().strip():
            return "Informe o nome exibido do item."
        if not is_valid_identifier(self.item.local_identifier):
            return "O identificador do item é inválido."
        return None
