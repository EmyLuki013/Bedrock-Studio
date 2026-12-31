from __future__ import annotations

import json
from pathlib import Path

from PySide6.QtCore import QStandardPaths

from .icons import PACK_ICON_NAME, project_icon_path, save_default_icon, save_icon_from_source
from .project import METADATA_FILE, Project, _now, slugify_namespace
from .project_structure import (
    create_default_structure,
    ensure_structure_for_import,
    rename_pack_folders,
    sync_pack_icons,
)


class ProjectManager:
    """Gerencia o registro de projetos do Bedrock Studio e sua persistência."""

    def __init__(self, storage_path: Path | str | None = None):
        if storage_path is None:
            base = Path(QStandardPaths.writableLocation(QStandardPaths.AppDataLocation))
            self.storage_path = base / "projects.json"
        else:
            self.storage_path = Path(storage_path)
        self._projects: list[Project] = []
        self.load()

    @property
    def projects(self) -> list[Project]:
        return list(self._projects)

    def load(self) -> None:
        self._projects = []
        if not self.storage_path.is_file():
            return
        try:
            data = json.loads(self.storage_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return
        if not isinstance(data, list):
            return
        for entry in data:
            if isinstance(entry, dict) and entry.get("name"):
                self._projects.append(Project.from_dict(entry))

    def save(self) -> None:
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps([project.to_dict() for project in self._projects], indent=2, ensure_ascii=False)
        self.storage_path.write_text(payload, encoding="utf-8")

    def get(self, project_id: str) -> Project | None:
        return next((item for item in self._projects if item.id == project_id), None)

    def create(
        self,
        project: Project,
        create_structure: bool = True,
        icon_source: Path | str | None = None,
    ) -> Project:
        """Registra um novo projeto e cria BP/RP com manifest, texts e pack_icon."""
        if any(item.path.lower() == project.path.lower() for item in self._projects):
            raise ValueError("Já existe um projeto registrado neste caminho.")

        folder = project.folder
        if create_structure:
            folder.mkdir(parents=True, exist_ok=True)
            create_default_structure(project, icon_source=icon_source)
            if icon_source is not None:
                save_icon_from_source(icon_source, folder)
            else:
                save_default_icon(folder)
            project.icon = PACK_ICON_NAME
            project.write_metadata()

        self._projects.append(project)
        self.save()
        return project

    def update(
        self,
        project: Project,
        icon_source: Path | str | None = None,
        use_default_icon: bool = False,
    ) -> Project:
        """Atualiza os dados de um projeto registrado."""
        index = next((i for i, item in enumerate(self._projects) if item.id == project.id), None)
        if index is None:
            raise ValueError("Projeto não encontrado.")
        previous = self._projects[index]
        if project.exists:
            stored = Project.read_metadata(previous.folder)
            old_name = stored.name if stored and stored.name else previous.name
            rename_pack_folders(project, old_name, project.name)
        project.updated_at = _now()
        self._projects[index] = project
        if project.exists:
            if icon_source is not None:
                save_icon_from_source(icon_source, project.folder)
                project.icon = PACK_ICON_NAME
            elif use_default_icon or project_icon_path(project) is None:
                save_default_icon(project.folder)
                project.icon = PACK_ICON_NAME
            sync_pack_icons(project)
        project.write_metadata()
        self.save()
        return project

    def remove(self, project_id: str, delete_files: bool = False) -> None:
        """Remove um projeto do registro; opcionalmente apaga a pasta do disco."""
        project = self.get(project_id)
        if project is None:
            return
        self._projects = [item for item in self._projects if item.id != project_id]
        self.save()
        if delete_files and project.exists:
            import shutil
            shutil.rmtree(project.folder)

    def import_from(self, source: Path | str) -> Project:
        """Importa um projeto a partir de uma pasta ou do arquivo .bedrockstudio.json."""
        source = Path(source).resolve()
        if source.is_file() and source.name == METADATA_FILE:
            project = Project.read_metadata(source.parent)
            folder = source.parent
        elif source.is_dir():
            project = Project.read_metadata(source)
            folder = source
        else:
            raise ValueError("Selecione uma pasta de projeto ou um arquivo .bedrockstudio.json.")

        if project is None:
            name = folder.name.replace("_", " ").strip().title() or "Novo Addon"
            namespace = slugify_namespace(folder.name) or "addon"
            project = Project(name=name, namespace=namespace, path=str(folder))
        else:
            if not project.name:
                project.name = folder.name
            if not project.namespace:
                project.namespace = slugify_namespace(folder.name) or "addon"

        if any(item.path.lower() == project.path.lower() for item in self._projects):
            raise ValueError("Este projeto já está importado.")

        project.path = str(folder)
        if folder.is_dir():
            ensure_structure_for_import(project)
            if project_icon_path(project) is None:
                save_default_icon(folder)
                project.icon = PACK_ICON_NAME
            elif not project.icon:
                project.icon = PACK_ICON_NAME
            if not (folder / METADATA_FILE).exists():
                project.write_metadata()

        self._projects.append(project)
        self.save()
        return project
