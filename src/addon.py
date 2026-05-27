import addon_api.addon_api as api
import presets.api_presets as preset

twisted = api.Addon("Twisted Dimensions", "..", "twisted")

ultimate_kit = preset.FullKit(
    twisted,
    "Ultimate",
    "ultimate",
    "assets/items",
    "assets/armors",
    api.FormatVersion.v1_20_80
)

ultimate_kit.createFullKit(True)

twisted.build()
