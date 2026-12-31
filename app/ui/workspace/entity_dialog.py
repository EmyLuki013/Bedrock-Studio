"""Diálogo básico para criar uma entidade (BP, RP, textura e modelo opcionais)."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from core.api_catalog import FORMAT_VERSIONS
from core.entity_service import EntityData, find_entity_files, load_entity
from core.item_service import is_valid_identifier
from core.project import Project, slugify_namespace


class NewEntityDialog(QDialog):
    def __init__(self, project: Project, parent=None):
        super().__init__(parent)
        self.project = project
        self.texture_path: Path | None = None
        self.model_path: Path | None = None
        self._identifier_edited = False

        self.setWindowTitle("Nova Entidade")
        self.setMinimumWidth(540)
        self.resize(580, 420)
        self._build_ui()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 22, 24, 20)
        root.setSpacing(14)

        intro = QLabel(
            "Criação básica: gera BP e RP, e copia textura e modelo (se informados). "
            "Componentes de entidade ainda não estão registrados na API."
        )
        intro.setObjectName("PageSubtitle")
        intro.setWordWrap(True)
        root.addWidget(intro)

        form = QFormLayout()
        form.setSpacing(10)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)

        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Ex.: Lobo Mágico")
        self.name_edit.textChanged.connect(self._on_name_changed)
        form.addRow("Nome exibido:", self.name_edit)

        self.identifier_edit = QLineEdit()
        self.identifier_edit.setPlaceholderText("Ex.: wolf_magic")
        self.identifier_edit.textEdited.connect(lambda _: setattr(self, "_identifier_edited", True))
        form.addRow("Identificador:", self.identifier_edit)

        self.format_combo = QComboBox()
        self.format_combo.setEditable(True)
        self.format_combo.addItems(FORMAT_VERSIONS)
        if "1.20.80" in FORMAT_VERSIONS:
            self.format_combo.setCurrentText("1.20.80")
        self.format_combo.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        form.addRow("Versão do formato:", self.format_combo)

        self.icon_preview = QLabel("Sem textura")
        self.icon_preview.setObjectName("IconPreview")
        self.icon_preview.setFixedSize(48, 48)
        self.icon_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        tex_row = QHBoxLayout()
        tex_row.setSpacing(8)
        tex_row.addWidget(self.icon_preview)
        choose_tex = QPushButton("Escolher textura...")
        choose_tex.clicked.connect(self._choose_texture)
        clear_tex = QPushButton("Remover")
        clear_tex.setObjectName("cardAction")
        clear_tex.clicked.connect(self._clear_texture)
        tex_row.addWidget(choose_tex)
        tex_row.addWidget(clear_tex)
        tex_row.addStretch()
        form.addRow("Textura (.png):", tex_row)

        model_row = QHBoxLayout()
        model_row.setSpacing(8)
        self.model_label = QLabel("Nenhum modelo")
        self.model_label.setObjectName("Hint")
        choose_model = QPushButton("Escolher modelo (.geo.json)...")
        choose_model.clicked.connect(self._choose_model)
        clear_model = QPushButton("Remover")
        clear_model.setObjectName("cardAction")
        clear_model.clicked.connect(lambda: self._set_model(None))
        model_row.addWidget(self.model_label, 1)
        model_row.addWidget(choose_model)
        model_row.addWidget(clear_model)
        form.addRow("Modelo:", model_row)
        root.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Cancel | QDialogButtonBox.StandardButton.Save
        )
        accept = buttons.button(QDialogButtonBox.StandardButton.Save)
        accept.setText("Criar entidade")
        accept.setObjectName("primary")
        buttons.accepted.connect(self._accept)
        buttons.rejected.connect(self.reject)
        root.addWidget(buttons)

    def _on_name_changed(self, name: str) -> None:
        if not self._identifier_edited:
            self.identifier_edit.setText(slugify_namespace(name))

    def _choose_texture(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Selecionar textura", "", "Imagens (*.png *.jpg *.jpeg *.bmp);;Todos os arquivos (*)"
        )
        if not path:
            return
        pixmap = QPixmap(path)
        if pixmap.isNull():
            QMessageBox.warning(self, "Imagem inválida", "Não foi possível ler a imagem selecionada.")
            return
        self.texture_path = Path(path).resolve()
        scaled = pixmap.scaled(44, 44, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        self.icon_preview.setPixmap(scaled)

    def _clear_texture(self) -> None:
        self.texture_path = None
        self.icon_preview.clear()
        self.icon_preview.setText("Sem textura")

    def _choose_model(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Selecionar modelo", "", "Modelos (*.json *.geo.json);;Todos os arquivos (*)"
        )
        if not path:
            return
        try:
            import json
            json.loads(Path(path).read_text(encoding="utf-8-sig"))
        except (OSError, json.JSONDecodeError):
            QMessageBox.warning(self, "Modelo inválido", "O arquivo selecionado não é um JSON válido.")
            return
        self._set_model(Path(path).resolve())

    def _set_model(self, path: Path | None) -> None:
        self.model_path = path
        self.model_label.setText(path.name if path else "Nenhum modelo")

    def _accept(self) -> None:
        display_name = self.name_edit.text().strip()
        local_id = self.identifier_edit.text().strip()
        if not display_name:
            QMessageBox.warning(self, "Campo obrigatório", "Informe o nome exibido da entidade.")
            return
        if not is_valid_identifier(local_id):
            QMessageBox.warning(
                self,
                "Identificador inválido",
                "Use apenas letras minúsculas, números e underscore, iniciando com letra.",
            )
            return
        full_id = f"{self.project.namespace}:{local_id}"
        existing = {
            loaded.identifier
            for path in find_entity_files(self.project)
            if (loaded := load_entity(path, self.project)) is not None
        }
        if full_id in existing:
            QMessageBox.warning(self, "Já existe", f"A entidade '{full_id}' já existe neste projeto.")
            return

        self.result_entity = EntityData(
            identifier=full_id,
            display_name=display_name,
            format_version=self.format_combo.currentText(),
            texture_path=self.texture_path,
            model_path=self.model_path,
        )
        self.accept()
