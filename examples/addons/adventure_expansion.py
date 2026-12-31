import addon_api.addon_api as api
import presets.api_presets as preset

from pathlib import Path

ADDON_NAME = "Adventure Expansion (2.0)"
ADDON_FOLDER = "assets/adventure_expansion"
ITEMS_FOLDER = f"{ADDON_FOLDER}/items"
ARMORS_FOLDER = f"{ADDON_FOLDER}/armors"
FOOD_FOLDER = f"{ITEMS_FOLDER}/food"
MEAT_FOLDER = f"{FOOD_FOLDER}/meat"
ORES_FOLDER = f"{ITEMS_FOLDER}/ores"
NATURE_FOLDER = f"{ITEMS_FOLDER}/nature"
EQUIPMENT_FOLDER = f"{ITEMS_FOLDER}/equipment"
ROCK_FOLDER = f"{ITEMS_FOLDER}/rock"
BOW_FOLDER = f"{ITEMS_FOLDER}/bow"
CAGE_FOLDER = f"{ITEMS_FOLDER}/cage"
WEAPONS_FOLDER = f"{ITEMS_FOLDER}/weapons"
TOOLS_FOLDER = f"{ITEMS_FOLDER}/tools"
ARMOR_KIT_FOLDER = f"{ITEMS_FOLDER}/armor_kit"
FULLKIT_FOLDER = f"{ITEMS_FOLDER}/fullkit"
SPAWN_EGGS_FOLDER = f"{ITEMS_FOLDER}/spawn_eggs"

BLOCKS_FOLDER = f"{ADDON_FOLDER}/blocks"
CONSTRUCTION_BLOCK_FOLDER = f"{BLOCKS_FOLDER}/construction"
NATURE_BLOCK_FOLDER = f"{BLOCKS_FOLDER}/nature"
ORE_BLOCK_FOLDER = f"{BLOCKS_FOLDER}/ores"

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

# ==== SCRIPT ==== #

main_script = api.Script("main")
main_script.set_subfolder("orespawn")
main_script.add_line("console.log('Hello World');")
#adventure.registerScript(main_script)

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

    #adventure.registerItem(item)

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

    #adventure.registerItem(item)

# ================== #

# ==== EQUIPMENT ==== #

for texture in Path(EQUIPMENT_FOLDER).glob("*.png"):
    identifier = texture.stem
    display_name = identifier.replace('_', ' ').title()

    item = api.Item(identifier, display_name, api.FormatVersion.v1_20_80)
    item.description.add_menu_category(api.MenuCategory.Equipment)
    item.add_component(api.HandEquippedComponent(True))
    item.add_component(api.AllowOffHandComponent(True))
    item.set_subfolder("equipment")

    #TEXTURE
    item_tex = api.ItemTexture(f"{adventure.namespace}:{identifier}")
    item_tex.add_texture_with_dest(texture._str.replace("\\", "/"), "textures/items/equipment/")
    item.add_texture(item_tex)

    #adventure.registerItem(item)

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
    #adventure.registerItem(item)

#MENU CATEGORY
rocks_identifiers = []
for rock in rocks:
    rocks_identifiers.append(f"{adventure.namespace}:{rock.identifier}")

rocks_category = api.ItemCatalog(api.FormatVersion.v1_21_110)
rocks_category.add_category(adventure, "rocks", api.MenuCategory.Equipment, rocks_identifiers[0], rocks_identifiers)
#rocks_category.build(adventure)

# ================== #

# ==== BOW ==== #

for texture in Path(BOW_FOLDER).glob("*.png"):
    identifier = texture.stem
    display_name = identifier.replace('_', ' ').title()

    bow = preset.BowPreset(
        adventure,
        display_name,
        identifier,
        BOW_FOLDER,
        api.FormatVersion.v1_20_80
    )
    #bow.createRecipe()
    #bow.createAttachable()
    #bow.createPreset()

# ================== #

# ==== CAGE ==== #

