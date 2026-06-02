import addon_api.addon_api as api
import presets.api_presets as preset

twisted = api.Addon("Twisted Dimensions", "../Twisted-Lands-Addon", "twisted")

BLOCKS_FOLDER = "assets/blocks"

item_catalog = api.ItemCatalog(api.FormatVersion.v1_21_110)
item_catalog.add_category(twisted, "Twisted Category", api.MenuCategory.Construction, "twisted:twisted_block", ["twisted:twisted_block"])
item_catalog.build(twisted)

twisted.build()
