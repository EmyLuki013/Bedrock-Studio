from pathlib import Path
import json

from .definitions import Description, FormatVersion

class Feature:
    def __init__(self, identifier: str, formatVersion: FormatVersion):
        self.identifier = identifier
        self.format_version = formatVersion
        self.description = Description(identifier)
        self.path = "/features/"
    
    def set_subfolder(self, subfolder: str):
        self.path = f"/features/{subfolder}/"

    def _pre_build(self, addon, feature_type: str):
        namespace = addon.namespace + ":" + self.identifier
        self.description._identifier = namespace

        print(f"Compilando feature: {namespace}")

        feature_header = {
            "format_version": self.format_version.value,
            feature_type: {
                "description": self.description.get_obj()
            }
        }

        return feature_header
    
    def _build(self, addon, feature_json):
        feature_path = Path(addon.bp_path + self.path + self.identifier + ".json")
        feature_path.parent.mkdir(parents=True, exist_ok=True)

        with open(feature_path, 'w') as f:
            json.dump(feature_json, f, indent=4)

class OreFeature(Feature):
    def __init__(self, identifier: str, formatVersion: FormatVersion, count: int = 8):
        super().__init__(identifier, formatVersion)
        self.count = count
        self.replace_rules = []

    def add_replace_rule(self, places_block: str, replace_block: str):
        replace_rule = {
            "places_block": places_block,
            "may_replace": [{"name": replace_block}]
        }
        self.replace_rules.append(replace_rule)

    def build(self, addon):
        feature_type = "minecraft:ore_feature"
        feature_json = self._pre_build(addon, feature_type)
        feature_json[feature_type]["count"] = self.count
        feature_json[feature_type]["replace_rules"] = self.replace_rules

        self._build(addon, feature_json)

        