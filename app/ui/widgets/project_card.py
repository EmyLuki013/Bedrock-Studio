"""Card de projeto exibido na tela inicial do Bedrock Studio."""

from __future__ import annotations

from PySide6.QtCore import QPoint, Qt, Signal
from PySide6.QtGui import QFontMetrics
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QMenu, QPushButton, QVBoxLayout

from core.icons import icon_for_project
from core.project import Project


class ProjectCard(QFrame):
    selected = Signal(object)
    open_requested = Signal(object)
    edit_requested = Signal(object)
    delete_requested = Signal(object)
    folder_requested = Signal(object)

    CARD_WIDTH = 276
    CARD_HEIGHT = 168

    def __init__(self, project: Project, parent=None):
        super().__init__(parent)
        self.project = project
        self.setObjectName("ProjectCard")
        self.setFixedSize(self.CARD_WIDTH, self.CARD_HEIGHT)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._show_context_menu)
        self._build_ui()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 12)
        root.setSpacing(9)

        top = QHBoxLayout()
        top.setSpacing(11)

        icon = QLabel()
        icon.setObjectName("CardIcon")
        icon.setFixedSize(38, 38)
        icon.setPixmap(icon_for_project(self.project, 38))
        icon.setToolTip(self.project.icon or "pack_icon.png")
        top.addWidget(icon)

        titles = QVBoxLayout()
        titles.setSpacing(3)
        title = QLabel(self.project.name or "Sem nome")
        title.setObjectName("CardTitle")
        self._title_label = title
        titles.addWidget(title)

        chip = QLabel(self.project.namespace or "sem namespace")
        chip.setObjectName("CardChip")
        self._chip_label = chip
        titles.addWidget(chip, alignment=Qt.AlignmentFlag.AlignLeft)
        top.addLayout(titles, 1)
        root.addLayout(top)

        self._description_label = QLabel(self.project.description or "Sem descrição")
        self._description_label.setObjectName("CardDescription")
        root.addWidget(self._description_label)

        root.addStretch()

        meta = QHBoxLayout()
        meta.setSpacing(8)
        self._path_label = QLabel(self.project.path)
        self._path_label.setObjectName("CardMeta")
        self._date_label = QLabel(self.project.display_updated)
        self._date_label.setObjectName("CardMeta")
        self._date_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        meta.addWidget(self._path_label, 1)
        meta.addWidget(self._date_label)
        root.addLayout(meta)

        actions = QHBoxLayout()
        actions.setSpacing(6)
        self._buttons = [
            self._action_button("Abrir", "cardAction", self._on_open),
            self._action_button("Editar", "cardAction", self._on_edit),
            self._action_button("Excluir", "cardActionDanger", self._on_delete),
        ]
        for button in self._buttons:
            actions.addWidget(button)
        root.addLayout(actions)

    def _action_button(self, text: str, object_name: str, callback) -> QPushButton:
        button = QPushButton(text)
        button.setObjectName(object_name)
        button.setCursor(Qt.CursorShape.ArrowCursor)
        button.clicked.connect(callback)
        return button

    def _elide(self, label: QLabel, text: str, max_width: int | None = None) -> None:
        width = max_width or label.width()
        metrics = QFontMetrics(label.font())
        label.setText(metrics.elidedText(text, Qt.TextElideMode.ElideRight, max(width, 1)))
        label.setToolTip(text)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._elide(self._title_label, self.project.name or "Sem nome")
        self._elide(self._description_label, self.project.description or "Sem descrição")
        self._elide(self._path_label, self.project.path)

    def set_selected(self, active: bool) -> None:
        self.setProperty("selected", "true" if active else "false")
        self.style().unpolish(self)
        self.style().polish(self)
        self.update()

    def _on_open(self) -> None:
        self.open_requested.emit(self.project)

    def _on_edit(self) -> None:
        self.edit_requested.emit(self.project)

    def _on_delete(self) -> None:
        self.delete_requested.emit(self.project)

    def _on_open_folder(self) -> None:
        self.folder_requested.emit(self.project)

    def _show_context_menu(self, position: QPoint) -> None:
        menu = QMenu(self)
        menu.addAction("Abrir projeto", self._on_open)
        menu.addAction("Abrir pasta no explorador", self._on_open_folder)
        menu.addSeparator()
        menu.addAction("Editar projeto", self._on_edit)
        menu.addAction("Excluir projeto", self._on_delete)
        menu.exec(self.mapToGlobal(position))

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.selected.emit(self.project)
        event.accept()

    def mouseDoubleClickEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.selected.emit(self.project)
            self.open_requested.emit(self.project)
        event.accept()
