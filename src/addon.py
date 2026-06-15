import addon_api.addon_api as api
import presets.api_presets as preset

twisted = api.Addon("Twisted Dimensions", "../Twisted-Lands-Addon", "twisted")

BLOCKS_FOLDER = "assets/blocks"
ITEMS_FOLDER = "assets/items"
ARMORS_FOLDER = "assets/armors"
ENTITY_FOLDER = "assets/entity"

chocolate_ore = preset.OrePreset(
    twisted,
    "Chocolate Ore",
    "chocolate_ore",
    BLOCKS_FOLDER,
    api.FormatVersion.v1_20_80
)
material = "twisted:chocolate"
chocolate_ore.createLootTable(material)
chocolate_ore.createRecipe(material)
chocolate_ore.createPreset()

twisted.build()
