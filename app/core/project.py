from __future__ import annotations

import json
import re
import unicodedata
import uuid
from dataclasses import asdict, dataclass, field, fields
from datetime import datetime, timezone
from pathlib import Path

METADATA_FILE = ".bedrockstudio.json"
NAMESPACE_RE = re.compile(r"^[a-z][a-z0-9_]*$")
DEFAULT_FORMAT_VERSION = "1.20.80"


def slugify_namespace(name: str) -> str:
    """Converte um nome legível em um namespace válido para addons Bedrock."""
    text = unicodedata.normalize("NFKD", name.strip().lower())
    text = "".join(char for char in text if not unicodedata.combining(char))
    text = re.sub(r"[^a-z0-9]+", "_", text).strip("_")
    if text and text[0].isdigit():
        text = f"p_{text}"
    return text


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@dataclass
class Project:
    id: str = field(default_factory=lambda: uuid.uuid4().hex)
    name: str = ""
    namespace: str = ""
    description: str = ""
    path: str = ""
    format_version: str = DEFAULT_FORMAT_VERSION
    icon: str = ""
    created_at: str = field(default_factory=_now)
    updated_at: str = field(default_factory=_now)

    @property
    def folder(self) -> Path:
        return Path(self.path)

    @property
    def exists(self) -> bool:
        return bool(self.path) and self.folder.is_dir()

    @property
    def display_updated(self) -> str:
        try:
            dt = datetime.fromisoformat(self.updated_at)
            return dt.astimezone().strftime("%d/%m/%Y %H:%M")
        except ValueError:
            return self.updated_at

    @staticmethod
    def is_valid_namespace(value: str) -> bool:
        return bool(NAMESPACE_RE.match(value))

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Project":
        known = {item.name for item in fields(cls)}
        return cls(**{key: value for key, value in data.items() if key in known})

    def write_metadata(self) -> None:
        """Salva os metadados do projeto dentro da pasta do addon."""
        if not self.exists:
            return
        content = json.dumps(self.to_dict(), indent=2, ensure_ascii=False)
        (self.folder / METADATA_FILE).write_text(content, encoding="utf-8")

    @classmethod
    def read_metadata(cls, folder: Path) -> "Project | None":
        """Lê os metadados de uma pasta de projeto, se existirem."""
        metadata = folder / METADATA_FILE
        if not metadata.is_file():
            return None
        try:
            data = json.loads(metadata.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None
        if not isinstance(data, dict):
            return None
        project = cls.from_dict(data)
        project.path = str(folder.resolve())
        return project