cages = []
for texture in Path(CAGE_FOLDER).glob("*.png"):
    identifier = texture.stem
    display_name = identifier.replace('_', ' ').title()

    item = api.Item(identifier, display_name, api.FormatVersion.v1_20_80)
    item.description.add_menu_category(api.MenuCategory.Items)
    item.set_subfolder("cage")

    #TEXTURE
    item_tex = api.ItemTexture(f"{adventure.namespace}:{identifier}")
    item_tex.add_texture_with_dest(texture._str.replace("\\", "/"), "textures/items/cage/")
    item.add_texture(item_tex)

    #adventure.registerItem(item)
    cages.append(item)

#MENU CATEGORY
cages_identifiers = []
for cage in cages:
    cages_identifiers.append(f"{adventure.namespace}:{cage.identifier}")

cages_category = api.ItemCatalog(api.FormatVersion.v1_21_110)
cages_category.add_category(adventure, "cages", api.MenuCategory.Items, cages_identifiers[0], cages_identifiers)
#cages_category.build(adventure)

# ================== #

# ==== WEAPONS ==== #

for texture in Path(WEAPONS_FOLDER).glob("*.png"):
    identifier = texture.stem
    display_name = identifier.replace('_', ' ').title()

    weapon = preset.SwordPreset(
        adventure,
        display_name,
        identifier,
        WEAPONS_FOLDER,
        api.FormatVersion.v1_20_80,
        10,
        256,
        5
    )
    #weapon.createRecipe()
    #weapon.createPreset()

# ================== #

# ==== TOOLS ==== #

tools = [
    "crystal_wood",
    "kyanite"
]
for tool in tools:
    display_name = tool.replace('_', ' ').title()

    weapon = preset.ToolsKit(
        adventure,
        display_name,
        tool,
        TOOLS_FOLDER,
        api.FormatVersion.v1_20_80
    )
    weapon.craftingTags = ["crystal"]
    weapon.materialItem = tool
    weapon.stickItem = "ore:crystal_sticks"

    #weapon.createRecipes()
    #weapon.createKit()

# ================== #

# ==== ARMOR ==== #

armors = [
    ["royal", ""]
]
for armor in armors:
    display_name = armor[0].replace('_', ' ').title()

    armorKit = preset.ArmorKit(
        adventure,
        display_name,
        armor[0],
        ARMOR_KIT_FOLDER,
        ARMORS_FOLDER,
        api.FormatVersion.v1_20_80
    )
    armorKit.set_durability(200)
    armorKit.set_protection(8, 14, 12, 8)
    #armorKit.createRecipes()
    #armorKit.createKit()

# ================== #

# ==== FULLKIT ==== #

fullkits = [
    ["amethyst", "ore:amethyst"],
    ["emerald", "minecraft:emerald"],
    ["pink", "ore:pink_ingot"],
    ["ruby", "ore:ruby"],
    ["tigers_eye", "ore:tigers_eye_ingot"],
    ["ultimate", "ore:titanium_ingot"]
]
for fullkit in fullkits:
    display_name = fullkit[0].replace('_', ' ').title()

    kit = preset.FullKit(
        adventure,
        display_name,
        fullkit[0],
        FULLKIT_FOLDER,
        ARMORS_FOLDER,
        api.FormatVersion.v1_20_80
    )
    kit.materialItem = fullkit[1]

    kit.tools_kit.add_custom_durability_component("orespawn:durability")
    kit.tools_kit.set_durability(2032)
    kit.tools_kit.set_destroy_speed(9)
    kit.tools_kit.set_damage_values(axe_damage=8, hoe_damage=7, pickaxe_damage=7, shovel_damage=6)

    kit.armor_kit.set_durability(2032)
    kit.armor_kit.set_protection(helmet_protection=3, chestplate_protection=8, leggings_protection=6, boots_protection=3)

    #kit.createFullKit(True)

# ================== #

# ==== SPAWN EGGS ==== #

for texture in Path(SPAWN_EGGS_FOLDER).glob("*.png"):
    identifier = texture.stem

    #TEXTURE
    item_tex = api.ItemTexture(identifier)
    item_tex.add_texture_with_dest(texture._str.replace("\\", "/"), "textures/items/")
    #item_tex.build(adventure)
    

# ================== #

