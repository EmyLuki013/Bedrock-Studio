"""Leitura, edição e geração de itens usando a API do BedrockAPI."""

from __future__ import annotations

import json
import re
import shutil
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .api_catalog import CATALOG, bedrock_api
from .project import Project
from .project_structure import LANG_FILE, TEXTS_FOLDER

IDENTIFIER_RE = re.compile(r"^[a-z][a-z0-9_]*$")


@dataclass
class ItemData:
    path: Path
    identifier: str = ""
    display_name: str = ""
    format_version: str = "1.20.80"
    menu_category: str = ""
    menu_group: str = ""
    is_hidden_in_commands: bool = False
    components: dict[str, Any] = field(default_factory=dict)
    texture_path: Path | None = None

    @property
    def local_identifier(self) -> str:
        return self.identifier.split(":", 1)[-1]

    @property
    def known_components(self) -> dict[str, Any]:
        return {key: value for key, value in self.components.items() if key in CATALOG}

    @property
    def unknown_components(self) -> dict[str, Any]:
        return {key: value for key, value in self.components.items() if key not in CATALOG}


def is_valid_identifier(value: str) -> bool:
    return bool(IDENTIFIER_RE.match(value))


def is_item_path(path: Path) -> bool:
    if path.suffix.lower() != ".json" or not path.is_file():
        return False
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return False
    return isinstance(data, dict) and isinstance(data.get("minecraft:item"), dict)


def find_item_files(project: Project) -> list[Path]:
    bp = project.folder / "BP"
    if not bp.is_dir():
        return []
    return sorted(p for p in bp.rglob("*.json") if is_item_path(p))


def read_lang_value(lang_path: Path, key: str) -> str:
    if not lang_path.is_file():
        return ""
    for line in lang_path.read_text(encoding="utf-8-sig").splitlines():
        if line.strip().startswith(f"{key}="):
            return line.strip().split("=", 1)[1]
    return ""


def load_item(path: Path, project: Project | None = None) -> ItemData | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return None
    if not isinstance(data, dict) or not isinstance(data.get("minecraft:item"), dict):
        return None

    item = data["minecraft:item"]
    description = item.get("description") if isinstance(item.get("description"), dict) else {}
    components = item.get("components") if isinstance(item.get("components"), dict) else {}
    identifier = str(description.get("identifier", path.stem))
    display_node = components.get("minecraft:display_name")
    display_name = ""
    if isinstance(display_node, dict):
        display_name = str(display_node.get("value", ""))
    elif isinstance(display_node, str):
        display_name = display_node
    if not display_name and project is not None:
        lang_path = project.folder / "RP" / f"{project.name} RP" / TEXTS_FOLDER / LANG_FILE
        display_name = read_lang_value(lang_path, f"item.{identifier}")

    menu = description.get("menu_category") if isinstance(description.get("menu_category"), dict) else {}
    return ItemData(
        path=path,
        identifier=identifier,
        display_name=display_name,
        format_version=str(data.get("format_version", "1.20.80")),
        menu_category=str(menu.get("category", "")),
        menu_group=str(menu.get("group", "")),
        is_hidden_in_commands=bool(menu.get("is_hidden_in_commands", False)),
        components=dict(components),
    )


def extract_field_values(identifier: str, raw: Any, catalog: dict | None = None) -> dict[str, Any]:
    """Converte o valor JSON de um componente para os parâmetros da classe da API."""
    spec = (catalog if catalog is not None else CATALOG).get(identifier)
    if spec is None:
        return {}
    values = spec.default_values()
    if identifier == "minecraft:icon":
        if isinstance(raw, dict):
            values["texture"] = str(raw.get("texture", ""))
        else:
            values["texture"] = str(raw)
        return values
    if identifier == "minecraft:display_name":
        values["display_name"] = str(raw.get("value", "")) if isinstance(raw, dict) else str(raw)
        return values
    if identifier == "minecraft:damage":
        values["damage"] = raw.get("value", 0) if isinstance(raw, dict) else raw
        return values
    if identifier == "minecraft:durability" and isinstance(raw, dict):
        chance = raw.get("damage_chance") if isinstance(raw.get("damage_chance"), dict) else {}
        values["max_durability"] = raw.get("max_durability", 0)
        values["damage_chance_max"] = chance.get("max", 0.0)
        values["damage_chance_min"] = chance.get("min", 0.0)
        return values
    if identifier == "minecraft:material_instances" and isinstance(raw, dict):
        for face, face_value in raw.items():
            key = "all" if face == "*" else face
            if key in values:
                values[key] = dict(face_value) if isinstance(face_value, dict) else {"texture": str(face_value)}
        return values

    if isinstance(raw, dict):
        for key, value in raw.items():
            if key in values:
                values[key] = value
        return values
    if len(spec.fields) == 1:
        values[spec.fields[0].name] = raw
    return values


