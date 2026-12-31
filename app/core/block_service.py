"""Leitura e geração de blocos usando a API (addon_api.Block)."""

from __future__ import annotations

import json
import shutil
import tempfile
from pathlib import Path

from .api_catalog import BLOCK_CATALOG, bedrock_api
from .item_service import ItemData, extract_field_values, read_lang_value
from .project import Project
from .project_structure import LANG_FILE, TEXTS_FOLDER

BlockData = ItemData


def is_block_path(path: Path) -> bool:
    if path.suffix.lower() != ".json" or not path.is_file():
        return False
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return False
    return isinstance(data, dict) and isinstance(data.get("minecraft:block"), dict)


def find_block_files(project: Project) -> list[Path]:
    bp = project.folder / "BP"
    if not bp.is_dir():
        return []
    return sorted(p for p in bp.rglob("*.json") if is_block_path(p))


def load_block(path: Path, project: Project | None = None) -> BlockData | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return None
    if not isinstance(data, dict) or not isinstance(data.get("minecraft:block"), dict):
        return None

    block = data["minecraft:block"]
    description = block.get("description") if isinstance(block.get("description"), dict) else {}
    components = block.get("components") if isinstance(block.get("components"), dict) else {}
    identifier = str(description.get("identifier", path.stem))
    display_node = components.get("minecraft:display_name")
    display_name = ""
    if isinstance(display_node, dict):
        display_name = str(display_node.get("value", ""))
    elif isinstance(display_node, str):
        display_name = display_node
    if not display_name and project is not None:
        lang_path = project.folder / "RP" / f"{project.name} RP" / TEXTS_FOLDER / LANG_FILE
        display_name = read_lang_value(lang_path, f"tile.{identifier}.name") or read_lang_value(
            lang_path, f"tile.{identifier}"
        )

    menu = description.get("menu_category") if isinstance(description.get("menu_category"), dict) else {}
    return BlockData(
        path=path,
        identifier=identifier,
        display_name=display_name,
        format_version=str(data.get("format_version", "1.20.80")),
        menu_category=str(menu.get("category", "")),
        menu_group=str(menu.get("group", "")),
        is_hidden_in_commands=bool(menu.get("is_hidden_in_commands", False)),
        components=dict(components),
    )


def create_block(project: Project, block: BlockData) -> Path:
    """Usa a API (addon_api.Block) para gerar JSON, lang, blocks.json e terrain_texture."""
    if bedrock_api is None:
        raise RuntimeError("A pasta api/addon_api não foi encontrada.")

    local_id = block.local_identifier
    full_id = block.identifier if ":" in block.identifier else f"{project.namespace}:{local_id}"
    block.identifier = full_id

    try:
        format_version = bedrock_api.FormatVersion(block.format_version)
    except ValueError:
        format_version = bedrock_api.FormatVersion.v1_20_80

    addon = bedrock_api.Addon(project.name, str(project.folder), project.namespace)
    api_block = bedrock_api.Block(local_id, block.display_name, format_version)

    category = None
    if block.menu_category:
        try:
            category = bedrock_api.MenuCategory(block.menu_category)
        except ValueError:
            category = None
    group = None
    if block.menu_group:
        try:
            group = bedrock_api.GroupCategory(block.menu_group)
        except ValueError:
            group = None
    if category is not None or group is not None or block.is_hidden_in_commands:
        api_block.description.add_menu_category(
            category or bedrock_api.MenuCategory.Construction,
            group,
            block.is_hidden_in_commands or None,
        )

    for identifier, raw in block.components.items():
        spec = BLOCK_CATALOG.get(identifier)
        if spec is None:
            continue
        values = extract_field_values(identifier, raw, BLOCK_CATALOG)
        if identifier == "minecraft:material_instances" and bedrock_api is not None:
            for face, face_data in list(values.items()):
                if not isinstance(face_data, dict):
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
                values[face] = bedrock_api.Material(**material_kwargs)
        try:
            api_block.add_component(spec.build_api_component(values))
        except (TypeError, ValueError):
            continue

    temp_icon: Path | None = None
    if block.texture_path is not None and block.texture_path.is_file():
        temp_dir = Path(tempfile.mkdtemp(prefix="bedrock-studio-block-tex-"))
        temp_icon = temp_dir / f"{local_id}.png"
        shutil.copyfile(block.texture_path, temp_icon)
        texture = bedrock_api.TerrainTexture(full_id)
        texture.add_texture_with_dest(str(temp_icon).replace("\\", "/"), "textures/blocks/")
        api_block.add_texture(texture)

    try:
        api_block.build(addon)
    finally:
        if temp_icon is not None:
            shutil.rmtree(temp_icon.parent, ignore_errors=True)

    generated = Path(addon.bp_path + api_block.path) / f"{local_id}.json"
    if not generated.is_file():
        raise OSError(f"A API não gerou o arquivo do bloco em {generated}")

    data = json.loads(generated.read_text(encoding="utf-8"))
    data["format_version"] = block.format_version
    description = data["minecraft:block"].setdefault("description", {})
    if block.menu_category or block.menu_group or block.is_hidden_in_commands:
        menu = description.setdefault("menu_category", {})
        if block.menu_category:
            menu["category"] = block.menu_category
        if block.menu_group:
            menu["group"] = block.menu_group
        if block.is_hidden_in_commands:
            menu["is_hidden_in_commands"] = True
    data["minecraft:block"]["components"] = dict(block.components)
    generated.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    block.path = generated
    return generated


save_block = create_block
