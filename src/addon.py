import addon_api.addon_api as api
import presets.api_presets as preset

twisted = api.Addon("Twisted Dimensions", "../Twisted-Lands-Addon", "twisted")

BLOCKS_FOLDER = "assets/blocks"
ITEMS_FOLDER = "assets/items"
ARMORS_FOLDER = "assets/armors"
ENTITY_FOLDER = "assets/entity"

crystal_furnace = preset.FurnacePreset(
    twisted,
    "Crystal Furnace",
    "crystal_furnace",
    BLOCKS_FOLDER,
    api.FormatVersion.v1_20_80
)
crystal_furnace.map_color = "#2D2B9B"
crystal_furnace.block.set_subfolder("crystal")
crystal_furnace.crafting_subfolder = "crystal_crafting_table"

crystal_furnace.createRecipe("twisted:kyanite")
crystal_furnace.createPreset()

twisted.build()
