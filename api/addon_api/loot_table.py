from pathlib import Path
from enum import Enum
import json

class FunctionType(Enum):
    EnchantBookForTrading = "enchant_book_for_trading"
    EnchantRandomGear = "enchant_random_gear"
    EnchantRandomly = "enchant_randomly"
    EnchantWithLevels = "enchant_with_levels"
    ExplorationMap = "exploration_map"
    FillContainer = "fill_container"
    FurnaceSmelt = "furnace_smelt"
    LootingEnchant = "looting_enchant"
    RandomAuxVal = "random_aux_val"
    RandomBlockState = "random_block_state"
    RandomDye = "random_dye"
    SetActorId = "set_actor_id"
    SetBannerDetails = "set_banner_details"
    SetBookContents = "set_book_contents"
    SetCount = "set_count"
    SetDamage = "set_damage"
    SetData = "set_data"
    SetDataFromColorIndex = "set_data_from_color_index"
    SetLore = "set_lore"
    SetName = "set_name"
    SetOminousBottleAmplifier = "set_ominous_bottle_amplifier"
    SetPotion = "set_potion"
    SpecificEnchant = "specific_enchant"
    TraderMaterialType = "trader_material_type"

class ConditionType(Enum):
    DamagedByEntity = "damaged_by_entity"
    EntityProperties = "entity_properties"
    HasMarkVariant = "has_mark_variant"
    KilledByEntity = "killed_by_entity"
    KilledByPlayer = "killed_by_player"
    KilledByPlayerOrPets = "killed_by_player_or_pets"
    MatchTool = "match_tool"
    RandomChance = "random_chance"
    RandomChanceWithLooting = "random_chance_with_looting"
    RandomDifficultyChance = "random_difficulty_chance"
    RandomRegionalDifficultyChance = "random_regional_difficulty_chance"

class EntryType(Enum):
    Empty = "empty"
    Item = "item"
    LootTable = "loot_table"

class Condition:
    def __init__(self, type: ConditionType, data: dict):
        self.type = type
        self.data = data
    
    def get_obj(self):
        condition_obj = {
            "condition": self.type.value,
        }

        if len(self.data) >= 1:
            print("Compilando Condition Data...")
            for key, value in self.data.items():
                condition_obj[key] = value

        return condition_obj

class Function2:
    def __init__(self, type: FunctionType, data: dict):
        self.type = type
        self.data = data
    
    def get_obj(self):
        function_obj = {
            "function": self.type.value,
        }

        if len(self.data) >= 1:
            print("Compilando Function Data...")
            for key, value in self.data.items():
                function_obj[key] = value

        return function_obj

class Entry:
    def __init__(self, type: EntryType, name: str, weight=1):
        self.type = type
        self.name = name
        self.weight = weight
        self.functions = []
        self.conditions = []
    
    def add_function(self, function: Function2):
        self.functions.append(function.get_obj())
    
    def add_condition(self, condition: Condition):
        self.conditions.append(condition.get_obj())
    
    def get_obj(self):
        entry_obj = {
            "type": self.type.value,
            "name": self.name
        }

        if self.weight:
            entry_obj["weight"] = self.weight

        if len(self.functions) >= 1:
            print("Compilando Functions...")
            entry_obj["functions"] = self.functions
        
        if len(self.conditions) >= 1:
            print("Compilando Conditions...")
            entry_obj["conditions"] = self.conditions

        return entry_obj

class Pool:
    def __init__(self, rolls=1):
        self.rolls = rolls
        self.entries = []
        self.functions = []
        self.conditions = []
    
    def add_function(self, function: Function2):
        self.functions.append(function.get_obj())
    
    def add_condition(self, condition: Condition):
        self.conditions.append(condition.get_obj())

    def add_entry(self, entry: Entry):
        self.entries.append(entry)
    
    def get_obj(self):
        pool_obj = {
            "rolls": self.rolls,
            "entries": []
        }

        if len(self.entries) >= 1:
            print("Compilando Entries...")
            for entry in self.entries:
                pool_obj["entries"].append(entry.get_obj())
        
        if len(self.functions) >= 1:
            print("Compilando Functions...")
            pool_obj["functions"] = self.functions
        
        if len(self.conditions) >= 1:
            print("Compilando Conditions...")
            pool_obj["conditions"] = self.conditions

        return pool_obj

class LootTable:
    def __init__(self, name):
        self.path = "/loot_tables/"
        self.name = name
        self.pools = []
    
    def add_pool(self, pool: Pool):
        self.pools.append(pool)
    
    def set_subfolder(self, subfolder: str):
        self.path = f"/loot_tables/{subfolder}/"
    
    def build(self, addon):
        print(f"Compilando item: {self.name}...")

        loot_table_obj = {
            "pools": []
        }

        pools = []

        if len(self.pools) >= 1:
            print("Compilando Pools...")
            for pool in self.pools:
                pools.append(pool.get_obj())
        
        if len(pools) >= 1:
            loot_table_obj["pools"] = pools

        loot_table_path = Path(addon.bp_path + self.path)
        loot_table_path.mkdir(parents=True, exist_ok=True)
        with open(loot_table_path / f'{self.name}.json', 'w') as file:
            json.dump(loot_table_obj, file, indent=2)
            print(f"Loot Table salva em: {loot_table_path / f'{self.name}.json'}")