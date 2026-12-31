"""Catálogo de componentes lido diretamente da API (addon_api.item)."""

from __future__ import annotations

import inspect
import json
import re
import sys
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
API_DIR = PROJECT_ROOT / "api"
if str(API_DIR) not in sys.path:
    sys.path.insert(0, str(API_DIR))

try:
    import addon_api.item as item_api
    import addon_api.block as block_api
    import addon_api.addon_api as bedrock_api
except ImportError:  # API indisponível: catálogo vazio, o app continua funcionando
    item_api = None
    block_api = None
    bedrock_api = None


FRIENDLY_NAMES = {
    "minecraft:icon": "Ícone",
    "minecraft:display_name": "Nome exibido",
    "minecraft:max_stack_size": "Tamanho máximo da pilha",
    "minecraft:stacked_by_data": "Empilhar por dados",
    "minecraft:glint": "Brilho encantado",
    "minecraft:hand_equipped": "Segurar na mão",
    "minecraft:allow_off_hand": "Permitir mão secundária",
    "minecraft:can_destroy_in_creative": "Destruir no criativo",
    "minecraft:interact_button": "Botão de interação",
    "minecraft:liquid_clipped": "Recortar em líquido",
    "minecraft:should_despawn": "Desaparecer ao soltar",
    "minecraft:use_animation": "Animação de uso",
    "minecraft:hover_text_color": "Cor do texto ao passar o mouse",
    "minecraft:damage": "Dano",
    "minecraft:durability": "Durabilidade",
    "minecraft:repairable": "Reparável",
    "minecraft:enchantable": "Encantável",
    "minecraft:wearable": "Equipável",
    "minecraft:food": "Comida",
    "minecraft:fuel": "Combustível",
    "minecraft:cooldown": "Recarga",
    "minecraft:use_modifiers": "Modificadores de uso",
    "minecraft:projectile": "Projétil",
    "minecraft:shooter": "Atirador",
    "minecraft:throwable": "Arremessável",
    "minecraft:record": "Disco de música",
    "minecraft:block_placer": "Colocador de bloco",
    "minecraft:entity_placer": "Colocador de entidade",
    "minecraft:digger": "Escavação",
    "minecraft:tags": "Tags",
    "minecraft:collision_box": "Caixa de colisão",
    "minecraft:selection_box": "Caixa de seleção",
    "minecraft:crafting_table": "Bancada de trabalho",
    "minecraft:destructible_by_explosion": "Destrutível por explosão",
    "minecraft:destructible_by_mining": "Destrutível por mineração",
    "minecraft:friction": "Atrito",
    "minecraft:light_dampening": "Atenuação de luz",
    "minecraft:light_emission": "Emissão de luz",
    "minecraft:flammable": "Inflamável",
    "minecraft:loot": "Tabela de saque",
    "minecraft:map_color": "Cor no mapa",
    "minecraft:material_instances": "Instâncias de material",
    "minecraft:geometry": "Geometria",
    "minecraft:transformation": "Transformação",
    "minecraft:placement_filter": "Filtro de colocação",
    "minecraft:tag": "Tag",
}

CATEGORY_KEYWORDS = {
    "visual": ("icon", "display_name", "glint", "hover_text_color", "use_animation", "hand_equipped", "material_instances", "geometry", "transformation", "map_color", "light_emission"),
    "combate": ("damage", "projectile", "shooter", "throwable", "enchantable", "wearable", "digger"),
    "funcional": ("food", "fuel", "cooldown", "durability", "repairable", "block_placer", "entity_placer", "record", "use_modifiers", "collision_box", "selection_box", "crafting_table", "destructible", "friction", "flammable", "light_dampening", "loot", "placement_filter"),
}


def friendly_name(identifier: str) -> str:
    if identifier in FRIENDLY_NAMES:
        return FRIENDLY_NAMES[identifier]
    short = identifier.split(":")[-1].replace("_", " ").strip()
    return short.title() or identifier


def component_category(identifier: str) -> str:
    short = identifier.split(":")[-1].lower()
    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(keyword in short for keyword in keywords):
            return category
    return "geral"


