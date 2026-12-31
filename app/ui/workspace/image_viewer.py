"""Visualizador de imagens (.png, .jpg, ...) na aba do arquivo."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)


class ImageViewer(QWidget):
    def __init__(self, path: Path, parent=None):
        super().__init__(parent)
        self.path = path
        self.pixmap = QPixmap(str(path))
        self.fit_to_view = True
        self.zoom = 1.0
        self._build_ui()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        bar = QFrame()
        bar.setObjectName("Toolbar")
        bar_layout = QHBoxLayout(bar)
        bar_layout.setContentsMargins(12, 6, 12, 6)
        bar_layout.setSpacing(6)
        title = QLabel(self.path.name)
        title.setObjectName("CardTitle")
        bar_layout.addWidget(title)
        info = QLabel(
            f"{self.pixmap.width()} × {self.pixmap.height()}"
            if not self.pixmap.isNull()
            else "Imagem inválida"
        )
        info.setObjectName("CardMeta")
        bar_layout.addWidget(info)
        bar_layout.addStretch()

        fit = QPushButton("Ajustar")
        fit.setObjectName("cardAction")
        fit.clicked.connect(self._fit)
        actual = QPushButton("100%")
        actual.setObjectName("cardAction")
        actual.clicked.connect(self._actual_size)
        zoom_in = QPushButton("+")
        zoom_in.setObjectName("cardAction")
        zoom_in.clicked.connect(lambda: self._change_zoom(1.25))
        zoom_out = QPushButton("−")
        zoom_out.setObjectName("cardAction")
        zoom_out.clicked.connect(lambda: self._change_zoom(0.8))
        for button in (fit, actual, zoom_out, zoom_in):
            bar_layout.addWidget(button)
        root.addWidget(bar)

        self.scroll = QScrollArea()
        self.scroll.setObjectName("ProjectScroll")
        self.scroll.setWidgetResizable(True)
        self.scroll.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.scroll.setWidget(self.image_label)
        root.addWidget(self.scroll, 1)
        self._render()

    def _fit(self) -> None:
        self.fit_to_view = True
        self._render()

    def _actual_size(self) -> None:
        self.fit_to_view = False
        self.zoom = 1.0
        self._render()

    def _change_zoom(self, factor: float) -> None:
        self.fit_to_view = False
        self.zoom = max(0.1, min(8.0, self.zoom * factor))
        self._render()

    def _render(self) -> None:
        if self.pixmap.isNull():
            self.image_label.setText("Não foi possível carregar a imagem.")
            return
        if self.fit_to_view:
            size = self.scroll.viewport().size()
            scaled = self.pixmap.scaled(
                max(size.width() - 24, 1),
                max(size.height() - 24, 1),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        else:
            scaled = self.pixmap.scaled(
                max(int(self.pixmap.width() * self.zoom), 1),
                max(int(self.pixmap.height() * self.zoom), 1),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        self.image_label.setPixmap(scaled)
        self.image_label.resize(scaled.size())

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if self.fit_to_view:
            self._render()
