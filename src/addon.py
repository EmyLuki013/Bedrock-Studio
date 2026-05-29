import addon_api.addon_api as api
import presets.api_presets as preset

twisted = api.Addon("Twisted Dimensions", "../Twisted-Lands-Addon", "twisted")

ITEMS_FOLDER = "assets/items"

food = preset.FoodPreset(
    twisted,
    "My Food",
    "my_food",
    ITEMS_FOLDER,
    api.FormatVersion.v1_20_80,
    4,
    0.8
)

food.createPreset()

twisted.build()
