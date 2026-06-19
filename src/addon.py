import addon_api.addon_api as api
import presets.api_presets as preset

twisted = api.Addon("Twisted Dimensions", "../Twisted-Lands-Addon", "twisted")

BLOCKS_FOLDER = "assets/blocks"
ITEMS_FOLDER = "assets/items"
ARMORS_FOLDER = "assets/armors"
ENTITY_FOLDER = "assets/entity"

ADDON_DESCRIPTION = ""
ADDON_NAME = "Twisted Lands"

my_bow = preset.BowPreset(
    twisted,
    "My Bow",
    "my_bow",
    ITEMS_FOLDER,
    api.FormatVersion.v1_20_80
)
my_bow.render_ctl_name = "ala"

my_bow.createAttachable()

twisted.build()
