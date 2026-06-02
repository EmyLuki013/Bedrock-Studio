import addon_api.addon_api as api
import presets.api_presets as preset

twisted = api.Addon("Twisted Dimensions", "../Twisted-Lands-Addon", "twisted")

BLOCKS_FOLDER = "assets/blocks"
ITEMS_FOLDER = "assets/items"
ARMORS_FOLDER = "assets/armors"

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

#tigers_eye_armor.createKit()

# ==== FEATURES ====
ore_feature = api.OreFeature("tigers_eye_ore", api.FormatVersion.v1_20_80)
ore_feature.add_replace_rule("twisted:tigers_eye_ore", "minecraft:stone")
ore_feature.add_replace_rule("twisted:tigers_eye_ore", "minecraft:deepslate")
twisted.registerFeature(ore_feature)

twisted.build()
