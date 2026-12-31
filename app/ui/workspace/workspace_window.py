"""Janela de trabalho do addon: abas, árvore persistente e editores em blocos."""

from __future__ import annotations

import shutil
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QMenu,
    QFrame,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QStatusBar,
    QTabWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from core.block_service import create_block, is_block_path, load_block, save_block
from core.entity_service import (
    create_entity,
    entity_kind,
    is_entity_path,
    load_entity,
    save_entity_file,
)
from core.icons import icon_for_project
from core.item_service import ItemData, create_item, is_item_path, load_item, save_item
from core.manifest import MANIFEST_FILE, Manifest, update_lang_values
from core.project import Project
from core.texture_catalog import TEXTURE_FILES
from ui.workspace.texture_atlas_editor import TextureAtlasEditor
from core.project_structure import (
    LANG_FILE,
    TEXTS_FOLDER,
    FileNode,
    bp_folder,
    is_base_folder,
    is_protected_file,
    relative_key,
    resolve_key,
    scan_folder,
)
from core.workspace_state import WorkspaceState
from ui.workspace.entity_dialog import NewEntityDialog
from ui.workspace.entity_editor import EntityEditor
from ui.workspace.item_dialog import NewBlockDialog, NewItemDialog
from ui.workspace.item_editor import BlockEditor, ItemEditor
from ui.workspace.manifest_editor import ManifestEditor
from ui.workspace.image_viewer import ImageViewer
from ui.workspace.tree_widget import ProjectTree

IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}


