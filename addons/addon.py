import addon_api.addon_api as api
import presets.api_presets as preset

from pathlib import Path

twisted = api.Addon("Twisted Lands", "../Twisted-Lands-Addon", "twisted")

BLOCKS_FOLDER = "assets/blocks"
ITEMS_FOLDER = "assets/items"
ARMORS_FOLDER = "assets/armors"
ENTITY_FOLDER = "assets/entity"
GEOMETRIES_FOLDER = "assets/geometry"

ADDON_DESCRIPTION = ""
ADDON_NAME = "Twisted Lands"

# ==== RAINBOW ANT ====

rainbow_ant = api.Entity(
    "witch_broom",
    "Witch Broom",
    ENTITY_FOLDER,
    api.FormatVersion.v1_20_80
)

#Resource Pack
rainbow_ant.rp.add_material("default", "entity_alphatest")
rainbow_ant.rp.add_texture("default", "textures/entity/rainbow_ant")
rainbow_ant.rp.add_geometry("default", "geometry.balloon_shark")
rainbow_ant.rp.add_render_controller("controller.render.balloon_shark")

rainbow_ant.set_spawn_egg_item_texture("assets/items/balloon_shark_spawn_egg.png")
rainbow_ant.rp.set_spawn_egg_texture(rainbow_ant.spawn_egg_item_texture.identifier)

#twisted.registerEntity(rainbow_ant)

# =======================

# ==== ITEMS ==== #

for texture in Path(ITEMS_FOLDER).glob("*.png"):
    identifier = texture.stem
    display_name = identifier.replace('_', ' ').title()

    item = api.Item(identifier, display_name, api.FormatVersion.v1_20_80)
    item.description.add_menu_category(api.MenuCategory.Items)

    #TEXTURE
    item_tex = api.ItemTexture(f"{twisted.namespace}:{identifier}")
    item_tex.add_texture_with_dest(texture._str.replace("\\", "/"), "textures/items/")
    item.add_texture(item_tex)

    #twisted.registerItem(item)

# ================== #

# ==== NATURE BLOCK ==== #

for texture in Path(BLOCKS_FOLDER).glob("*.png"):
    identifier = texture.stem
    display_name = identifier.replace('_', ' ').title()

    block = preset.ConstructionBlockPreset(
        twisted,
        display_name,
        identifier,
        BLOCKS_FOLDER,
        api.FormatVersion.v1_20_80
    )
    block.sound = "grass"
    #block.tags = ["tag:minecraft:is_shears_item_destructible","tag:minecraft:is_hoe_item_destructible"]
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

for texture in Path(BLOCKS_FOLDER).glob("*.png"):
    identifier = texture.stem
    display_name = identifier.replace('_', ' ').title()

    block = preset.ConstructionBlockPreset(
        twisted,
        display_name,
        identifier,
        BLOCKS_FOLDER,
        api.FormatVersion.v1_20_80
    )

    block.createPreset()
    
# ================== #

# ==== ORES BLOCK ==== #

for texture in Path(BLOCKS_FOLDER).glob("*.png"):
    identifier = texture.stem
    display_name = identifier.replace('_', ' ').title()

    ore = preset.OrePreset(
        twisted,
        display_name,
        identifier,
        BLOCKS_FOLDER,
        api.FormatVersion.v1_20_80,
        6,
        10
    )
    ore.block.set_subfolder("ores")
    ore.explosion_resistance = 6
    ore.mining_time = 6
    ore.feature_rule.set_y_distribution(api.DistributionType.UNIFORM, [-64, 40])
    
    #ore.createPreset()
    
# ================== #

# ==== CRYSTAL WOOD
crystal_wood_tools = preset.ToolsKit(
    twisted,
    "Candy Corn",
    "candy_corn",
    "assets/items",
    api.FormatVersion.v1_20_80
)
crystal_wood_tools.add_custom_durability_component("twisted:durability")
crystal_wood_tools.set_durability(32)
crystal_wood_tools.set_destroy_speed(12)
crystal_wood_tools.set_damage_values(axe_damage=4, hoe_damage=3, pickaxe_damage=3, shovel_damage=2)
crystal_wood_tools.stickItem = "twisted:candy_cane_stick"
crystal_wood_tools.materialItem = "twisted:candy_corn"
crystal_wood_tools.craftingTags = ["crystal", "crafting_table"]

#crystal_wood_tools.createRecipes()
#crystal_wood_tools.createKit()

crystal_wood_sword = preset.SwordPreset(
    twisted,
    "Candy Corn",
    "candy_corn",
    "assets/items",
    api.FormatVersion.v1_20_80,
    1.5,
    60,
    5
)
crystal_wood_sword.stickItem = "twisted:candy_cane_stick"
crystal_wood_sword.materialItem = "twisted:candy_corn"
crystal_wood_sword.craftingTags = ["crystal", "crafting_table"]

#crystal_wood_sword.createRecipe()
#crystal_wood_sword.createPreset()

# =====================================================================

for texture in Path(ITEMS_FOLDER).glob("*.png"):
    identifier = texture.stem
    display_name = identifier.replace('_', ' ').title()

    item = preset.FoodPreset(
        twisted,
        display_name,
        identifier,
        ITEMS_FOLDER,
        api.FormatVersion.v1_20_80,
        2,
        0.8
    )
    #item.createPreset()



twisted.build()