@dataclass
class FieldSpec:
    name: str
    kind: str
    default: Any
    enum_values: list[str] = field(default_factory=list)

    def cast(self, raw: Any) -> Any:
        if self.kind == "bool":
            if isinstance(raw, str):
                return raw.strip().lower() in ("true", "1", "sim", "yes")
            return bool(raw)
        if self.kind == "int":
            return int(raw)
        if self.kind == "float":
            return float(raw)
        if self.kind == "list":
            if isinstance(raw, list):
                return raw
            if isinstance(raw, str):
                return [part.strip() for part in raw.split(",") if part.strip()]
            return []
        if self.kind == "enum":
            value = str(raw)
            return value if value in self.enum_values else (self.enum_values[0] if self.enum_values else "")
        if self.kind == "auto":
            if isinstance(raw, str):
                text = raw.strip()
                if not text:
                    return None
                try:
                    return json.loads(text)
                except json.JSONDecodeError:
                    return text
            return raw
        return str(raw)


@dataclass
class ComponentSpec:
    identifier: str
    class_name: str
    cls: Any
    fields: list[FieldSpec]

    @property
    def label(self) -> str:
        return friendly_name(self.identifier)

    @property
    def category(self) -> str:
        return component_category(self.identifier)

    def default_values(self) -> dict[str, Any]:
        return {item.name: item.default for item in self.fields}

    def build_api_component(self, values: dict[str, Any]):
        kwargs = {
            spec.name: spec.cast(values.get(spec.name, spec.default))
            for spec in self.fields
        }
        return self.cls(**kwargs)


def _default_for(kind: str, enum_values: list[str], has_default: bool, default: Any) -> Any:
    if has_default and default is not inspect.Parameter.empty:
        return default
    if kind == "bool":
        return False
    if kind == "int":
        return 0
    if kind == "float":
        return 0.0
    if kind == "list":
        return []
    if kind == "enum":
        return enum_values[0] if enum_values else ""
    return ""


def _field_specs(cls: Any) -> list[FieldSpec]:
    specs: list[FieldSpec] = []
    signature = inspect.signature(cls.__init__)
    for name, param in signature.parameters.items():
        if name == "self":
            continue
        annotation = param.annotation
        enum_values: list[str] = []
        if inspect.isclass(annotation) and issubclass(annotation, Enum):
            kind = "enum"
            enum_values = [str(member.value) for member in annotation]
        elif annotation is bool:
            kind = "bool"
        elif annotation is int:
            kind = "int"
        elif annotation is float:
            kind = "float"
        elif annotation is list:
            kind = "list"
        elif inspect.isclass(annotation) or annotation is inspect.Parameter.empty or annotation is Any:
            default_value = param.default
            if isinstance(default_value, bool):
                kind = "bool"
            elif isinstance(default_value, int):
                kind = "int"
            elif isinstance(default_value, float):
                kind = "float"
            elif isinstance(default_value, list):
                kind = "list"
            elif default_value is None or default_value is inspect.Parameter.empty:
                kind = "auto"
            else:
                kind = "str"
        else:
            kind = "str"
        default = _default_for(kind, enum_values, param.default is not inspect.Parameter.empty, param.default)
        specs.append(FieldSpec(name=name, kind=kind, default=default, enum_values=enum_values))
    return specs


def _load_catalog(module) -> dict[str, ComponentSpec]:
    if module is None:
        return {}
    catalog: dict[str, ComponentSpec] = {}
    for name, cls in inspect.getmembers(module, inspect.isclass):
        if (
            not name.endswith("Component")
            or cls.__module__ != module.__name__
            or cls is getattr(module, "Component", None)
        ):
            continue
        try:
            source = inspect.getsource(cls)
            match = re.search(r"super\(\).__init__\(\s*['\"]([^'\"]+)['\"]", source)
            if not match:
                continue
            identifier = match.group(1)
            catalog[identifier] = ComponentSpec(
                identifier=identifier,
                class_name=name,
                cls=cls,
                fields=_field_specs(cls),
            )
        except (OSError, TypeError, ValueError):
            continue
    return dict(sorted(catalog.items(), key=lambda item: item[1].label.lower()))


ITEM_CATALOG: dict[str, ComponentSpec] = _load_catalog(item_api)
BLOCK_CATALOG: dict[str, ComponentSpec] = _load_catalog(block_api)
CATALOG: dict[str, ComponentSpec] = ITEM_CATALOG

FORMAT_VERSIONS: list[str] = (
    [str(member.value) for member in bedrock_api.FormatVersion]
    if bedrock_api is not None
    else ["1.20.80"]
)


def catalog_for(kind: str = "item") -> dict[str, ComponentSpec]:
    return BLOCK_CATALOG if kind == "block" else ITEM_CATALOG


def is_known_component(identifier: str, kind: str = "item") -> bool:
    return identifier in catalog_for(kind)


def all_component_specs(kind: str = "item") -> list[ComponentSpec]:
    return list(catalog_for(kind).values())
