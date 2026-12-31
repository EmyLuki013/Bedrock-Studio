"""Geração e carregamento de ícones de projeto (pack_icon.png)."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap, QPolygonF

from .project import Project

PACK_ICON_NAME = "pack_icon.png"
ICON_SIZE = 128


def default_icon_pixmap(size: int = ICON_SIZE) -> QPixmap:
    """Gera um pack_icon padrão em forma de bloco isométrico do Bedrock."""
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)

    background = QLinearGradient(0, 0, size, size)
    background.setColorAt(0.0, QColor("#172433"))
    background.setColorAt(1.0, QColor("#1d3c3b"))
    painter.setPen(QPen(QColor("#335564"), max(1, size / 64)))
    painter.setBrush(background)
    painter.drawRoundedRect(
        QRectF(1, 1, size - 2, size - 2),
        size * 0.17,
        size * 0.17,
    )

    scale = size / ICON_SIZE
    def point(x: float, y: float):
        return QPointF(x * scale, y * scale)

    top = QPolygonF([point(64, 22), point(98, 40), point(64, 58), point(30, 40)])
    left = QPolygonF([point(30, 40), point(64, 58), point(64, 92), point(30, 74)])
    right = QPolygonF([point(64, 58), point(98, 40), point(98, 74), point(64, 92)])

    painter.setPen(QPen(QColor("#0d2425"), max(1, size / 64)))
    painter.setBrush(QColor("#68f0b0"))
    painter.drawPolygon(top)
    painter.setBrush(QColor("#35b88a"))
    painter.drawPolygon(left)
    painter.setBrush(QColor("#1f8066"))
    painter.drawPolygon(right)

    painter.end()
    return pixmap


def rounded_pixmap(pixmap: QPixmap, radius: int = 8) -> QPixmap:
    """Aplica cantos arredondados com máscara alfa."""
    if pixmap.isNull():
        return pixmap
    result = QPixmap(pixmap.size())
    result.fill(Qt.GlobalColor.transparent)
    painter = QPainter(result)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    path = QPainterPath()
    path.addRoundedRect(QRectF(result.rect()), radius, radius)
    painter.setClipPath(path)
    painter.drawPixmap(0, 0, pixmap)
    painter.end()
    return result


def save_default_icon(folder: Path) -> Path:
    target = folder / PACK_ICON_NAME
    folder.mkdir(parents=True, exist_ok=True)
    if not default_icon_pixmap().save(str(target), "PNG"):
        raise OSError(f"Não foi possível salvar o ícone padrão em {target}")
    return target


def save_icon_from_source(source: Path | str, folder: Path) -> Path:
    """Converte a imagem escolhida para PNG 128x128 e salva como pack_icon.png."""
    pixmap = QPixmap(str(source))
    if pixmap.isNull():
        raise ValueError("Não foi possível ler a imagem selecionada.")

    canvas = QPixmap(ICON_SIZE, ICON_SIZE)
    canvas.fill(Qt.GlobalColor.transparent)
    scaled = pixmap.scaled(
        ICON_SIZE,
        ICON_SIZE,
        Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.SmoothTransformation,
    )
    painter = QPainter(canvas)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    painter.drawPixmap((ICON_SIZE - scaled.width()) // 2, (ICON_SIZE - scaled.height()) // 2, scaled)
    painter.end()

    target = folder / PACK_ICON_NAME
    folder.mkdir(parents=True, exist_ok=True)
    if not canvas.save(str(target), "PNG"):
        raise OSError(f"Não foi possível salvar o ícone em {target}")
    return target


def project_icon_path(project: Project) -> Path | None:
    """Retorna o caminho do ícone do projeto, se for válido e existir."""
    relative = Path(project.icon or PACK_ICON_NAME)
    if relative.is_absolute() or ".." in relative.parts:
        return None
    candidate = project.folder / relative
    return candidate if candidate.is_file() else None


def icon_for_project(project: Project, size: int = 38) -> QPixmap:
    """Carrega o ícone do projeto ou retorna o pack_icon padrão."""
    path = project_icon_path(project)
    pixmap = QPixmap()
    if path is not None:
        pixmap.load(str(path))
    if pixmap.isNull():
        pixmap = default_icon_pixmap()
    scaled = pixmap.scaled(
        size,
        size,
        Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.SmoothTransformation,
    )
    return rounded_pixmap(scaled, max(4, size // 6))
