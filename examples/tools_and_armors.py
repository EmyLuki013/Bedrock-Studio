import addon_api.addon_api as api
import presets.api_presets as preset

twisted = api.Addon("Twisted Dimensions", "../Twisted-Lands-Addon", "twisted")

ITEMS_FOLDER = "assets/items"
ARMORS_FOLDER = "assets/armors"

# ==== CRYSTAL WOOD
crystal_wood_tools = preset.ToolsKit(
    twisted,
    "Crystal Wood",
    "crystal_wood",
    "assets/items",
    api.FormatVersion.v1_20_80
)
crystal_wood_tools.add_custom_durability_component("twisted:durability")
crystal_wood_tools.set_durability(60)
crystal_wood_tools.set_destroy_speed(2)
crystal_wood_tools.set_damage_values(axe_damage=4, hoe_damage=3, pickaxe_damage=3, shovel_damage=2)
crystal_wood_tools.stickItem = "twisted:crystal_stick"
crystal_wood_tools.materialItem = "twisted:crystal_wood_planks"
crystal_wood_tools.craftingTags = ["crystal"]

crystal_wood_sword = preset.SwordPreset(
    twisted,
    "Crystal Wood",
    "crystal_wood",
    "assets/items",
    api.FormatVersion.v1_20_80,
    1.5,
    60,
    5
)
crystal_wood_sword.stickItem = "twisted:crystal_stick"
crystal_wood_sword.materialItem = "twisted:crystal_wood_planks"
crystal_wood_sword.craftingTags = ["crystal"]

# =====================================================================

# ==== KYANITE

kyanite_tools = preset.ToolsKit(
    twisted,
    "Kyanite",
    "kyanite",
    "assets/items",
    api.FormatVersion.v1_20_80
)
kyanite_tools.add_custom_durability_component("twisted:durability")
kyanite_tools.set_durability(132)
kyanite_tools.set_destroy_speed(4)
kyanite_tools.set_damage_values(axe_damage=5, hoe_damage=4, pickaxe_damage=4, shovel_damage=3)
kyanite_tools.stickItem = "twisted:crystal_stick"
kyanite_tools.craftingTags = ["crystal"]

kyanite_sword = preset.SwordPreset(
    twisted,
    "Kyanite",
    "kyanite",
    "assets/items",
    api.FormatVersion.v1_20_80,
    1.5,
    132,
    6
)
kyanite_sword.stickItem = "twisted:crystal_stick"
kyanite_sword.craftingTags = ["crystal"]

# ==========================================================================

# ==== PINK TOURMALINE

pink_full = preset.FullKit(
    twisted,
    "Pink Tourmaline",
    "pink_tourmaline",
    "assets/items",
    "assets/armors",
    api.FormatVersion.v1_20_80
)

pink_full.tools_kit.add_custom_durability_component("twisted:durability")
pink_full.tools_kit.set_durability(250)
pink_full.tools_kit.set_destroy_speed(6)
pink_full.tools_kit.set_damage_values(axe_damage=6, hoe_damage=5, pickaxe_damage=5, shovel_damage=4)
pink_full.tools_kit.stickItem = "twisted:crystal_stick"
pink_full.tools_kit.materialItem = "twisted:pink_tourmaline_ingot"
pink_full.tools_kit.craftingTags = ["crystal"]

pink_full.sword.stickItem = "twisted:crystal_stick"
pink_full.sword.materialItem = "twisted:pink_tourmaline_ingot"
pink_full.sword.craftingTags = ["crystal"]
pink_full.sword.damage = 7
pink_full.sword.durability = 250
pink_full.sword.destroySpeed = 1.5

pink_full.armor_kit.set_durability(250)
pink_full.armor_kit.set_protection(helmet_protection=2, chestplate_protection=6, leggings_protection=5, boots_protection=2)
pink_full.armor_kit.materialItem = "twisted:pink_tourmaline_ingot"
pink_full.armor_kit.craftingTags = ["crystal"]

# ==========================================================================

# ==== TIGER'S EYE

tigers_tools = preset.ToolsKit(
    twisted,
    "Tiger's Eye",
    "tigers_eye",
    "assets/items",
    api.FormatVersion.v1_20_80
)
tigers_tools.add_custom_durability_component("twisted:durability")
tigers_tools.set_durability(1562)
tigers_tools.set_destroy_speed(8)
tigers_tools.set_damage_values(axe_damage=7, hoe_damage=6, pickaxe_damage=6, shovel_damage=5)
tigers_tools.stickItem = "twisted:crystal_stick"
tigers_tools.materialItem = "twisted:tiger_eye_ingot"
tigers_tools.craftingTags = ["crystal"]

tigers_sword = preset.SwordPreset(
    twisted,
    "Tiger's Eye",
    "tigers_eye",
    "assets/items",
    api.FormatVersion.v1_20_80,
    1.5,
    1562,
    8
)
tigers_sword.stickItem = "twisted:crystal_stick"
tigers_sword.materialItem = "twisted:tiger_eye_ingot"
tigers_sword.craftingTags = ["crystal"]

tigers_eye_armor = preset.ArmorKit(
    twisted,
    "Tiger's Eye",
    "tigers_eye",
    ITEMS_FOLDER,
    ARMORS_FOLDER,
    api.FormatVersion.v1_20_80
)
tigers_eye_armor.set_durability(2032)
tigers_eye_armor.set_protection(helmet_protection=3, chestplate_protection=8, leggings_protection=6, boots_protection=3)
tigers_eye_armor.materialItem = "twisted:tiger_eye_ingot"
tigers_eye_armor.craftingTags = ["crystal"]

# ==========================================================================

# ==== JADE

jade_full = preset.FullKit(
    twisted,
    "Jade",
    "jade",
    "assets/items",
    "assets/armors",
    api.FormatVersion.v1_20_80
)

jade_full.tools_kit.add_custom_durability_component("twisted:durability")
jade_full.tools_kit.set_durability(2032)
jade_full.tools_kit.set_destroy_speed(9)
jade_full.tools_kit.set_damage_values(axe_damage=8, hoe_damage=7, pickaxe_damage=7, shovel_damage=6)
jade_full.tools_kit.stickItem = "twisted:crystal_stick"
jade_full.tools_kit.materialItem = "twisted:jade_ingot"
jade_full.tools_kit.craftingTags = ["crystal"]

jade_full.sword.stickItem = "twisted:crystal_stick"
jade_full.sword.materialItem = "twisted:jade_ingot"
jade_full.sword.craftingTags = ["crystal"]
jade_full.sword.damage = 9
jade_full.sword.durability = 2032
jade_full.sword.destroySpeed = 1.5

jade_full.armor_kit.set_durability(2032)
jade_full.armor_kit.set_protection(helmet_protection=3, chestplate_protection=8, leggings_protection=6, boots_protection=3)
jade_full.armor_kit.materialItem = "twisted:jade_ingot"
jade_full.armor_kit.craftingTags = ["crystal"]

# ==========================================================================

crystal_wood_sword.createRecipe()
crystal_wood_sword.createPreset()

crystal_wood_tools.createRecipes()
crystal_wood_tools.createKit()

kyanite_sword.createRecipe()
kyanite_sword.createPreset()

kyanite_tools.createRecipes()
kyanite_tools.createKit()

tigers_sword.createRecipe()
tigers_sword.createPreset()

tigers_tools.createRecipes()
tigers_tools.createKit()

tigers_eye_armor.createRecipes()
tigers_eye_armor.createKit()

pink_full.createFullKit(True)
jade_full.createFullKit(True)

twisted.build()
