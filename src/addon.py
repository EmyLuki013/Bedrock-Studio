import addon_api.addon_api as api
import presets.api_presets as preset

twisted = api.Addon("Twisted Dimensions", "../Twisted-Lands-Addon", "twisted")

BLOCKS_FOLDER = "assets/blocks"
ITEMS_FOLDER = "assets/items"
ARMORS_FOLDER = "assets/armors"

script = api.Script("main", api.ScriptLanguage.JavaScript)
script.set_subfolder("main")

twisted.registerScript(script)

twisted.build()
