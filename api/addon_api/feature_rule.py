from pathlib import Path
import json
from enum import Enum

from .definitions import Description, FormatVersion
from .feature import Feature

class PlacementPass(Enum):
    AFTER_SKY_PASS = "after_sky_pass"
    AFTER_SURFACE_PASS = "after_surface_pass"
    AFTER_UNDERGROUND_PASS = "after_underground_pass"
    BEFORE_SKY_PASS = "before_sky_pass"
    BEFORE_SURFACE_PASS = "before_surface_pass"
    BEFORE_UNDERGROUND_PASS = "before_underground_pass"
    FINAL_PASS = "final_pass"
    FIRST_PASS = "first_pass"
    PREGENERATION_PASS = "pregeneration_pass"
    SKY_PASS = "sky_pass"
    SURFACE_PASS = "surface_pass"
    UNDERGROUND_PASS = "underground_pass"

class BiomeFilterType(Enum):
    ANY_OF = "any_of"
    ALL_OF = "all_of"
    NONE_OF = "none_of"

class DistributionType(Enum):
    FIXED_GRID = "fixed_grid"
    GAUSSIAN = "gaussian"
    INVERSE_GAUSSIAN = "inverse_gaussian"
    JITTERED_GRID = "jittered_grid"
    TRIANGLE = "triangle"
    UNIFORM = "uniform"

class FeatureRule:
    def __init__(self, identifier: str, featureToPlace: any, placementPass: PlacementPass, iterations: int, formatVersion: FormatVersion):
        self.identifier = identifier
        self.feature_to_place = featureToPlace
        self.placement_pass = placementPass
        self.iterations = iterations
        self.format_version = formatVersion
        self.description = Description(identifier)
        self.path = "/feature_rules/"
        self.biome_filters = []
        self.x = 0
        self.y = 0
        self.z = 0
    
    def set_subfolder(self, subfolder: str):
        self.path = f"/feature_rules/{subfolder}/"
    
    def add_biome_filter(self, filter_type: BiomeFilterType=BiomeFilterType.ANY_OF, biomes: list=["overworld", "overworld_generation"]):
        biome_filter = {
            filter_type.value: []
        }
        for biome in biomes:
            biome = {
                "test": "has_biome_tag",
                "operator": "==",
                "value": biome
            }
            biome_filter[filter_type.value].append(biome)
        self.biome_filters.append(biome_filter)

    def set_coordinates(self, x: int, y: int, z: int):
        self.x = x
        self.y = y
        self.z = z
    
    def set_x_distribution(self, distribution: DistributionType, extent: list=[0, 16]):
        self.x = {
            "distribution": distribution.value,
            "extent": extent
        }

    def set_y_distribution(self, distribution: DistributionType, extent: list=[0, 16]):
        self.y = {
            "distribution": distribution.value,
            "extent": extent
        }

    def set_z_distribution(self, distribution: DistributionType, extent: list=[0, 16]):
        self.z = {
            "distribution": distribution.value,
            "extent": extent
        }

    def build(self, addon):
        namespace = addon.namespace + ":" + self.identifier
        self.description._identifier = namespace

        print(f"Compilando feature rule: {namespace}")

        condtiionObj = {
            "placement_pass": self.placement_pass.value,
            "minecraft:biome_filter": self.biome_filters
        }

        distributionObj = {
            "iterations": self.iterations,
            "x": self.x,
            "y": self.y,
            "z": self.z
        }

        feature_rule = {
            "description": self.description.get_obj(),
            "conditions": condtiionObj,
            "distribution": distributionObj
        }

        if isinstance(self.feature_to_place, Feature):
            feature_rule["description"]["places_feature"] = addon.namespace + ":" + self.feature_to_place.identifier
        elif type(self.feature_to_place) == str:
            feature_rule["description"]["places_feature"] = self.feature_to_place

        feature_ruleObj = {
            "format_version": self.format_version.value,
            "minecraft:feature_rules": feature_rule
        }

        feature_rule_path = Path(addon.bp_path + self.path)
        feature_rule_path.mkdir(parents=True, exist_ok=True)
        with open(feature_rule_path / f'{self.identifier}.json', 'w') as file:
            json.dump(feature_ruleObj, file, indent=2)
            print(f"Feature rule salvo em: {feature_rule_path / f'{self.identifier}.json'}")