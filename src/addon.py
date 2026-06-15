import addon_api.addon_api as api
import presets.api_presets as preset

twisted = api.Addon("Twisted Dimensions", "../Twisted-Lands-Addon", "twisted")

BLOCKS_FOLDER = "assets/blocks"
ITEMS_FOLDER = "assets/items"
ARMORS_FOLDER = "assets/armors"
ENTITY_FOLDER = "assets/entity"

dead_rainbow_ant = api.Item(
    identifier="dead_rainbow_ant",
    display_name="Dead Rainbow Ant",
    formatVersion=api.FormatVersion.v1_20_80
)

texture = api.ItemTexture(f"{twisted.namespace}:dead_rainbow_ant")
texture.add_texture_with_dest(f"{ITEMS_FOLDER}/dead_rainbow_ant.png", "textures/items/")
dead_rainbow_ant.add_texture(texture)

twisted.registerItem(dead_rainbow_ant)

twisted.build()