# ==== NATURE BLOCK ==== #

for texture in Path(NATURE_BLOCK_FOLDER).glob("*.png"):
    identifier = texture.stem
    display_name = identifier.replace('_', ' ').title()

    block = preset.ConstructionBlockPreset(
        adventure,
        display_name,
        identifier,
        NATURE_BLOCK_FOLDER,
        api.FormatVersion.v1_20_80
    )
    block.sound = "grass"
    block.tags = ["tag:minecraft:is_shears_item_destructible","tag:minecraft:is_hoe_item_destructible"]
    block.map_color = "#0D3F00"
    block.explosion_resistance = 0.2
    block.mining_time = 0.35
    block.block.set_subfolder("nature")
    block.block.description.add_menu_category(api.MenuCategory.Nature, api.GroupCategory.Leaves)
    block.block.add_component(api.LightDampeningComponent(5))
    block.block.add_component(api.FlammableComponent(None, 5, 20))

    #block.createPreset()
    
# ================== #

# ==== CONSTRUCTION BLOCK ==== #

for texture in Path(CONSTRUCTION_BLOCK_FOLDER).glob("*.png"):
    identifier = texture.stem
    display_name = identifier.replace('_', ' ').title()

    block = preset.ConstructionBlockPreset(
        adventure,
        display_name,
        identifier,
        CONSTRUCTION_BLOCK_FOLDER,
        api.FormatVersion.v1_20_80
    )

    #block.createPreset()
    
# ================== #

# ==== DRIED ORES BLOCK ==== #

for texture in Path(ORE_BLOCK_FOLDER).glob("*.png"):
    identifier = texture.stem
    display_name = identifier.replace('_', ' ').title()
    display_name = display_name.removeprefix("Ore ")
    display_name = display_name + " Ore"

    spawn_egg_name = "ore:" + identifier.removeprefix("ore_") + "_spawn_egg"

    ore = preset.OrePreset(
        adventure,
        display_name,
        identifier,
        ORE_BLOCK_FOLDER,
        api.FormatVersion.v1_20_80,
        4,
        1
    )
    ore.block.set_subfolder("ores/dried")
    ore.sound = "gravel"
    ore.explosion_resistance = 6
    ore.mining_time = 0.6
    ore.tags = []
    ore.feature_rule.set_y_distribution(api.DistributionType.UNIFORM, [40, 128])

    #ore.createPreset()

    egg_recipe = api.RecipeShapeless(identifier, api.FormatVersion.v1_20_80)
    egg_recipe.set_subfolder("crafting_table/dried")
    egg_recipe.add_unlock(f"{adventure.namespace}:{identifier}")
    egg_recipe.add_ingredient("minecraft:water_bucket")
    egg_recipe.add_ingredient(f"{adventure.namespace}:{identifier}")
    egg_recipe.add_tag(api.RecipeTag.CraftingTable)
    egg_recipe.add_result(spawn_egg_name)

    #egg_recipe.build(adventure)
    
# ================== #

# ==== ORES BLOCK ==== #

for texture in Path(ORE_BLOCK_FOLDER).glob("*.png"):
    identifier = texture.stem
    display_name = identifier.replace('_', ' ').title()
    material = identifier.replace('_ore', '')

    ore = preset.OrePreset(
        adventure,
        display_name,
        identifier,
        ORE_BLOCK_FOLDER,
        api.FormatVersion.v1_20_80,
        4,
        1
    )
    ore.feature_rule.set_y_distribution(api.DistributionType.UNIFORM, [-64, 20])

    #ore.createLootTable(f"{adventure.namespace}:{material}")
    #ore.createRecipe(f"{adventure.namespace}:{material}")
    #ore.createPreset()
    
# ================== #

# ==== SPAWN EGGS ==== #

for texture in Path(BLOCKS_FOLDER).glob("*.png"):
    identifier = texture.stem

    #TEXTURE
    item_tex = api.TerrainTexture(identifier)
    item_tex.add_texture_with_dest(texture._str.replace("\\", "/"), "textures/blocks/")
    item_tex.build(adventure)
    

# ================== #

adventure.build()
