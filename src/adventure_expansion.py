import addon_api.addon_api as api
import presets.api_presets as preset

from pathlib import Path

ADDON_NAME = "Adventure Expansion (2.0)"
ADDON_FOLDER = "assets/adventure_expansion"
ITEMS_FOLDER = f"{ADDON_FOLDER}/items"
FOOD_FOLDER = f"{ITEMS_FOLDER}/food"
MEAT_FOLDER = f"{FOOD_FOLDER}/meat"
ORES_FOLDER = f"{ITEMS_FOLDER}/ores"
NATURE_FOLDER = f"{ITEMS_FOLDER}/nature"
EQUIPMENT_FOLDER = f"{ITEMS_FOLDER}/equipment"
ROCK_FOLDER = f"{ITEMS_FOLDER}/rock"
BOW_FOLDER = f"{ITEMS_FOLDER}/bow"

adventure = api.Addon(ADDON_NAME, "../Adventure-Expansion-Addon", "ore")

# ==== MANIFEST ==== #

ADDON_DESCRIPTION = "Um addon que adiciona coisas do Orespawn e outras novas"

rp_manifest = api.Manifest(f"{ADDON_NAME} RP", ADDON_DESCRIPTION, api.ManifestType.Resources)
bp_manifest = api.Manifest(f"{ADDON_NAME} BP", ADDON_DESCRIPTION, api.ManifestType.Data)

for manifest in rp_manifest, bp_manifest:
    manifest.add_author("TheLuke013")

rp_manifest.add_dependency(bp_manifest)
bp_manifest.add_dependency(rp_manifest)

bp_manifest.add_script_module_and_dependency(api.ScriptVersion.v2_8_0Beta, api.ScriptLanguage.JavaScript)

#adventure.registerManifest(rp_manifest)
#adventure.registerManifest(bp_manifest)

# ================== #

# ==== PACK ICON ==== #

pack_icon = api.Texture(f"{ADDON_FOLDER}/pack_icon.png", ".", None, None)
#pack_icon.copy_texture(adventure)
pack_icon.copy_to_bp = True
#pack_icon.copy_texture(adventure)

# ================== #

# ==== ITEMS ==== #

for texture in Path(ITEMS_FOLDER).glob("*.png"):
    identifier = texture.stem
    display_name = identifier.replace('_', ' ').title()

    item = api.Item(identifier, display_name, api.FormatVersion.v1_20_80)
    item.description.add_menu_category(api.MenuCategory.Items)

    #TEXTURE
    item_tex = api.ItemTexture(f"{adventure.namespace}:{identifier}")
    item_tex.add_texture_with_dest(texture._str.replace("\\", "/"), "textures/items/")
    item.add_texture(item_tex)

    #adventure.registerItem(item)

# ================== #

# ==== FOODS ==== #

for texture in Path(FOOD_FOLDER).glob("*.png"):
    identifier = texture.stem
    display_name = identifier.replace('_', ' ').title()

    item = preset.FoodPreset(
        adventure,
        display_name,
        identifier,
        FOOD_FOLDER,
        api.FormatVersion.v1_20_80,
        2,
        0.8
    )
    #item.createPreset()

meats = []
for meat in Path(MEAT_FOLDER).glob("*.png"):
    meats.append(meat.stem.replace("cooked_", "").replace("raw_", ""))

meats_processed = []
for texture in meats:
    is_processed = False
    if len(meats_processed) >= 1:
        for i in range(len(meats_processed)):
            if texture == meats_processed[i]:
                is_processed = True
                continue

    if is_processed:
        continue

    identifier = texture
    display_name = identifier.replace('_', ' ').title()

    item = preset.FoodMeatPreset(
        adventure,
        display_name,
        identifier,
        MEAT_FOLDER,
        api.FormatVersion.v1_20_80,
        2,
        0.8,
        4,
        2.7
    )
    #item.createCookingRecipe()
    #item.createPresets()
    meats_processed.append(texture)

# ================== #

# ==== ORES ==== #

