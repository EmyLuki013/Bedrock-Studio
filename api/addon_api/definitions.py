from enum import Enum

class ScriptLanguage(Enum):
    JavaScript = "javascript"
    TypeScript = "typescript"

class FormatVersion(Enum):
    v1_8_0 = "1.8.0"
    v1_9_0 = "1.9.0"
    v1_10_0 = "1.10.0"
    v1_11_0 = "1.11.0"
    v1_12_0 = "1.12.0"
    v1_14_0 = "1.14.0"
    v1_16_0 = "1.16.0"
    v1_16_100 = "1.16.100"
    v1_16_200 = "1.16.200"
    v1_17_0 = "1.17.0"

    v1_17_10 = "1.17.10"
    v1_17_20 = "1.17.20"
    v1_17_30 = "1.17.30"
    v1_17_40 = "1.27.40"
    v1_18_0 = "1.18.0"
    v1_18_10 = "1.18.10"
    v1_18_20 = "1.18.20"
    v1_18_30 = "1.18.30"
    v1_19_0 = "1.19.0"
    v1_19_10 = "1.19.10"
    v1_19_20 = "1.19.20"
    v1_19_30 = "1.19.30"

    v1_19_40 = "1.19.40"
    v1_19_50 = "1.19.50"
    v1_19_70 = "1.19.70"
    v1_19_80 = "1.19.80"
    v1_20_0 = "1.20.0"
    v1_20_10 = "1.20.10"
    v1_20_20 = "1.20.20"
    v1_20_30 = "1.20.30"
    v1_20_40 = "1.20.40"
    v1_20_50 = "1.20.50"

    v1_20_60 = "1.20.60"
    v1_20_70 = "1.20.70"
    v1_20_80 = "1.20.80"
    v1_21_0 = "1.21.0"
    v1_21_10 = "1.21.10"
    v1_21_20 = "1.21.20"
    v1_21_30 = "1.21.30"
    v1_21_40 = "1.21.40"
    v1_21_50 = "1.21.50"
    v1_21_60 = "1.21.60"
    v1_21_70 = "1.21.70"
    v1_21_80 = "1.21.80"
    v1_21_90 = "1.21.90"
    v1_21_100 = "1.21.100"
    v1_21_110 = "1.21.110"
    v1_21_120 = "1.21.120"
    v1_21_130 = "1.21.130"


    vBeta = "beta"

class MenuCategory(Enum):
    Construction = "construction"
    Equipment = "equipment"
    Items = "items"
    Nature = "nature"
    NONE = "none"

