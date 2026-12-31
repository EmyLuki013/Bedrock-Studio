"""Estrutura padrão de pastas e arquivos de um projeto Bedrock."""

from __future__ import annotations

import json
import shutil
from dataclasses import dataclass, field
from pathlib import Path

from .icons import PACK_ICON_NAME, save_default_icon, save_icon_from_source
from .manifest import DEFAULT_LANGUAGE, LANGS_FILE, Manifest, update_lang_values
from .project import Project

BP_GROUP = "BP"
RP_GROUP = "RP"
TEXTS_FOLDER = "texts"
LANG_FILE = f"{DEFAULT_LANGUAGE}.lang"
IGNORED_NAMES = {".git", "__pycache__", ".bedrockstudio.json"}

BASE_FOLDERS = {
    "texts", "items", "textures", "biomes", "entities", "functions", "loot_tables",
    "recipes", "animations", "animation_controllers", "render_controllers",
    "models", "sounds", "scripts", "structures", "features", "feature_rules",
    "materials", "particles", "attachables", "item_catalog", "blocks",
    "dialogues", "spawn_rules", "trading", "tags", "mapping",
}
PROTECTED_FILES = {"manifest.json", "languages.json", "pack_icon.png", ".bedrockstudio.json"}


@dataclass
class FileNode:
    name: str
    path: Path
    is_dir: bool
    children: list["FileNode"] = field(default_factory=list)


def bp_folder(project: Project) -> Path:
    return project.folder / BP_GROUP / f"{project.name} BP"


def rp_folder(project: Project) -> Path:
    return project.folder / RP_GROUP / f"{project.name} RP"


def pack_folders(project: Project) -> tuple[Path, Path]:
    return bp_folder(project), rp_folder(project)


def create_default_structure(
    project: Project,
    icon_source: Path | str | None = None,
) -> None:
    """Cria BP/<Nome> BP e RP/<Nome> RP com manifest, texts/en_US.lang e pack_icon."""
    packs = [
        (bp_folder(project), "data"),
        (rp_folder(project), "resources"),
    ]
    lang_content = (
        f"pack.name={project.name}\n"
        f"pack.description={project.description}\n"
    )
    for pack, _pack_type in packs:
        pack.mkdir(parents=True, exist_ok=True)
        texts = pack / TEXTS_FOLDER
        texts.mkdir(exist_ok=True)
        (texts / LANG_FILE).write_text(lang_content, encoding="utf-8")
        (texts / LANGS_FILE).write_text(json.dumps([DEFAULT_LANGUAGE], indent=2) + "\n", encoding="utf-8")

        manifest = Manifest.default(pack, project.name, project.description)
        manifest.save()

        if icon_source is not None:
            save_icon_from_source(icon_source, pack)
        else:
            save_default_icon(pack)


def ensure_structure_for_import(project: Project) -> None:
    """Cria a estrutura padrão ao importar uma pasta que ainda não tem BP/RP."""
    if not project.exists:
        return
    has_bp = (project.folder / BP_GROUP).is_dir()
    has_rp = (project.folder / RP_GROUP).is_dir()
    if not has_bp and not has_rp:
        create_default_structure(project)
    icon = project.folder / PACK_ICON_NAME
    if not icon.is_file():
        save_default_icon(project.folder)


def rename_pack_folders(project: Project, old_name: str, new_name: str) -> None:
    """Mantém o nome das pastas de pacote sincronizado com o nome do projeto."""
    if old_name == new_name or not project.exists:
        return
    for group, suffix in ((BP_GROUP, "BP"), (RP_GROUP, "RP")):
        old_pack = project.folder / group / f"{old_name} {suffix}"
        new_pack = project.folder / group / f"{new_name} {suffix}"
        if old_pack.is_dir() and not new_pack.exists():
            old_pack.rename(new_pack)
            update_lang_values(new_pack / TEXTS_FOLDER / LANG_FILE, {"pack.name": new_name})


def sync_pack_icons(project: Project) -> None:
    """Copia o pack_icon da raiz para as pastas BP e RP, quando existirem."""
    root_icon = project.folder / PACK_ICON_NAME
    if not root_icon.is_file():
        return
    for pack in pack_folders(project):
        if pack.is_dir():
            shutil.copyfile(root_icon, pack / PACK_ICON_NAME)


def relative_key(project: Project, path: Path) -> str:
    try:
        return path.resolve().relative_to(project.folder.resolve()).as_posix()
    except ValueError:
        return ""


def resolve_key(project: Project, key: str) -> Path:
    return (project.folder / key).resolve()


def is_base_folder(project: Project, path: Path) -> bool:
    """Pastas estruturais do addon (BP, RP, <Nome> BP/RP e subpastas padrão)."""
    key = relative_key(project, path)
    if not key:
        return False
    parts = key.split("/")
    if parts[0] not in (BP_GROUP, RP_GROUP):
        return False
    if len(parts) == 1:
        return True
    if len(parts) == 2:
        return True
    if len(parts) == 3 and parts[2].lower() in BASE_FOLDERS:
        return True
    return False


def is_protected_file(path: Path) -> bool:
    return path.is_file() and path.name.lower() in PROTECTED_FILES


def is_custom_subfolder(project: Project, path: Path) -> bool:
    return path.is_dir() and not is_base_folder(project, path) and bool(relative_key(project, path))


def scan_folder(folder: Path, max_depth: int = 5, _depth: int = 0) -> list[FileNode]:
    """Lê o conteúdo real de uma pasta e devolve uma árvore ordenada."""
    if _depth >= max_depth or not folder.is_dir():
        return []
    nodes: list[FileNode] = []
    try:
        entries = sorted(folder.iterdir(), key=lambda item: (not item.is_dir(), item.name.lower()))
    except OSError:
        return []
    for entry in entries:
        if entry.name in IGNORED_NAMES:
            continue
        is_dir = entry.is_dir()
        children = scan_folder(entry, max_depth, _depth + 1) if is_dir else []
        nodes.append(FileNode(name=entry.name, path=entry, is_dir=is_dir, children=children))
    return nodes
