import addon_api.addon_api as api
import presets.api_presets as preset

twisted = api.Addon("Twisted Dimensions", "../Twisted-Lands-Addon", "twisted")

ADDON_NAME = "Twisted Lands"
ADDON_DESCRIPTION = "Um addon bem daora"

# ==== Resource Pack Manifes ====
manifest_rp = api.Manifest(ADDON_NAME, ADDON_DESCRIPTION, api.ManifestType.Resources)
manifest_rp.add_author("TheLuke013")
twisted.registerManifest(manifest_rp)
# ===============================

# ==== Behaviour Pack Manifes ====
manifest_bp = api.Manifest(ADDON_NAME, ADDON_DESCRIPTION, api.ManifestType.Data)
manifest_bp.add_author("TheLuke013")
manifest_bp.add_script_module_and_dependency(api.ScriptVersion.v2_7_10)
twisted.registerManifest(manifest_bp)
# ===============================

manifest_rp.add_dependency(manifest_bp)
manifest_bp.add_dependency(manifest_rp)

twisted.build()
