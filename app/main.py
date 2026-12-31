"""Ponto de entrada do Bedrock Studio."""

from __future__ import annotations

import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = APP_DIR.parent
for path in (str(APP_DIR), str(PROJECT_ROOT)):
    if path not in sys.path:
        sys.path.insert(0, path)

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from core.project_manager import ProjectManager
from ui.projects_window import BedrockStudioWindow
from ui.styles import load_stylesheet


def main() -> None:
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    app = QApplication(sys.argv)
    app.setApplicationName("Bedrock Studio")
    app.setOrganizationName("BedrockAPI")
    app.setApplicationDisplayName("Bedrock Studio")
    app.setStyleSheet(load_stylesheet())

    manager = ProjectManager()
    window = BedrockStudioWindow(manager)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
