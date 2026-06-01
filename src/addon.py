import addon_api.addon_api as api
import presets.api_presets as preset

twisted = api.Addon("Twisted Dimensions", "../Twisted-Lands-Addon", "twisted")

BLOCKS_FOLDER = "assets/blocks"

# BLOCKS

chocolate_block = preset.ConstructionBlockPreset(twisted, "Chocolate Bar Block", "chocolate_bar_block", BLOCKS_FOLDER, api.FormatVersion.v1_20_80)
chocolate_block.map_color = "#D2691E"
chocolate_block.explosion_resistance = 3
chocolate_block.mining_time = 2
chocolate_block.sound = "gravel"
chocolate_block.createPreset()

twisted.build()
