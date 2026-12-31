"""Persistência local do estado da janela de edição por projeto."""

from __future__ import annotations

from PySide6.QtCore import QSettings

from .project import Project


class WorkspaceState:
    """Guarda pastas expandidas e abas abertas usando QSettings."""

    def __init__(self):
        self._settings = QSettings("BedrockAPI", "Bedrock Studio")

    @staticmethod
    def _key(project: Project, name: str) -> str:
        return f"workspace/{project.id}/{name}"

    def expanded_paths(self, project: Project) -> list[str]:
        value = self._settings.value(self._key(project, "expanded"), [])
        return [str(item) for item in value] if isinstance(value, list) else []

    def set_expanded_paths(self, project: Project, paths: list[str]) -> None:
        self._settings.setValue(self._key(project, "expanded"), sorted(set(paths)))

    def open_tabs(self, project: Project) -> list[str]:
        value = self._settings.value(self._key(project, "tabs"), [])
        return [str(item) for item in value] if isinstance(value, list) else []

    def set_open_tabs(self, project: Project, paths: list[str], active: str = "") -> None:
        self._settings.setValue(self._key(project, "tabs"), paths)
        self._settings.setValue(self._key(project, "active_tab"), active)

    def active_tab(self, project: Project) -> str:
        return str(self._settings.value(self._key(project, "active_tab"), ""))
