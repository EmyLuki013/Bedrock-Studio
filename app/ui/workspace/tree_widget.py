"""Árvore de arquivos do addon com menu de contexto e arrastar/soltar."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QMimeData, Qt, Signal
from PySide6.QtGui import QDrag, QDragEnterEvent, QDragMoveEvent, QDropEvent
from PySide6.QtWidgets import QAbstractItemView, QMenu, QTreeWidget, QTreeWidgetItem

from core.project import Project
from core.project_structure import (
    is_base_folder,
    is_protected_file,
    relative_key,
)

PATH_MIME = "application/x-bedrock-studio-path"


class ProjectTree(QTreeWidget):
    open_requested = Signal(str)
    create_folder_requested = Signal(str)
    rename_requested = Signal(str)
    delete_requested = Signal(str)
    new_item_requested = Signal()
    new_block_requested = Signal()
    new_entity_requested = Signal()
    move_requested = Signal(str, str)
    expanded_changed = Signal()

    def __init__(self, project: Project, parent=None):
        super().__init__(parent)
        self.project = project
        self.setDragEnabled(True)
        self.setAcceptDrops(True)
        self.setDragDropMode(QAbstractItemView.DragDropMode.DragOnly)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._show_menu)
        self.itemClicked.connect(self._on_clicked)
        self.itemExpanded.connect(lambda *_: self.expanded_changed.emit())
        self.itemCollapsed.connect(lambda *_: self.expanded_changed.emit())

    @staticmethod
    def item_path(item: QTreeWidgetItem | None) -> Path | None:
        if item is None:
            return None
        return Path(str(item.data(0, Qt.ItemDataRole.UserRole)))

    def _on_clicked(self, item: QTreeWidgetItem, _column: int) -> None:
        path = self.item_path(item)
        if path is not None and path.is_file():
            self.open_requested.emit(str(path))

    def expanded_keys(self) -> list[str]:
        paths: list[str] = []
        for index in range(self.topLevelItemCount()):
            paths.extend(self._collect_expanded(self.topLevelItem(index)))
        return paths

    def _collect_expanded(self, item: QTreeWidgetItem) -> list[str]:
        result: list[str] = []
        if item.isExpanded():
            result.append(relative_key(self.project, self.item_path(item)))
            for child_index in range(item.childCount()):
                result.extend(self._collect_expanded(item.child(child_index)))
        return result

    def apply_expanded_keys(self, keys: list[str]) -> None:
        wanted = set(keys)
        for index in range(self.topLevelItemCount()):
            self._apply_expanded(self.topLevelItem(index), wanted)

    def _apply_expanded(self, item: QTreeWidgetItem, wanted: set[str]) -> None:
        key = relative_key(self.project, self.item_path(item))
        if key in wanted:
            item.setExpanded(True)
        for child_index in range(item.childCount()):
            self._apply_expanded(item.child(child_index), wanted)

    def _show_menu(self, position) -> None:
        item = self.itemAt(position)
        menu = QMenu(self)
        if item is None:
            self._add_new_menu(menu)
            menu.exec(self.viewport().mapToGlobal(position))
            return
        path = self.item_path(item)
        if path is None:
            return
        base = is_base_folder(self.project, path)
        protected_file = is_protected_file(path)

        if path.is_file():
            menu.addAction("Abrir", lambda: self.open_requested.emit(str(path)))
        else:
            menu.addAction(
                "Recolher pasta" if item.isExpanded() else "Expandir pasta",
                lambda: item.setExpanded(not item.isExpanded()),
            )
        menu.addSeparator()
        self._add_new_menu(menu)
        if path.is_dir():
            menu.addAction("Nova pasta...", lambda: self.create_folder_requested.emit(str(path)))
        if base or protected_file:
            note = menu.addAction("Pasta/base protegida: não pode ser renomeada")
            note.setEnabled(False)
        else:
            menu.addAction("Renomear...", lambda: self.rename_requested.emit(str(path)))
        menu.addSeparator()
        delete_action = menu.addAction("Excluir...", lambda: self.delete_requested.emit(str(path)))
        delete_action.setObjectName("danger")
        menu.exec(self.viewport().mapToGlobal(position))

    def _add_new_menu(self, menu: QMenu) -> None:
        new_menu = menu.addMenu("+ Novo")
        new_menu.addAction("Item...", self.new_item_requested.emit)
        new_menu.addAction("Bloco...", self.new_block_requested.emit)
        new_menu.addAction("Entidade...", self.new_entity_requested.emit)

    def startDrag(self, supportedActions) -> None:
        item = self.currentItem()
        path = self.item_path(item)
        if path is None or is_base_folder(self.project, path):
            return
        drag = QDrag(self)
        mime = QMimeData()
        mime.setData(PATH_MIME, str(path.resolve()).encode("utf-8"))
        drag.setMimeData(mime)
        drag.exec(supportedActions)

    def _can_drop(self, source: Path, target: Path) -> bool:
        if not source.exists() or not target.is_dir():
            return False
        if is_base_folder(self.project, source):
            return False
        target_key = relative_key(self.project, target)
        source_key = relative_key(self.project, source)
        if not target_key or not source_key:
            return False
        tparts, sparts = target_key.split("/"), source_key.split("/")
        if len(tparts) < 3 or len(sparts) < 4:
            return False
        if len(tparts) == 2 or tparts[0] not in ("BP", "RP"):
            return False
        if source.parent == target or target == source or target in source.parents:
            return False
        return tparts[0] == sparts[0] and tparts[2].lower() == sparts[2].lower()

    def _accept_event(self, event) -> None:
        source = self._mime_path(event.mimeData())
        target = self.item_path(self.itemAt(event.position().toPoint()))
        if source and target and self._can_drop(source, target):
            event.acceptProposedAction()
        else:
            event.ignore()

    @staticmethod
    def _mime_path(mime: QMimeData) -> Path | None:
        if not mime.hasFormat(PATH_MIME):
            return None
        return Path(bytes(mime.data(PATH_MIME)).decode("utf-8"))

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        self._accept_event(event)

    def dragMoveEvent(self, event: QDragMoveEvent) -> None:
        self._accept_event(event)

    def dropEvent(self, event: QDropEvent) -> None:
        source = self._mime_path(event.mimeData())
        target = self.item_path(self.itemAt(event.position().toPoint()))
        if source and target and self._can_drop(source, target):
            self.move_requested.emit(str(source), str(target))
            event.acceptProposedAction()
        else:
            event.ignore()