for texture in Path(ORES_FOLDER).glob("*.png"):
    identifier = texture.stem
    display_name = identifier.replace('_', ' ').title()

    item = api.Item(identifier, display_name, api.FormatVersion.v1_20_80)
    item.description.add_menu_category(api.MenuCategory.Items)
    item.set_subfolder("ores")

    #TEXTURE
    item_tex = api.ItemTexture(f"{adventure.namespace}:{identifier}")
    item_tex.add_texture_with_dest(texture._str.replace("\\", "/"), "textures/items/ores/")
    item.add_texture(item_tex)

    adventure.registerItem(item)

# ================== #

# ==== NATURE ==== #

for texture in Path(NATURE_FOLDER).glob("*.png"):
    identifier = texture.stem
    display_name = identifier.replace('_', ' ').title()

    item = api.Item(identifier, display_name, api.FormatVersion.v1_20_80)
    item.description.add_menu_category(api.MenuCategory.Nature)
    item.set_subfolder("nature")

    #TEXTURE
    item_tex = api.ItemTexture(f"{adventure.namespace}:{identifier}")
    item_tex.add_texture_with_dest(texture._str.replace("\\", "/"), "textures/items/nature/")
    item.add_texture(item_tex)

    adventure.registerItem(item)

# ================== #

# ==== EQUIPMENT ==== #

for texture in Path(EQUIPMENT_FOLDER).glob("*.png"):
    identifier = texture.stem
    display_name = identifier.replace('_', ' ').title()

    item = api.Item(identifier, display_name, api.FormatVersion.v1_20_80)
    item.description.add_menu_category(api.MenuCategory.Equipment)
    item.add_component(api.HandEquippedComponent())
    item.add_component(api.AllowOffHandComponent())
    item.set_subfolder("equipment")

    #TEXTURE
    item_tex = api.ItemTexture(f"{adventure.namespace}:{identifier}")
    item_tex.add_texture_with_dest(texture._str.replace("\\", "/"), "textures/items/equipment/")
    item.add_texture(item_tex)

    adventure.registerItem(item)

# ================== #

# ==== ROCK ==== #

rocks = []
for texture in Path(ROCK_FOLDER).glob("*.png"):
    identifier = texture.stem
    display_name = identifier.replace('_', ' ').title()

    item = api.Item(identifier, display_name, api.FormatVersion.v1_20_80)
    item.description.add_menu_category(api.MenuCategory.Equipment)
    item.add_component(api.UseModifiersComponent(0, 1))
    item.add_component(api.ThrowableComponent(None, None, None, None, None, None))
    item.set_subfolder("rock")

    #TEXTURE
    item_tex = api.ItemTexture(f"{adventure.namespace}:{identifier}")
    item_tex.add_texture_with_dest(texture._str.replace("\\", "/"), "textures/items/rock/")
    item.add_texture(item_tex)

    rocks.append(item)
    adventure.registerItem(item)

#MENU CATEGORY
rocks_identifiers = []
for rock in rocks:
    rocks_identifiers.append(f"{adventure.namespace}:{item.identifier}")

rocks_category = api.ItemCatalog(api.FormatVersion.v1_21_110)
rocks_category.add_category(adventure, ADDON_NAME, api.MenuCategory.Equipment, rocks[0].identifier, rocks_identifiers)
rocks_category.build(adventure)

# ================== #

# ==== BOW ==== #

for texture in Path(BOW_FOLDER).glob("*.png"):
    identifier = texture.stem
    display_name = identifier.replace('_', ' ').title()

    item = api.Item(identifier, display_name, api.FormatVersion.v1_20_80)
    item.description.add_menu_category(api.MenuCategory.Equipment)
    
    item.add_component(api.UseModifiersComponent(0, 1))
    item.add_component(api.ThrowableComponent(None, None, None, None, None, None))
    item.set_subfolder("bow")

    #TEXTURE
    item_tex = api.ItemTexture(f"{adventure.namespace}:{identifier}")
    item_tex.add_texture_with_dest(texture._str.replace("\\", "/"), "textures/items/bow/")
    item.add_texture(item_tex)

    adventure.registerItem(item)

# ================== #

adventure.build()
