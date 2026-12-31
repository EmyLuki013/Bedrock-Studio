from pathlib import Path
from enum import Enum
import json

from .definitions import Description, FormatVersion

class RecipeTag(Enum):
    BlastFurnace = "blast_furnace"
    BrewingStand = "brewing_stand"
    Campfire = "campfire"
    CartographyTable = "cartography_table"
    CraftingTable = "crafting_table"
    Furnace = "furnace"
    MaterialReducer = "material_reducer"
    RunicTable = "runic_table"
    Smoker = "smoker"
    SoulCampfire = "soul_campfire"
    Stonecutter = "stonecutter"

class Recipe:
    def __init__(self, identifier: str, formatVersion: FormatVersion):
        self.identifier = identifier
        self.format_version = formatVersion
        self.description = Description(identifier)
        self.path = "/recipes/"
        self.tags = []

    def set_subfolder(self, subfolder: str):
        self.path = f"/recipes/{subfolder}/"
    
    def add_tag(self, tag: any):
        #FOR DEFAULT VANILLA TAG
        if type(tag) == RecipeTag:
            self.tags.append(tag.value)
        #FOR CUSTOM TAG
        elif type(tag) == str:
            self.tags.append(tag)

class RecipeFurnace(Recipe):
    def __init__(self, identifier: str, formatVersion: FormatVersion, input: str, output: str):
        super().__init__(identifier, formatVersion)
        self.path = "/recipes/furnace/"
        self.input = input
        self.output = output
    
    def build(self, addon):
        namespace = addon.namespace + ":" + self.identifier
        self.description._identifier = namespace

        print(f"Compilando receita: {namespace}")

        recipeFurnace = {
            "description": self.description.get_obj(),
            "tags": self.tags,
            "input": self.input,
            "output": self.output
        }

        recipeObj = {
            "format_version": self.format_version.value,
            "minecraft:recipe_furnace": recipeFurnace
        }
        
        recipe_path = Path(addon.bp_path + self.path)
        recipe_path.mkdir(parents=True, exist_ok=True)
        with open(recipe_path / f'{self.identifier}.json', 'w') as file:
            json.dump(recipeObj, file, indent=2)
            print(f"Receita salva em: {recipe_path / f'{self.identifier}.json'}")

class RecipeBrewing(Recipe):
    def __init__(self, identifier: str, formatVersion: FormatVersion, input: str, output: str, reagent: str):
        super().__init__(identifier, formatVersion)
        self.path = "/recipes/brewing/"
        self.input = input
        self.output = output
        self.reagent = reagent
    
    def build(self, addon):
        namespace = addon.namespace + ":" + self.identifier
        self.description._identifier = namespace

        print(f"Compilando receita: {namespace}")

        recipeBrewing = {
            "description": self.description.get_obj(),
            "tags": self.tags,
            "input": self.input,
            "output": self.output,
            "reagent": self.reagent
        }

        recipeObj = {
            "format_version": self.format_version.value,
            "minecraft:recipe_brewing_mix": recipeBrewing
        }
        
        recipe_path = Path(addon.bp_path + self.path)
        recipe_path.mkdir(parents=True, exist_ok=True)
        with open(recipe_path / f'{self.identifier}.json', 'w') as file:
            json.dump(recipeObj, file, indent=2)
            print(f"Receita salva em: {recipe_path / f'{self.identifier}.json'}")

class CraftingRecipe(Recipe):
    def __init__(self, identifier: str, formatVersion: FormatVersion):
        super().__init__(identifier, formatVersion)
        self.path = "/recipes/"
        self.ingredients = []
        self.results = []
        self.unlocks = []
    
    def add_ingredient(self, item: str, count: int = 1, data: int = 0, tag: str = None):
        ingredient = {"item": item}
        if count > 1:
            ingredient["count"] = count
        if data > 0:
            ingredient["data"] = data
        if tag:
            ingredient["tag"] = tag
        self.ingredients.append(ingredient)
    
    def add_result(self, item: str, count: int = 1, data: int = 0):
        result = {"item": item}
        if count > 1:
            result["count"] = count
        if data > 0:
            result["data"] = data
        self.results.append(result)

    def add_unlock(self, item: str, data: int = 0, tag: str = None):
        unlock = {"item": item}
        if data > 0:
            unlock["data"] = data
        if tag:
            unlock["tag"] = tag
        self.unlocks.append(unlock)

    def _get_recipe_obj(self, addon, recipe_type: str):
        namespace = addon.namespace + ":" + self.identifier
        self.description._identifier = namespace

        print(f"Compilando receita: {namespace}")

        recipe = {
            "description": self.description.get_obj(),
            "tags": self.tags
        }

        recipeObj = {
            "format_version": self.format_version.value,
            f"minecraft:{recipe_type}": recipe
        }

        if len(self.ingredients) >= 1:
            recipe["ingredients"] = self.ingredients
        if len(self.results) >= 1:
            recipe["result"] = self.results
        if len(self.unlocks) >= 1:
            recipe["unlock"] = self.unlocks
        
        return recipeObj

class RecipeShapeless(CraftingRecipe):
    def __init__(self, identifier: str, formatVersion: FormatVersion):
        super().__init__(identifier, formatVersion)
    
    def build(self, addon):
        obj = self._get_recipe_obj(addon, "recipe_shapeless")

        recipe_path = Path(addon.bp_path + self.path)
        recipe_path.mkdir(parents=True, exist_ok=True)
        with open(recipe_path / f'{self.identifier}.json', 'w') as file:
            json.dump(obj, file, indent=2)
            print(f"Receita salva em: {recipe_path / f'{self.identifier}.json'}")

class RecipeShaped(CraftingRecipe):
    def __init__(self, identifier: str, formatVersion: FormatVersion):
        super().__init__(identifier, formatVersion)
        self.pattern = []
        self.keys = {}
    
    def add_key(self, symbol: str, item: str, data: int = 0, tag: str = None):
        key = {"item": item}
        if data > 0:
            key["data"] = data
        if tag:
            key["tag"] = tag

        self.keys[symbol] = key

    def set_pattern(self, pattern: list):
        self.pattern = pattern
    
    def build(self, addon):
        obj = self._get_recipe_obj(addon, "recipe_shaped")

        if len(self.pattern) >= 1:
            obj["minecraft:recipe_shaped"]["pattern"] = self.pattern
        if len(self.keys) >= 1:
            obj["minecraft:recipe_shaped"]["key"] = self.keys

        recipe_path = Path(addon.bp_path + self.path)
        recipe_path.mkdir(parents=True, exist_ok=True)
        with open(recipe_path / f'{self.identifier}.json', 'w') as file:
            json.dump(obj, file, indent=2)
            print(f"Receita salva em: {recipe_path / f'{self.identifier}.json'}")
