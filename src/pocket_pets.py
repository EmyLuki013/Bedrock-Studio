import addon_api.addon_api as api
import presets.api_presets as preset

from pathlib import Path

ADDON_NAME = "Pocket Pets"
ITEMS_FOLDER = "assets/pocket_pets"

pets = api.Addon(ADDON_NAME, "../Pocket-Pets-Addon", "pets")

# ==== MANIFEST ==== #

ADDON_DESCRIPTION = "It adds many pet items to the game"
ADDON_DESCRIPTION_PT_BR = "Adiciona muitos itens de pet ao jogo"

rp_manifest = api.Manifest(f"{ADDON_NAME} RP", ADDON_DESCRIPTION, api.ManifestType.Resources)
bp_manifest = api.Manifest(f"{ADDON_NAME} BP", ADDON_DESCRIPTION, api.ManifestType.Data)

for manifest in rp_manifest, bp_manifest:
    manifest.add_author("TheLuke013")
    manifest.add_author("Ponyo")
    manifest.desc_lang.add_translation(api.Language.pt_BR, ADDON_DESCRIPTION_PT_BR)

rp_manifest.add_dependency(bp_manifest)
bp_manifest.add_dependency(rp_manifest)

bp_manifest.add_script_module_and_dependency(api.ScriptVersion.v2_8_0Beta, api.ScriptLanguage.JavaScript)

#pets.registerManifest(rp_manifest)
#pets.registerManifest(bp_manifest)

# ================== #

# ==== PACK ICON ==== #

pack_icon = api.Texture("assets/pack_icon.png", ".", None, None)
pack_icon.copy_texture(pets)
pack_icon.copy_to_bp = True
pack_icon.copy_texture(pets)

# ================== #

# ==== ITEMS ==== #

items = []
for texture in Path(ITEMS_FOLDER).glob("*.png"):
    identifier = texture.stem
    display_name = identifier.replace('_', ' ').title()

    item = api.Item(identifier, display_name, api.FormatVersion.v1_20_80)
    item.description.add_menu_category(api.MenuCategory.Items)
    item.set_subfolder("pocket_pets")

    #TEXTURE
    item_tex = api.ItemTexture(f"{pets.namespace}:{identifier}")
    item_tex.add_texture_with_dest(texture._str.replace("\\", "/"), "textures/items/pocket_pets/")
    item.add_texture(item_tex)

    items.append(item)
    pets.registerItem(item)

#MENU CATEGORY
items_identifiers = []
for item in items:
    items_identifiers.append(f"{pets.namespace}:{item.identifier}")

pets_category = api.ItemCatalog(api.FormatVersion.v1_21_110)
pets_category.add_category(pets, ADDON_NAME, api.MenuCategory.Items, items[0].identifier, items_identifiers)
pets_category.build(pets)

# ================== #

pets.build()