def serialize_known_component(identifier: str, values: dict[str, Any], catalog: dict | None = None) -> Any:
    spec = (catalog if catalog is not None else CATALOG).get(identifier)
    if spec is None:
        return values
    if identifier == "minecraft:material_instances" and bedrock_api is not None:
        kwargs: dict[str, Any] = {}
        for face in ("all", "down", "east", "north", "south", "up", "west"):
            face_data = values.get(face)
            if not isinstance(face_data, dict) or not any(face_data.values()):
                continue
            material_kwargs = {
                key: value
                for key, value in face_data.items()
                if key in ("ambient_occlusion", "face_dimming", "render_method", "texture")
            }
            if "render_method" in material_kwargs:
                try:
                    material_kwargs["render_method"] = bedrock_api.RenderMethod(material_kwargs["render_method"])
                except ValueError:
                    material_kwargs.pop("render_method")
            kwargs[face] = bedrock_api.Material(**material_kwargs)
        return spec.build_api_component(kwargs).get_obj()
    return spec.build_api_component(values).get_obj()


def smart_parse_value(text: str) -> Any:
    """Interpreta números, booleanos, listas e objetos; mantém texto simples."""
    stripped = text.strip()
    if not stripped:
        return ""
    try:
        return json.loads(stripped)
    except json.JSONDecodeError:
        return text


def format_value_for_edit(value: Any) -> str:
    if isinstance(value, str):
        return value
    return json.dumps(value, ensure_ascii=False)


def create_item(project: Project, item: ItemData) -> Path:
    """Usa a API (addon_api.Item) para gerar o JSON, lang e textura do item."""
    if bedrock_api is None:
        raise RuntimeError("A pasta api/addon_api não foi encontrada.")

    local_id = item.local_identifier
    full_id = item.identifier if ":" in item.identifier else f"{project.namespace}:{local_id}"
    item.identifier = full_id

    try:
        format_version = bedrock_api.FormatVersion(item.format_version)
    except ValueError:
        format_version = bedrock_api.FormatVersion.v1_20_80

    addon = bedrock_api.Addon(project.name, str(project.folder), project.namespace)
    api_item = bedrock_api.Item(local_id, item.display_name, format_version)

    category = None
    if item.menu_category:
        try:
            category = bedrock_api.MenuCategory(item.menu_category)
        except ValueError:
            category = None
    group = None
    if item.menu_group:
        try:
            group = bedrock_api.GroupCategory(item.menu_group)
        except ValueError:
            group = None
    if category is not None or group is not None or item.is_hidden_in_commands:
        api_item.description.add_menu_category(
            category or bedrock_api.MenuCategory.Items,
            group,
            item.is_hidden_in_commands or None,
        )

    for identifier, raw in item.components.items():
        spec = CATALOG.get(identifier)
        if spec is None:
            continue
        try:
            api_item.add_component(spec.build_api_component(extract_field_values(identifier, raw)))
        except (TypeError, ValueError):
            continue

    temp_icon: Path | None = None
    if item.texture_path is not None and item.texture_path.is_file():
        temp_dir = Path(tempfile.mkdtemp(prefix="bedrock-studio-icon-"))
        temp_icon = temp_dir / f"{local_id}.png"
        shutil.copyfile(item.texture_path, temp_icon)
        texture = bedrock_api.ItemTexture(full_id)
        texture.add_texture_with_dest(str(temp_icon).replace("\\", "/"), "textures/items/")
        api_item.add_texture(texture)
        item.components["minecraft:icon"] = full_id

    try:
        api_item.build(addon)
    finally:
        if temp_icon is not None:
            shutil.rmtree(temp_icon.parent, ignore_errors=True)

    generated = Path(addon.bp_path + api_item.path) / f"{local_id}.json"
    if not generated.is_file():
        raise OSError(f"A API não gerou o arquivo do item em {generated}")

    # Preserva componentes desconhecidos e campos extras vindos de projetos externos.
    data = json.loads(generated.read_text(encoding="utf-8"))
    data["format_version"] = item.format_version
    description = data["minecraft:item"].setdefault("description", {})
    if item.menu_category or item.menu_group or item.is_hidden_in_commands:
        menu = description.setdefault("menu_category", {})
        if item.menu_category:
            menu["category"] = item.menu_category
        if item.menu_group:
            menu["group"] = item.menu_group
        if item.is_hidden_in_commands:
            menu["is_hidden_in_commands"] = True
    data["minecraft:item"]["components"] = dict(item.components)
    generated.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    item.path = generated
    return generated


def save_item(project: Project, item: ItemData) -> Path:
    """Salva um item existente usando a API para gerar o JSON e o lang."""
    return create_item(project, item)
