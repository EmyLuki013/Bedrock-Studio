"""Leitura e escrita do manifest.json de pacotes Bedrock.

Os geradores em api/addon_api continuam sendo usados apenas para gerar JSON;
o Bedrock Studio lê os arquivos da pasta do addon e exibe seus dados em blocos.
"""

from __future__ import annotations

import json
import re
import uuid
from dataclasses import dataclass, field
from pathlib import Path

MANIFEST_FILE = "manifest.json"
LANGS_FILE = "languages.json"
DEFAULT_LANGUAGE = "en_US"
PACK_TYPES = ("data", "resources", "script", "world_template")


def new_uuid() -> str:
    return str(uuid.uuid4())


def is_valid_uuid(value: str) -> bool:
    try:
        uuid.UUID(value)
        return True
    except (ValueError, AttributeError, TypeError):
        return False


def format_version(version: list[int] | tuple[int, ...] | str) -> str:
    if isinstance(version, str):
        return version.strip()
    return ".".join(str(int(part)) for part in version)


def parse_version(text: str, fallback: list[int] | None = None) -> list[int]:
    parts = [part.strip() for part in text.split(".")]
    if not 1 <= len(parts) <= 3 or not all(part.isdigit() for part in parts):
        return list(fallback or [1, 0, 0])
    version = [int(part) for part in parts]
    while len(version) < 3:
        version.append(0)
    return version


@dataclass
class ManifestModule:
    type: str = "data"
    uuid: str = field(default_factory=new_uuid)
    version: list[int] = field(default_factory=lambda: [1, 0, 0])
    description: str = ""
    language: str = ""
    entry: str = ""

    def to_dict(self) -> dict:
        data = {
            "type": self.type,
            "uuid": self.uuid,
            "version": list(self.version),
        }
        if self.description:
            data["description"] = self.description
        if self.type == "script":
            if self.language:
                data["language"] = self.language
            if self.entry:
                data["entry"] = self.entry
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "ManifestModule":
        return cls(
            type=str(data.get("type", "data")),
            uuid=str(data.get("uuid", new_uuid())),
            version=parse_version(format_version(data.get("version", [1, 0, 0]))),
            description=str(data.get("description", "")),
            language=str(data.get("language", "")),
            entry=str(data.get("entry", "")),
        )


@dataclass
class ManifestDependency:
    uuid: str = ""
    version: list[int] = field(default_factory=lambda: [1, 0, 0])
    module_name: str = ""

    @property
    def kind(self) -> str:
        return "module_name" if self.module_name and not self.uuid else "uuid"

    def to_dict(self) -> dict:
        if self.kind == "module_name":
            return {"module_name": self.module_name, "version": list(self.version)}
        return {"uuid": self.uuid, "version": list(self.version)}

    @classmethod
    def from_dict(cls, data: dict) -> "ManifestDependency":
        return cls(
            uuid=str(data.get("uuid", "")),
            version=parse_version(format_version(data.get("version", [1, 0, 0]))),
            module_name=str(data.get("module_name", "")),
        )