class WorkspaceWindow(QMainWindow):
    def __init__(self, project: Project, parent=None):
        super().__init__(parent)
        self.project = project
        self.state = WorkspaceState()
        self._tab_keys: dict[QWidget, str] = {}
        self._dirty: dict[QWidget, bool] = {}
        self._loading_state = False
        self._expanded_override: list[str] | None = None

        self.setWindowTitle(f"Bedrock Studio — {project.name}")
        self.setMinimumSize(1000, 660)
        self.resize(1220, 780)
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

        self._build_ui()
        self._connect_tree()
        self._populate_tree()
        self._restore_tabs()

    def _build_ui(self) -> None:
        central = QWidget()
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addWidget(self._build_toolbar())

        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)
        body.addWidget(self._build_sidebar())
        body.addWidget(self._build_tabs(), 1)
        root.addLayout(body)
        self.setCentralWidget(central)

    def _build_toolbar(self) -> QFrame:
        toolbar = QFrame()
        toolbar.setObjectName("Toolbar")
        toolbar.setContentsMargins(16, 8, 16, 8)
        layout = QHBoxLayout(toolbar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        back = QPushButton("←  Projetos")
        back.setObjectName("secondary")
        back.clicked.connect(self.close)
        layout.addWidget(back)

        icon = QLabel()
        icon.setPixmap(icon_for_project(self.project, 30))
        layout.addWidget(icon)
        name = QLabel(self.project.name)
        name.setObjectName("CardTitle")
        layout.addWidget(name)
        chip = QLabel(self.project.namespace)
        chip.setObjectName("CardChip")
        layout.addWidget(chip)
        layout.addStretch()

        new_button = QPushButton("+ Novo")
        new_button.setObjectName("secondary")
        new_menu = QMenu(new_button)
        new_menu.addAction("Item...", lambda: self._create_new("item"))
        new_menu.addAction("Bloco...", lambda: self._create_new("block"))
        new_menu.addAction("Entidade...", lambda: self._create_new("entity"))
        new_button.setMenu(new_menu)
        layout.addWidget(new_button)

        self.reload_action = QPushButton("Recarregar")
        self.reload_action.setObjectName("cardAction")
        self.reload_action.clicked.connect(self._reload)
        layout.addWidget(self.reload_action)

        self.save_action = QPushButton("Salvar")
        self.save_action.setObjectName("primary")
        self.save_action.setEnabled(False)
        self.save_action.clicked.connect(self._save)
        layout.addWidget(self.save_action)
        return toolbar

    def _build_sidebar(self) -> QFrame:
        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(268)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(14, 18, 14, 16)
        layout.setSpacing(8)

        section = QLabel("ESTRUTURA DO ADDON")
        section.setObjectName("SidebarSection")
        layout.addWidget(section)

        self.tree = ProjectTree(self.project)
        self.tree.setObjectName("FileTree")
        self.tree.setHeaderHidden(True)
        self.tree.setFrameShape(QFrame.Shape.NoFrame)
        self.tree.setIndentation(14)
        layout.addWidget(self.tree, 1)

        hint = QLabel(
            "Botão direito: nova pasta, renomear ou excluir. Arraste itens para subpastas."
        )
        hint.setObjectName("Hint")
        hint.setWordWrap(True)
        layout.addWidget(hint)
        return sidebar

    def _build_tabs(self) -> QTabWidget:
        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.setMovable(True)
        self.tabs.setDocumentMode(False)
        self.tabs.tabCloseRequested.connect(self._close_tab)
        self.tabs.currentChanged.connect(self._on_tab_changed)
        return self.tabs

    # ---------------- Árvore de arquivos ----------------

    def _connect_tree(self) -> None:
        self.tree.open_requested.connect(self._open_path_string)
        self.tree.create_folder_requested.connect(self._create_folder)
        self.tree.rename_requested.connect(self._rename_path)
        self.tree.delete_requested.connect(self._delete_path)
        self.tree.new_item_requested.connect(lambda: self._create_new("item"))
        self.tree.new_block_requested.connect(lambda: self._create_new("block"))
        self.tree.new_entity_requested.connect(lambda: self._create_new("entity"))
        self.tree.move_requested.connect(self._move_path)
        self.tree.expanded_changed.connect(self._persist_expanded)

    def _populate_tree(self) -> None:
        self._loading_state = True
        expanded = self._expanded_override if self._expanded_override is not None else self.state.expanded_paths(self.project)
        self._expanded_override = None
        self.tree.clear()
        for node in scan_folder(self.project.folder):
            self.tree.addTopLevelItem(self._make_item(node))
        if expanded:
            self.tree.apply_expanded_keys(expanded)
        else:
            for index in range(self.tree.topLevelItemCount()):
                top = self.tree.topLevelItem(index)
                if top.text(0).endswith(("BP", "RP")):
                    top.setExpanded(True)
        self._loading_state = False

    def _make_item(self, node: FileNode) -> QTreeWidgetItem:
        icon = "📁" if node.is_dir else FILE_ICONS.get(node.path.suffix.lower(), "•")
        item = QTreeWidgetItem([f"{icon}  {node.name}"])
        item.setData(0, Qt.ItemDataRole.UserRole, str(node.path))
        if node.path.name in (MANIFEST_FILE, "BP", "RP") or is_base_folder(self.project, node.path):
            font = item.font(0)
            font.setBold(True)
            item.setFont(0, font)
        for child in node.children:
            item.addChild(self._make_item(child))
        return item

    def _persist_expanded(self) -> None:
        if not self._loading_state:
            self.state.set_expanded_paths(self.project, self.tree.expanded_keys())

    def _select_tree_path(self, path: Path) -> None:
        target = str(path.resolve())
        for index in range(self.tree.topLevelItemCount()):
            found = self._find_item(self.tree.topLevelItem(index), target)
            if found is not None:
                self.tree.setCurrentItem(found)
                return

    @classmethod
    def _find_item(cls, item: QTreeWidgetItem, target: str) -> QTreeWidgetItem | None:
        if str(item.data(0, Qt.ItemDataRole.UserRole)) == target:
            return item
        for child_index in range(item.childCount()):
            found = cls._find_item(item.child(child_index), target)
            if found is not None:
                return found
        return None

    # ---------------- Abas ----------------

    def _key_of(self, widget: QWidget | None) -> str:
        return self._tab_keys.get(widget, "") if widget is not None else ""

    @staticmethod
    def _editor_of(widget: QWidget | None) -> QWidget | None:
        return widget.widget() if isinstance(widget, QScrollArea) else widget

    def _open_path_string(self, path_str: str) -> None:
        self._open_path(Path(path_str))

    def _open_path(self, path: Path, restore: bool = False) -> None:
        key = relative_key(self.project, path)
        if not key or not path.exists():
            if not restore:
                QMessageBox.warning(self, "Arquivo não encontrado", f"O caminho '{path}' não existe.")
            return
        for index in range(self.tabs.count()):
            if self._key_of(self.tabs.widget(index)) == key:
                self.tabs.setCurrentIndex(index)
                return

        widget = self._make_editor(path)
        self._tab_keys[widget] = key
        self._dirty[widget] = False
        index = self.tabs.addTab(widget, Path(key).name)
        self.tabs.setTabToolTip(index, str(path))
        editor = self._editor_of(widget)
        if isinstance(editor, (ManifestEditor, ItemEditor, BlockEditor, EntityEditor, TextureAtlasEditor)):
            editor.modified_changed.connect(lambda dirty, w=widget: self._on_editor_modified(w, dirty))
        if not restore:
            self.tabs.setCurrentIndex(index)
            if isinstance(widget, ImageViewer):
                self.status_bar.showMessage(f"Imagem aberta: {path}")
            else:
                self.status_bar.showMessage(str(path))

    @staticmethod
    def _scrollable(widget: QWidget) -> QScrollArea:
        scroll = QScrollArea()
        scroll.setObjectName("ProjectScroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setWidget(widget)
        return scroll

    def _make_editor(self, path: Path) -> QWidget:
        if path.name == MANIFEST_FILE and path.is_file():
            return self._scrollable(ManifestEditor(Manifest.load(path, self.project.name)))
        if path.name in TEXTURE_FILES and path.is_file():
            return self._scrollable(TextureAtlasEditor(path, self.project))
        if is_block_path(path):
            block = load_block(path, self.project)
            if block is not None:
                return self._scrollable(BlockEditor(block, self.project))
        if is_item_path(path):
            item = load_item(path, self.project)
            if item is not None:
                return self._scrollable(ItemEditor(item, self.project))
        if is_entity_path(path):
            entity = load_entity(path, self.project)
            if entity is not None:
                local_id = entity.local_identifier
                BP = self.project.folder / "BP" / f"{self.project.name} BP" / "entities" / f"{local_id}.json"
                RP = self.project.folder / "RP" / f"{self.project.name} RP" / "entity" / f"{local_id}.json"
                sibling = RP if entity_kind(path) == "bp" else BP
                return self._scrollable(
                    EntityEditor(entity, path, sibling if sibling.is_file() else None, self._open_path)
                )
        if path.suffix.lower() in IMAGE_SUFFIXES:
            return ImageViewer(path)
        return self._placeholder(path)

    @staticmethod
    def _placeholder(path: Path) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(8)
        title = QLabel("Editor em blocos em construção" if path.is_file() else "Pasta selecionada")
        title.setObjectName("EmptyTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint = QLabel(f"{path.name}\n{path}")
        hint.setObjectName("EmptyHint")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        layout.addWidget(hint)
        return panel

    def _on_editor_modified(self, widget: QWidget, dirty: bool) -> None:
        self._dirty[widget] = dirty
        index = self.tabs.indexOf(widget)
        if index >= 0:
            self.tabs.setTabText(index, self._tab_title(self._key_of(widget), dirty))
        if self.tabs.currentWidget() is widget:
            self._update_save_action()

    @staticmethod
    def _tab_title(key: str, dirty: bool) -> str:
        name = Path(key).name if key else "Início"
        return f"* {name}" if dirty else name

    def _on_tab_changed(self, _index: int) -> None:
        self._update_save_action()
        key = self._key_of(self.tabs.currentWidget())
        if key:
            self.status_bar.showMessage(str(resolve_key(self.project, key)))
        if not self._loading_state:
            self._persist_tabs()

    def _update_save_action(self) -> None:
        widget = self.tabs.currentWidget()
        editor = self._editor_of(widget)
        editable = isinstance(editor, (ManifestEditor, ItemEditor, BlockEditor, EntityEditor, TextureAtlasEditor))
        self.save_action.setEnabled(editable and self._dirty.get(widget, False))
        if isinstance(editor, ItemEditor):
            self.save_action.setText("Salvar item")
        elif isinstance(editor, BlockEditor):
            self.save_action.setText("Salvar bloco")
        elif isinstance(editor, EntityEditor):
            self.save_action.setText("Salvar entidade")
        elif isinstance(editor, TextureAtlasEditor):
            self.save_action.setText("Salvar texturas")
        elif isinstance(editor, ManifestEditor):
            self.save_action.setText("Salvar manifesto")
        else:
            self.save_action.setText("Salvar")

    def _persist_tabs(self) -> None:
        if self._loading_state:
            return
        keys = [self._key_of(self.tabs.widget(i)) for i in range(self.tabs.count())]
        keys = [key for key in keys if key]
        self.state.set_open_tabs(self.project, keys, self._key_of(self.tabs.currentWidget()))

    def _restore_tabs(self) -> None:
        self._loading_state = True
        saved = self.state.open_tabs(self.project)
        active = self.state.active_tab(self.project)
        for key in saved:
            self._open_path(resolve_key(self.project, key), restore=True)
        if self.tabs.count() == 0:
            self._open_path(bp_folder(self.project) / MANIFEST_FILE, restore=True)
        for index in range(self.tabs.count()):
            if self._key_of(self.tabs.widget(index)) == active:
                self.tabs.setCurrentIndex(index)
                break
        self._loading_state = False
        self._update_save_action()
        self._persist_tabs()

    def _close_tab(self, index: int) -> None:
        widget = self.tabs.widget(index)
        if self._dirty.get(widget) and not self._confirm_discard(Path(self._key_of(widget)).name):
            return
        self.tabs.removeTab(index)
        self._tab_keys.pop(widget, None)
        self._dirty.pop(widget, None)
        widget.deleteLater()
        self._persist_tabs()

    def _confirm_discard(self, name: str = "este arquivo") -> bool:
        answer = QMessageBox.question(
            self,
            "Alterações não salvas",
            f"Há alterações não salvas em '{name}'. Deseja descartá-las?",
            QMessageBox.StandardButton.Discard | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Cancel,
        )
        return answer == QMessageBox.StandardButton.Discard

    # ---------------- Salvar / recarregar ----------------

    def _save(self) -> bool:
        widget = self.tabs.currentWidget()
        editor = self._editor_of(widget)
        if isinstance(editor, TextureAtlasEditor):
            editor.apply_to_data()
            error = editor.validate()
            if error:
                QMessageBox.warning(self, "Textura inválida", error)
                return False
            try:
                editor.save()
            except OSError as exc:
                QMessageBox.critical(self, "Não foi possível salvar as texturas", str(exc))
                return False
            self._dirty[widget] = False
            self.tabs.setTabText(self.tabs.indexOf(widget), self._tab_title(self._key_of(widget), False))
            self._update_save_action()
            self._populate_tree()
            self.status_bar.showMessage(f"Texturas salvas: {editor.data.path}", 5000)
            return True

        if isinstance(editor, ItemEditor) and editor.item is not None:
            editor.apply_to_item()
            error = editor.validate()
            if error:
                QMessageBox.warning(self, "Item inválido", error)
                return False
            try:
                path = save_item(self.project, editor.item)
            except (OSError, ValueError, RuntimeError) as exc:
                QMessageBox.critical(self, "Não foi possível salvar o item", str(exc))
                return False
            self._dirty[widget] = False
            self.tabs.setTabText(self.tabs.indexOf(widget), self._tab_title(self._key_of(widget), False))
            self._update_save_action()
            self._populate_tree()
            self.status_bar.showMessage(f"Item salvo pela API: {path}", 5000)
            return True

        if isinstance(editor, BlockEditor) and editor.item is not None:
            editor.apply_to_item()
            error = editor.validate()
            if error:
                QMessageBox.warning(self, "Bloco inválido", error)
                return False
            try:
                path = save_block(self.project, editor.item)
            except (OSError, ValueError, RuntimeError) as exc:
                QMessageBox.critical(self, "Não foi possível salvar o bloco", str(exc))
                return False
            self._dirty[widget] = False
            self.tabs.setTabText(self.tabs.indexOf(widget), self._tab_title(self._key_of(widget), False))
            self._update_save_action()
            self._populate_tree()
            self.status_bar.showMessage(f"Bloco salvo pela API: {path}", 5000)
            return True

        if isinstance(editor, EntityEditor):
            editor.apply_to_entity()
            error = editor.validate()
            if error:
                QMessageBox.warning(self, "Entidade inválida", error)
                return False
            try:
                save_entity_file(editor.path, editor.entity, self.project)
            except (OSError, ValueError) as exc:
                QMessageBox.critical(self, "Não foi possível salvar a entidade", str(exc))
                return False
            self._dirty[widget] = False
            self.tabs.setTabText(self.tabs.indexOf(widget), self._tab_title(self._key_of(widget), False))
            self._update_save_action()
            self._populate_tree()
            self.status_bar.showMessage(f"Entidade salva: {editor.path}", 5000)
            return True

        if isinstance(editor, ManifestEditor) and editor.manifest is not None:
            editor.apply_to_manifest()
            error = editor.validate()
            if error:
                QMessageBox.warning(self, "Manifesto inválido", error)
                return False
            try:
                editor.manifest.save()
                self._sync_sibling_lang(editor.manifest)
            except OSError as exc:
                QMessageBox.critical(self, "Não foi possível salvar", str(exc))
                return False
            self._dirty[widget] = False
            self.tabs.setTabText(self.tabs.indexOf(widget), self._tab_title(self._key_of(widget), False))
            self._update_save_action()
            self.status_bar.showMessage(f"Manifesto salvo: {editor.manifest.path}", 5000)
            return True
        return True

    @staticmethod
    def _sync_sibling_lang(manifest: Manifest) -> None:
        """Mantém pack.name/pack.description do outro pacote alinhados."""
        parent = manifest.path.parent
        group = parent.parent.name.upper()
        if group not in ("BP", "RP"):
            return
        sibling_group = "RP" if group == "BP" else "BP"
        base_name = parent.name.rsplit(" ", 1)[0]
        lang = (
            parent.parent.parent
            / sibling_group
            / f"{base_name} {sibling_group}"
            / TEXTS_FOLDER
            / LANG_FILE
        )
        if lang.is_file():
            update_lang_values(
                lang,
                {
                    manifest.header_name: manifest.display_name,
                    manifest.header_description: manifest.display_description,
                },
            )

    def _reload(self) -> None:
        widget = self.tabs.currentWidget()
        key = self._key_of(widget)
        if not key:
            return
        if self._dirty.get(widget) and not self._confirm_discard(Path(key).name):
            return
        self._close_tab(self.tabs.indexOf(widget))
        self._open_path(resolve_key(self.project, key))

    def has_unsaved_changes(self) -> bool:
        return any(self._dirty.values())

    # ---------------- Ações da árvore ----------------

    def _create_new(self, kind: str = "item") -> None:
        dialog_cls = {"item": NewItemDialog, "block": NewBlockDialog, "entity": NewEntityDialog}[kind]
        dialog = dialog_cls(self.project, parent=self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        try:
            if kind == "entity":
                bp_path, rp_path = create_entity(self.project, dialog.result_entity)
                paths = [bp_path, rp_path]
                identifier = dialog.result_entity.identifier
            else:
                generator = create_item if kind == "item" else create_block
                paths = [generator(self.project, dialog.result_item)]
                identifier = dialog.result_item.identifier
        except (OSError, ValueError, RuntimeError) as exc:
            QMessageBox.critical(self, "Não foi possível criar", str(exc))
            return
        self._populate_tree()
        for path in paths:
            self._select_tree_path(path)
            self._open_path(path)
        noun = {"item": "Item", "block": "Bloco", "entity": "Entidade"}[kind]
        self.status_bar.showMessage(f"{noun} '{identifier}' criado", 6000)

    def _create_folder(self, parent_str: str) -> None:
        parent = Path(parent_str)
        name, ok = QInputDialog.getText(self, "Nova pasta", "Nome da pasta:")
        name = name.strip()
        if not ok or not name:
            return
        if "/" in name or "\\" in name or name in (".", ".."):
            QMessageBox.warning(self, "Nome inválido", "Use um nome de pasta simples, sem barras.")
            return
        target = parent / name
        if target.exists():
            QMessageBox.warning(self, "Pasta existente", f"A pasta '{name}' já existe.")
            return
        try:
            target.mkdir(parents=True)
        except OSError as exc:
            QMessageBox.critical(self, "Não foi possível criar a pasta", str(exc))
            return
        keys = self.tree.expanded_keys() + [relative_key(self.project, parent), relative_key(self.project, target)]
        self._expanded_override = keys
        self._populate_tree()
        self._persist_expanded()
        self._select_tree_path(target)
        self.status_bar.showMessage(f"Pasta criada: {target}", 5000)

    def _rename_path(self, path_str: str) -> None:
        path = Path(path_str)
        if is_base_folder(self.project, path) or is_protected_file(path):
            return
        name, ok = QInputDialog.getText(self, "Renomear", "Novo nome:", text=path.name)
        name = name.strip()
        if not ok or not name or name == path.name:
            return
        if "/" in name or "\\" in name or name in (".", ".."):
            QMessageBox.warning(self, "Nome inválido", "Use um nome simples, sem barras.")
            return
        target = path.parent / name
        if target.exists():
            QMessageBox.warning(self, "Já existe", f"'{name}' já existe nesta pasta.")
            return
        try:
            path.rename(target)
        except OSError as exc:
            QMessageBox.critical(self, "Não foi possível renomear", str(exc))
            return
        old_key, new_key = relative_key(self.project, path), relative_key(self.project, target)
        self._remap_keys(old_key, new_key)
        expanded = [new_key + key[len(old_key):] if key.startswith(old_key) else key for key in self.tree.expanded_keys()]
        self._expanded_override = expanded + [new_key]
        self._populate_tree()
        self._persist_expanded()
        self._select_tree_path(target)
        self._persist_tabs()
        self.status_bar.showMessage(f"Renomeado para '{name}'", 5000)

    def _remap_keys(self, old_key: str, new_key: str) -> None:
        for widget, key in list(self._tab_keys.items()):
            if key == old_key or key.startswith(old_key + "/"):
                self._tab_keys[widget] = new_key + key[len(old_key):]
                index = self.tabs.indexOf(widget)
                if index >= 0:
                    self.tabs.setTabText(index, self._tab_title(new_key, self._dirty.get(widget, False)))
                    self.tabs.setTabToolTip(index, str(resolve_key(self.project, self._tab_keys[widget])))
        self._persist_tabs()

    def _close_tabs_under(self, key: str) -> None:
        for widget, tab_key in list(self._tab_keys.items()):
            if tab_key == key or tab_key.startswith(key + "/"):
                index = self.tabs.indexOf(widget)
                self._tab_keys.pop(widget, None)
                self._dirty.pop(widget, None)
                if index >= 0:
                    self.tabs.removeTab(index)
                widget.deleteLater()
        self._persist_tabs()

    def _delete_path(self, path_str: str) -> None:
        path = Path(path_str)
        base = is_base_folder(self.project, path) or is_protected_file(path)
        if base:
            box = QMessageBox(self)
            box.setWindowTitle("Excluir pasta/base do addon")
            box.setIcon(QMessageBox.Icon.Warning)
            box.setText(f"ATENÇÃO: '{path.name}' faz parte da estrutura base do addon.")
            box.setInformativeText(
                "Esta pasta/arquivo é usado pelo Minecraft Bedrock e pelo Bedrock Studio. "
                "Excluí-lo pode quebrar o pacote. Deseja realmente excluí-lo?"
            )
            cancel = box.addButton("Cancelar", QMessageBox.ButtonRole.RejectRole)
            confirm = box.addButton("Excluir mesmo assim", QMessageBox.ButtonRole.DestructiveRole)
            box.setDefaultButton(cancel)
            box.exec()
            if box.clickedButton() != confirm:
                return
        else:
            answer = QMessageBox.question(
                self,
                "Excluir",
                f"Deseja excluir '{path.name}'?" + (" (e todo o seu conteúdo)" if path.is_dir() else ""),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if answer != QMessageBox.StandardButton.Yes:
                return
        try:
            if path.is_dir():
                shutil.rmtree(path)
            elif path.is_file():
                path.unlink()
        except OSError as exc:
            QMessageBox.critical(self, "Não foi possível excluir", str(exc))
            return
        self._close_tabs_under(relative_key(self.project, path))
        self._populate_tree()
        self._persist_expanded()
        self.status_bar.showMessage(f"'{path.name}' excluído", 5000)

    def _move_path(self, source_str: str, target_str: str) -> None:
        source, target = Path(source_str), Path(target_str)
        dest = target / source.name
        if dest.exists():
            QMessageBox.warning(self, "Já existe", f"'{source.name}' já existe na pasta de destino.")
            return
        try:
            shutil.move(str(source), str(dest))
        except OSError as exc:
            QMessageBox.critical(self, "Não foi possível mover", str(exc))
            return
        old_key, new_key = relative_key(self.project, source), relative_key(self.project, dest)
        self._remap_keys(old_key, new_key)
        expanded = [new_key + key[len(old_key):] if key.startswith(old_key) else key for key in self.tree.expanded_keys()]
        expanded.append(relative_key(self.project, target))
        self._expanded_override = expanded
        self._populate_tree()
        self._persist_expanded()
        self._select_tree_path(dest)
        self._persist_tabs()
        self.status_bar.showMessage(f"Movido para {target.name}", 5000)

    # ---------------- Fechamento ----------------

    def closeEvent(self, event) -> None:
        if self.has_unsaved_changes():
            box = QMessageBox(self)
            box.setWindowTitle("Alterações não salvas")
            box.setText(f"Salvar as alterações em '{self.project.name}' antes de sair?")
            save = box.addButton("Salvar", QMessageBox.ButtonRole.AcceptRole)
            discard = box.addButton("Descartar", QMessageBox.ButtonRole.DestructiveRole)
            cancel = box.addButton("Cancelar", QMessageBox.ButtonRole.RejectRole)
            box.setDefaultButton(save)
            box.exec()
            clicked = box.clickedButton()
            if clicked == cancel:
                event.ignore()
                return
            if clicked == save:
                for widget in list(self._dirty):
                    if self._dirty[widget]:
                        self.tabs.setCurrentWidget(widget)
                        if not self._save():
                            event.ignore()
                            return
        self._persist_expanded()
        self._persist_tabs()
        event.accept()


FILE_ICONS = {
    ".json": "{}",
    ".lang": "A",
    ".png": "▣",
    ".jpg": "▣",
    ".jpeg": "▣",
    ".bmp": "▣",
    ".webp": "▣",
}
