"""Criação e leitura básica de entidades (BP + RP, textura e modelo opcionais).

Componentes de entidade ainda não são registrados na API; por isso a edição é
mantida básica e preserva campos extras de projetos externos.
"""

from __future__ import annotations

import json
import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path

from .api_catalog import bedrock_api
from .item_service import read_lang_value
from .project import Project
from .project_structure import LANG_FILE, TEXTS_FOLDER


@dataclass
class EntityData:
    identifier: str = ""
    display_name: str = ""
    format_version: str = "1.20.80"
    texture_path: Path | None = None
    model_path: Path | None = None
    bp_path: Path = Path()
    rp_path: Path = Path()
    is_spawnable: bool = True
    is_summonable: bool = True
    is_experimental: bool = False
    texture: str = ""
    geometry: str = ""
    material: str = "entity_alphatest"

    @property
    def local_identifier(self) -> str:
        return self.identifier.split(":", 1)[-1]


def entity_kind(path: Path) -> str:
    if path.suffix.lower() != ".json" or not path.is_file():
        return ""
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return ""
    if not isinstance(data, dict):
        return ""
    if isinstance(data.get("minecraft:entity"), dict):
        return "bp"
    if isinstance(data.get("minecraft:client_entity"), dict):
        return "rp"
    return ""


def is_entity_path(path: Path) -> bool:
    return bool(entity_kind(path))


def find_entity_files(project: Project) -> list[Path]:
    bp = project.folder / "BP"
    rp = project.folder / "RP"
    paths: list[Path] = []
    for root in (bp, rp):
        if root.is_dir():
            paths.extend(p for p in root.rglob("*.json") if is_entity_path(p))
    return sorted(paths)


def lang_path(project: Project) -> Path:
    return project.folder / "RP" / f"{project.name} RP" / TEXTS_FOLDER / LANG_FILE


def load_entity(path: Path, project: Project | None = None) -> EntityData | None:
    kind = entity_kind(path)
    if not kind:
        return None
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    node = data["minecraft:entity" if kind == "bp" else "minecraft:client_entity"]
    desc = node.get("description") if isinstance(node.get("description"), dict) else {}
    identifier = str(desc.get("identifier", path.stem))
    display_name = ""
    if project is not None:
        display_name = read_lang_value(lang_path(project), f"entity.{identifier}.name") or read_lang_value(
            lang_path(project), f"entity.{identifier}"
        )
    textures = desc.get("textures") if isinstance(desc.get("textures"), dict) else {}
    geometry = desc.get("geometry") if isinstance(desc.get("geometry"), dict) else {}
    materials = desc.get("materials") if isinstance(desc.get("materials"), dict) else {}
    return EntityData(
        identifier=identifier,
        display_name=display_name,
        format_version=str(data.get("format_version", "1.20.80")),
        bp_path=path if kind == "bp" else Path(),
        rp_path=path if kind == "rp" else Path(),
        is_spawnable=bool(desc.get("is_spawnable", True)),
        is_summonable=bool(desc.get("is_summonable", True)),
        is_experimental=bool(desc.get("is_experimental", False)),
        texture=str(next(iter(textures.values()), "")),
        geometry=str(next(iter(geometry.values()), "")),
        material=str(next(iter(materials.values()), "entity_alphatest")),
    )


