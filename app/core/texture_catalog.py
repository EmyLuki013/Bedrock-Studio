"""Leitura e escrita de item_texture.json e terrain_texture.json."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .project import Project

ITEM_TEXTURE_FILE = "item_texture.json"
TERRAIN_TEXTURE_FILE = "terrain_texture.json"
TEXTURE_FILES = {
    ITEM_TEXTURE_FILE: "items",
    TERRAIN_TEXTURE_FILE: "blocks",
}


@dataclass
class TextureEntry:
    identifier: str
    textures: str


@dataclass
class ItemTextureData:
    path: Path
    resource_pack_name: str = ""
    texture_name: str = "atlas.items"
    entries: list[TextureEntry] = field(default_factory=list)
    extra_fields: dict[str, Any] = field(default_factory=dict)


TextureAtlasData = ItemTextureData


@dataclass
class TextureAtlasInfo:
    label: str
    default_atlas: str
    dest_folder: str
    component_hint: str


ATLAS_INFO = {
    "items": TextureAtlasInfo("Texturas de Itens", "atlas.items", "textures/items", "minecraft:icon"),
    "blocks": TextureAtlasInfo("Texturas de Terreno", "atlas.terrain", "textures/blocks", "minecraft:material_instances"),
}


def atlas_kind(path: Path) -> str:
    return TEXTURE_FILES.get(path.name, "items")


def item_texture_path(project: Project) -> Path:
    return project.folder / "RP" / f"{project.name} RP" / "textures" / ITEM_TEXTURE_FILE


def terrain_texture_path(project: Project) -> Path:
    return project.folder / "RP" / f"{project.name} RP" / "textures" / TERRAIN_TEXTURE_FILE


def texture_atlas_path(project: Project, kind: str) -> Path:
    return terrain_texture_path(project) if kind == "blocks" else item_texture_path(project)


def load_item_textures(path: Path, kind: str | None = None) -> ItemTextureData:
    kind = kind or atlas_kind(path)
    info = ATLAS_INFO[kind]
    data = ItemTextureData(path=path, resource_pack_name=path.parent.parent.name, texture_name=info.default_atlas)
    if not path.is_file():
        return data
    try:
        content = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return data
    if not isinstance(content, dict):
        return data
    data.resource_pack_name = str(content.get("resource_pack_name", data.resource_pack_name))
    data.texture_name = str(content.get("texture_name", info.default_atlas))
    data.extra_fields = {
        key: value
        for key, value in content.items()
        if key not in ("resource_pack_name", "texture_name", "texture_data")
    }
    texture_data = content.get("texture_data")
    if isinstance(texture_data, dict):
        for identifier, value in texture_data.items():
            textures = value.get("textures", "") if isinstance(value, dict) else str(value)
            data.entries.append(TextureEntry(str(identifier), str(textures)))
    return data


def save_item_textures(data: ItemTextureData) -> None:
    texture_data = {
        entry.identifier.strip(): {"textures": entry.textures.strip()}
        for entry in data.entries
        if entry.identifier.strip()
    }
    payload = dict(data.extra_fields)
    payload.update(
        {
            "resource_pack_name": data.resource_pack_name,
            "texture_name": data.texture_name,
            "texture_data": texture_data,
        }
    )
    data.path.parent.mkdir(parents=True, exist_ok=True)
    data.path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def texture_identifiers(project: Project, kind: str = "items") -> list[str]:
    """Identificadores recomendados para o componente de textura/ícone anexado."""
    data = load_item_textures(texture_atlas_path(project, kind), kind)
    return [entry.identifier for entry in data.entries if entry.identifier]
