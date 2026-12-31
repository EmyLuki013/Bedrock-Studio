import addon_api.addon_api as api
import presets.api_presets as preset

from pathlib import Path

ADDON_NAME = "Adventure Network"
ADDON_FOLDER = "assets"

adventure = api.Addon(ADDON_NAME, "../Adventure-Network-Addon", "network")

# ==== MANIFEST ==== #

ADDON_DESCRIPTION = "Um addon misturando personagens da cartoon, como trajes e inimigos para a sua aventura"

rp_manifest = api.Manifest(f"{ADDON_NAME} RP", ADDON_DESCRIPTION, api.ManifestType.Resources)
bp_manifest = api.Manifest(f"{ADDON_NAME} BP", ADDON_DESCRIPTION, api.ManifestType.Data)

for manifest in rp_manifest, bp_manifest:
    manifest.add_author("Emy Lukie(TheLuke013)")
    manifest.add_author("Torrelexado")

rp_manifest.add_dependency(bp_manifest)
bp_manifest.add_dependency(rp_manifest)

bp_manifest.add_script_module_and_dependency(api.ScriptVersion.v2_8_0Beta, api.ScriptLanguage.JavaScript)

adventure.registerManifest(rp_manifest)
adventure.registerManifest(bp_manifest)

# ================== #

# ==== PACK ICON ==== #

pack_icon = api.Texture(f"{ADDON_FOLDER}/pack_icon.png", ".", None, None)
pack_icon.copy_texture(adventure)
pack_icon.copy_to_bp = True
pack_icon.copy_texture(adventure)

# ================== #

# ==== SCRIPT ==== #

main_script = api.Script("main")
main_script.set_subfolder("network")
main_script.add_line("console.log('Hello World');")
adventure.registerScript(main_script)

# ================== #

adventure.build()