class GroupCategory(Enum):
    PressurePlate =             "itemGroup.name.pressurePlate"
    Products =                  "itemGroup.name.products"
    Rail =                      "itemGroup.name.rail"
    RawFood =                   "itemGroup.name.rawFood"
    Record =                    "itemGroup.name.record"
    Sandstone =                 "itemGroup.name.sandstone"
    Sapling =                   "itemGroup.name.sapling"
    Sculk =                     "itemGroup.name.sculk"
    Seed =                      "itemGroup.name.seed"
    Shelf =                     "itemGroup.name.shelf"
    Shovel =                    "itemGroup.name.shovel"
    ShulkerBox =                "itemGroup.name.shulkerBox"

    Anvil =                     "itemGroup.name.anvil"
    Arrow =                     "itemGroup.name.arrow"
    Axe =                       "itemGroup.name.axe"
    BannerPattern =             "itemGroup.name.banner_pattern"
    Bars =                      "itemGroup.name.bars"
    Bed=                        "itemGroup.name.bed"
    Boat =                      "itemGroup.name.boat"
    Boots =                     "itemGroup.name.boots"
    Bundles =                   "itemGroup.name.bundles"
    Buttons =                   "itemGroup.name.buttons"
    Candles =                   "itemGroup.name.candles"
    Chains =                    "itemGroup.name.chains"

    Grass =                     "itemGroup.name.grass"
    HangingSign =               "itemGroup.name.hanging_sign"
    Harnesses =                 "itemGroup.name.harnesses"
    Helmet =                    "itemGroup.name.helmet"
    Hoe =                       "itemGroup.name.hoe"
    HorseArmor =                "itemGroup.name.horseArmor"
    Lanterns =                  "itemGroup.name.lanterns"
    Leaves =                    "itemGroup.name.leaves"
    Leggings =                  "itemGroup.name.leggings"
    LightningRod =              "itemGroup.name.lightning_rod"
    LingeringPotion =           "itemGroup.name.lingeringPotion"
    Log =                       "itemGroup.name.Log"

    Sign =                      "itemGroup.name.sign"
    Skull =                     "itemGroup.name.skull"
    Slab =                      "itemGroup.name.slab"
    SmithingTemplates =         "itemGroup.name.smithing_templates"
    Spear =                     "itemGroup.name.spear"
    SplashPotion =              "itemGroup.name.splashPotion"
    StainedClay =               "itemGroup.name.stainedClay"
    Stairs =                    "itemGroup.name.stairs"
    Stone =                     "itemGroup.name.stone"
    StoneBrick =                "itemGroup.name.stoneBrick"
    Sword =                     "itemGroup.name.sword"
    Trapdoor =                  "itemGroup.name.trapdoor"

    CoralDecorations =          "itemGroup.name.coral_decorations"
    Crop =                      "itemGroup.name.crop"
    Door =                      "itemGroup.name.door"
    Dye =                       "itemGroup.name.dye"
    Element =                   "itemGroup.name.element"
    Fence =                     "itemGroup.name.fence"
    FenceGate =                 "itemGroup.name.fenceGate"
    Flower =                    "itemGroup.name.flower"
    Glass =                     "itemGroup.name.glass"
    GlassPane =                 "itemGroup.name.glassPane"
    GlazedTerracotta =          "itemGroup.name.glazedTerracotta"
    GoatHorn =                  "itemGroup.name.goatHorn"

    Minecart =                  "itemGroup.name.minecart"
    MiscFood =                  "itemGroup.name.miscFood"
    MobEgg =                    "itemGroup.name.mobEgg"
    MonsterStoneEgg =           "itemGroup.name.monsterStoneEgg"
    Mushroom =                  "itemGroup.name.mushroom"
    NautilusArmor =             "itemGroup.name.nautilus_armor"
    OminousBottle =             "itemGroup.name.ominiousBottle"
    Ore =                       "itemGroup.name.ore"
    Pickaxe =                   "itemGroup.name.pickaxe"
    Planks =                    "itemGroup.name.planks"
    Potion =                    "itemGroup.name.potion"
    PotterySherds =             "itemGroup.name.potterySherds"

    ChemistryTable =             "itemGroup.name.chemistrytable"
    Chest =                      "itemGroup.name.chest"
    ChestBoat =                  "itemGroup.name.chestboat"
    Chestplate =                 "itemGroup.name.chestplate"
    Compounds =                  "itemGroup.name.compounds"
    Concrete =                   "itemGroup.name.concrete"
    ConcretePowder =             "itemGroup.name.concretePowder"
    CookedFood =                 "itemGroup.name.cookedFood"
    Copper =                     "itemGroup.name.copper"
    CopperGolemStatue =          "itemGroup.name.copper_golem_statue"
    Coral =                      "itemGroup.name.coral"

    Walls =                      "itemGroup.name.walls"
    Wood =                       "itemGroup.name.wood"
    Wool =                       "itemGroup.name.wool"
    WoolCarpet =                 "itemGroup.name.woolCarpet"

class Description:
    def __init__(self, identifier: str):
        self._identifier = identifier
        self.category = None
        self.group = None
        self.is_hidden_in_commands = None
        self.is_experimental = None

    def add_menu_category(self, category: MenuCategory, group: GroupCategory=None, is_hidden_in_commands=None):
        self.category = category
        self.group = group
        self.is_hidden_in_commands = is_hidden_in_commands

    def get_obj(self):
        obj = {
            "identifier": self._identifier
        }

        if self.category or self.group or self.is_hidden_in_commands:
            obj["menu_category"] = {}
            if self.category:
                obj["menu_category"]["category"] = self.category.value
            if self.group:
                obj["menu_category"]["group"] = self.group.value
            if self.is_hidden_in_commands:
                obj["menu_category"]["is_hidden_in_commands"] = self.is_hidden_in_commands
        
        return obj

class Component:
    def __init__(self, identifier: str):
        self.identifier = identifier