@dataclass
class Manifest:
    path: Path
    format_version: int = 2
    header_name: str = "pack.name"
    header_description: str = "pack.description"
    display_name: str = ""
    display_description: str = ""
    header_uuid: str = field(default_factory=new_uuid)
    version: list[int] = field(default_factory=lambda: [1, 0, 0])
    min_engine_version: list[int] = field(default_factory=lambda: [1, 20, 0])
    modules: list[ManifestModule] = field(default_factory=list)
    dependencies: list[ManifestDependency] = field(default_factory=list)
    authors: list[str] = field(default_factory=list)
    license: str = "MIT"
    generated_with: dict = field(default_factory=lambda: {"bedrock_api_tool": ["1.0.0"]})

    @property
    def pack_type(self) -> str:
        parts = self.path.parent.parts
        if len(parts) >= 2:
            group = parts[-2].upper()
            if group == "BP":
                return "data"
            if group == "RP":
                return "resources"
        return self.modules[0].type if self.modules else "data"

    @property
    def lang_file(self) -> Path:
        return self.path.parent / "texts" / f"{DEFAULT_LANGUAGE}.lang"

    @classmethod
    def default(
        cls,
        pack_path: Path,
        name: str,
        description: str = "",
        min_engine_version: list[int] | None = None,
    ) -> "Manifest":
        pack_type = "data" if pack_path.parent.name.upper() == "BP" else "resources"
        return cls(
            path=pack_path / MANIFEST_FILE,
            format_version=2,
            header_name="pack.name",
            header_description="pack.description",
            display_name=name,
            display_description=description,
            header_uuid=new_uuid(),
            version=[1, 0, 0],
            min_engine_version=list(min_engine_version or [1, 20, 0]),
            modules=[ManifestModule(type=pack_type, uuid=new_uuid(), version=[1, 0, 0])],
            dependencies=[],
            authors=[],
            license="MIT",
        )

    @classmethod
    def load(cls, manifest_path: Path, name: str = "") -> "Manifest":
        manifest_path = Path(manifest_path)
        if not manifest_path.is_file():
            return cls.default(manifest_path.parent, name or manifest_path.parent.name)

        try:
            data = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return cls.default(manifest_path.parent, name or manifest_path.parent.name)
        if not isinstance(data, dict):
            return cls.default(manifest_path.parent, name or manifest_path.parent.name)

        header = data.get("header") if isinstance(data.get("header"), dict) else {}
        metadata = data.get("metadata") if isinstance(data.get("metadata"), dict) else {}
        lang_values = read_lang_values(manifest_path.parent / "texts" / f"{DEFAULT_LANGUAGE}.lang")
        header_name = str(header.get("name", "pack.name"))
        header_description = str(header.get("description", "pack.description"))

        return cls(
            path=manifest_path,
            format_version=int(data.get("format_version", 2)),
            header_name=header_name,
            header_description=header_description,
            display_name=lang_values.get(header_name, header_name if header_name != "pack.name" else name),
            display_description=lang_values.get(header_description, "" if header_description == "pack.description" else header_description),
            header_uuid=str(header.get("uuid", new_uuid())),
            version=parse_version(format_version(header.get("version", [1, 0, 0]))),
            min_engine_version=parse_version(format_version(header.get("min_engine_version", [1, 20, 0]))),
            modules=[
                ManifestModule.from_dict(item)
                for item in data.get("modules", [])
                if isinstance(item, dict)
            ],
            dependencies=[
                ManifestDependency.from_dict(item)
                for item in data.get("dependencies", [])
                if isinstance(item, dict)
            ],
            authors=[str(author) for author in metadata.get("authors", [])],
            license=str(metadata.get("license", "MIT")),
            generated_with=metadata.get("generated_with", {"bedrock_api_tool": ["1.0.0"]})
            if isinstance(metadata.get("generated_with"), dict)
            else {},
        )

    def to_dict(self) -> dict:
        result = {"format_version": self.format_version}
        result["header"] = {
            "description": self.header_description,
            "name": self.header_name,
            "uuid": self.header_uuid,
            "version": list(self.version),
            "min_engine_version": list(self.min_engine_version),
        }
        result["modules"] = [module.to_dict() for module in self.modules]
        if self.dependencies:
            result["dependencies"] = [dep.to_dict() for dep in self.dependencies]
        result["metadata"] = {
            "authors": list(self.authors),
            "license": self.license,
            "generated_with": self.generated_with,
        }
        return result

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(self.to_dict(), indent=2, ensure_ascii=False)
        self.path.write_text(payload + "\n", encoding="utf-8")
        update_lang_values(
            self.lang_file,
            {
                self.header_name: self.display_name,
                self.header_description: self.display_description,
            },
        )
        languages_file = self.path.parent / "texts" / LANGS_FILE
        if not languages_file.exists():
            languages_file.parent.mkdir(parents=True, exist_ok=True)
            languages_file.write_text(json.dumps([DEFAULT_LANGUAGE], indent=2) + "\n", encoding="utf-8")


_LANG_LINE = re.compile(r"^([^=\s][^=]*?)=(.*)$")


def read_lang_values(lang_path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not lang_path.is_file():
        return values
    try:
        lines = lang_path.read_text(encoding="utf-8-sig").splitlines()
    except OSError:
        return values
    for line in lines:
        match = _LANG_LINE.match(line.strip())
        if match:
            values[match.group(1).strip()] = match.group(2)
    return values


def update_lang_values(lang_path: Path, updates: dict[str, str]) -> None:
    lang_path.parent.mkdir(parents=True, exist_ok=True)
    lines = lang_path.read_text(encoding="utf-8-sig").splitlines() if lang_path.is_file() else []
    found: set[str] = set()
    for index, line in enumerate(lines):
        match = _LANG_LINE.match(line.strip())
        if match and match.group(1).strip() in updates:
            key = match.group(1).strip()
            lines[index] = f"{key}={updates[key]}"
            found.add(key)
    for key, value in updates.items():
        if key not in found and value:
            lines.append(f"{key}={value}")
    lang_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