def create_entity(project: Project, entity: EntityData) -> tuple[Path, Path]:
    """Gera BP/RP/language via API e copia textura e modelo quando informados."""
    if bedrock_api is None:
        raise RuntimeError("A pasta api/addon_api não foi encontrada.")

    local_id = entity.local_identifier
    full_id = entity.identifier if ":" in entity.identifier else f"{project.namespace}:{local_id}"
    entity.identifier = full_id

    try:
        format_version = bedrock_api.FormatVersion(entity.format_version)
    except ValueError:
        format_version = bedrock_api.FormatVersion.v1_20_80

    addon = bedrock_api.Addon(project.name, str(project.folder), project.namespace)
    temp_tex_dir: Path | None = None
    if entity.texture_path is not None and entity.texture_path.is_file():
        temp_tex_dir = Path(tempfile.mkdtemp(prefix="bedrock-studio-entity-"))
        shutil.copyfile(entity.texture_path, temp_tex_dir / f"{local_id}.png")
        entity.texture = f"textures/entity/{local_id}"

    api_entity = bedrock_api.Entity(
        local_id, entity.display_name, str(temp_tex_dir or project.folder), format_version
    )
    api_entity.rp.add_material("default", entity.material or "entity_alphatest")
    if entity.texture:
        api_entity.rp.add_texture("default", entity.texture)

    rp_pack = Path(addon.rp_path)
    if entity.model_path is not None and entity.model_path.is_file():
        dest_folder = rp_pack / "models" / "entity"
        dest_folder.mkdir(parents=True, exist_ok=True)
        dest = dest_folder / f"{local_id}.geo.json"
        try:
            model = json.loads(entity.model_path.read_text(encoding="utf-8-sig"))
            geometries = model.get("minecraft:geometry") if isinstance(model, dict) else None
            if isinstance(geometries, list) and geometries and isinstance(geometries[0], dict):
                desc = geometries[0].setdefault("description", {})
                if isinstance(desc, dict):
                    desc["identifier"] = f"geometry.{local_id}"
                dest.write_text(json.dumps(model, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            else:
                shutil.copyfile(entity.model_path, dest)
        except (OSError, json.JSONDecodeError):
            shutil.copyfile(entity.model_path, dest)
        api_entity.rp.add_geometry("default", f"geometry.{local_id}")
        entity.geometry = f"geometry.{local_id}"

    try:
        api_entity.build(addon)
    finally:
        if temp_tex_dir is not None:
            shutil.rmtree(temp_tex_dir, ignore_errors=True)

    bp_path = Path(addon.bp_path + api_entity.bp.path) / f"{local_id}.json"
    rp_path = Path(addon.rp_path + api_entity.rp.path) / f"{local_id}.json"
    entity.bp_path = bp_path
    entity.rp_path = rp_path
    return bp_path, rp_path


def save_entity_file(path: Path, entity: EntityData, project: Project) -> None:
    """Salva alterações básicas preservando campos/componentes já existentes."""
    kind = entity_kind(path)
    if not kind:
        raise ValueError("Arquivo de entidade inválido.")
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    node_key = "minecraft:entity" if kind == "bp" else "minecraft:client_entity"
    node = data.setdefault(node_key, {})
    desc = node.setdefault("description", {})
    desc["identifier"] = entity.identifier
    data["format_version"] = entity.format_version

    if kind == "bp":
        desc["is_spawnable"] = entity.is_spawnable
        desc["is_summonable"] = entity.is_summonable
        desc["is_experimental"] = entity.is_experimental
    else:
        rp_pack = path.parent.parent
        if entity.texture_path is not None and entity.texture_path.is_file():
            dest_folder = rp_pack / "textures" / "entity"
            dest_folder.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(entity.texture_path, dest_folder / f"{entity.local_identifier}.png")
            entity.texture = f"textures/entity/{entity.local_identifier}"
        if entity.model_path is not None and entity.model_path.is_file():
            dest_folder = rp_pack / "models" / "entity"
            dest_folder.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(entity.model_path, dest_folder / f"{entity.local_identifier}.geo.json")
            entity.geometry = f"geometry.{entity.local_identifier}"
        if entity.texture:
            desc.setdefault("textures", {})["default"] = entity.texture
        if entity.geometry:
            desc.setdefault("geometry", {})["default"] = entity.geometry
        if entity.material:
            desc.setdefault("materials", {})["default"] = entity.material

    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if entity.display_name:
        lang = lang_path(project)
        text = f"entity.{entity.identifier}.name={entity.display_name}"
        lines = lang.read_text(encoding="utf-8-sig").splitlines() if lang.is_file() else []
        key = text.split("=", 1)[0]
        lines = [line for line in lines if not line.strip().startswith(f"{key}=")]
        lines.append(text)
        lang.parent.mkdir(parents=True, exist_ok=True)
        lang.write_text("\n".join(lines) + "\n", encoding="utf-8")
