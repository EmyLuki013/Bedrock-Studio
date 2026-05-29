from pathlib import Path
from enum import Enum
import json
import uuid

from .lang import Lang, Language, TranslationType

class ManifestType(Enum):
    Data = "data"
    Resources = "resources"
    WorldTemplate = "world_template"
    Script = "script"

class ScriptLanguage(Enum):
    JavaScript = "javascript"
    TypeScript = "typescript"

class ScriptVersion(Enum):
    Beta = "beta"
    v0_1_0 = "0.1.0"
    v1_19_0 = "1.19.0"
    v2_7_10 = "2.7.0"
    v2_8_0Beta = "2.8.0-beta"
    v3_0_0Alpha = "3.0.0-alpha"

class Manifest:
    def __init__(self, name: str, description: str, type: ManifestType):
        self.name = name
        self.description = description
        self.format_version = 2
        self.type = type
        self.version = [1, 0, 0]
        self.min_engine_version = [1, 20, 0]
        self.modules = []
        self.dependencies = []
        self.authors = []
        self.license = "MIT"
        self.header_uuid = uuid.uuid4()
        self.module_uuid = uuid.uuid4()

        #TRANSLATION
        self.name_lang = Lang(Language.en_US, name, TranslationType.Custom)
        self.name_lang.custom_translation_key = "pack.name"

        self.desc_lang = Lang(Language.en_US, description, TranslationType.Custom)
        self.desc_lang.custom_translation_key = "pack.description"

    def add_author(self, author: str):
        self.authors.append(author)

    def add_module(self, type: ManifestType):
        module = {
            "description": self.description,
            "type": type.value,
            "uuid": uuid.uuid4(),
            "version": self.version
        }
        self.modules.append(module)

    def add_dependency(self, manifest: any):
        dependeny = {
            "uuid": manifest.header_uuid,
            "version": manifest.version
        }
        self.dependencies.append(dependeny)

    def add_script_module_and_dependency(self, version: ScriptVersion, lanaguage=ScriptLanguage.JavaScript, entryFile="scripts/main.js"):
        #MODULE
        script_module = {
            "type": ManifestType.Script.value,
            "language": lanaguage.value,
            "uuid": uuid.uuid4(),
            "entry": entryFile,
            "version": self.version
        }
        self.modules.append(script_module)

        #DEPENDENCY
        script_dependency = {
            "module_name": "@minecraft/server",
            "version": version.value
        }
        self.dependencies.append(script_dependency)

    def build(self, addon):
        manifest_obj = {
            "format_version": self.format_version
        }

        # ==== HEADER ==== #
        manifest_obj["header"] = {
            "description": "pack.description",
            "name": "pack.name",
            "uuid": str(self.header_uuid),
            "version": self.version,
            "min_engine_version": self.min_engine_version
        }

        # ==== MODULES ==== #
        self.add_module(self.type)
        
        for module in self.modules:
            if "uuid" in module:
                module["uuid"] = str(module["uuid"])
        
        manifest_obj["modules"] = self.modules

        # ==== DEPENDENCIES ==== #
        if self.dependencies:
            for dep in self.dependencies:
                if "uuid" in dep:
                    dep["uuid"] = str(dep["uuid"])
            manifest_obj["dependencies"] = self.dependencies

        # ==== METADATA ==== #
        manifest_obj["metadata"] = {
            "authors": self.authors,
            "license": self.license,
            "generated_with": {
                "bedrock_api_tool": ["1.0.0"]
            }
        }

        #Cria arquivo json
        if self.type == ManifestType.Data:
            manifest_path = Path(addon.bp_path)
        elif self.type == ManifestType.Resources:
            manifest_path = Path(addon.rp_path)

        manifest_path.mkdir(parents=True, exist_ok=True)
        with open(manifest_path / "manifest.json", 'w') as file:
            json.dump(manifest_obj, file, indent=2)
            print(f"Manifest salvo em: {manifest_path / 'manifest.json'}")
        
        #Traduções
        if self.type == ManifestType.Data:
            self.name_lang.build_to_rp = False
            self.name_lang.build_to_bp = True

            self.desc_lang.build_to_rp = False
            self.desc_lang.build_to_bp = True

        self.name_lang.build(addon, None)
        self.desc_lang.build(addon, None)