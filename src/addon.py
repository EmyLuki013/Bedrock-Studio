import addon_api.addon_api as api
import presets.api_presets as preset

twisted = api.Addon("Twisted Dimensions", "../Twisted-Lands-Addon", "twisted")

BLOCKS_FOLDER = "assets/blocks"

# BLOCKS
uncrystal_wood_planks = api.Block(
    "uncrystal_wood_planks",
    "Uncrystal Wood Planks",
    api.FormatVersion.v1_20_80
)

uncrystal_wood_pillar = api.Block(
    "uncrystal_wood_pillar",
    "Uncrystal Wood Pillar",
    api.FormatVersion.v1_20_80
)

wallpaper = api.Block(
    "wallpaper",
    "Wallpaper",
    api.FormatVersion.v1_20_80
)

wallpaper_corner = api.Block(
    "wallpaper_corner",
    "Wallpaper Corner",
    api.FormatVersion.v1_20_80
)

# MENU CATEGORY
uncrystal_wood_planks.description.add_menu_category(api.MenuCategory.Construction)
uncrystal_wood_pillar.description.add_menu_category(api.MenuCategory.Construction)
wallpaper.description.add_menu_category(api.MenuCategory.Construction)
wallpaper_corner.description.add_menu_category(api.MenuCategory.Construction)

#TAG
uncrystal_wood_planks.add_component(api.TagComponent("tag:minecraft:is_pickaxe_item_destructible"))
uncrystal_wood_pillar.add_component(api.TagComponent("tag:minecraft:is_pickaxe_item_destructible"))
wallpaper.add_component(api.TagComponent("tag:minecraft:is_pickaxe_item_destructible"))
wallpaper_corner.add_component(api.TagComponent("tag:minecraft:is_pickaxe_item_destructible"))

#MAP COLOR
uncrystal_wood_planks.add_component(api.MapColorComponent("#B69834"))
uncrystal_wood_pillar.add_component(api.MapColorComponent("#B69834"))
wallpaper.add_component(api.MapColorComponent("#B69834"))
wallpaper_corner.add_component(api.MapColorComponent("#B69834"))

#DEST. EXPLOSION
uncrystal_wood_planks.add_component(api.DestructibleByExplosionComponent(1))
uncrystal_wood_pillar.add_component(api.DestructibleByExplosionComponent(1))
wallpaper.add_component(api.DestructibleByExplosionComponent(1))
wallpaper_corner.add_component(api.DestructibleByExplosionComponent(1))

#DEST. MINING
uncrystal_wood_planks.add_component(api.DestructibleByMiningComponent(1))
uncrystal_wood_pillar.add_component(api.DestructibleByMiningComponent(1))
wallpaper.add_component(api.DestructibleByMiningComponent(1))
wallpaper_corner.add_component(api.DestructibleByMiningComponent(1))

#SUBFOLDERS
uncrystal_wood_planks.set_subfolder("backroom")
uncrystal_wood_pillar.set_subfolder("backroom")
wallpaper.set_subfolder("backroom")
wallpaper_corner.set_subfolder("backroom")

#SOUNDS
uncrystal_wood_planks.set_sound("cloth")
uncrystal_wood_pillar.set_sound("cloth")
wallpaper.set_sound("cloth")
wallpaper_corner.set_sound("cloth")

# TEXTURES
uncrystal_wood_planks_tex = api.TerrainTexture(f"{twisted.namespace}:uncrystal_wood_planks") 
uncrystal_wood_pillar_tex_top = api.TerrainTexture(f"{twisted.namespace}:uncrystal_wood_pillar_top")
uncrystal_wood_pillar_tex_side = api.TerrainTexture(f"{twisted.namespace}:uncrystal_wood_pillar_side")
wallpaper_tex = api.TerrainTexture(f"{twisted.namespace}:wallpaper") 
wallpaper_corner_tex = api.TerrainTexture(f"{twisted.namespace}:wallpaper_corner")

uncrystal_wood_planks_tex.add_texture_with_dest(f"{BLOCKS_FOLDER}/uncrystal_wood_planks.png", f"textures/blocks/backroom/")
uncrystal_wood_pillar_tex_top.add_texture_with_dest(f"{BLOCKS_FOLDER}/uncrystal_wood_pillar_top.png", f"textures/blocks/backroom/")
uncrystal_wood_pillar_tex_side.add_texture_with_dest(f"{BLOCKS_FOLDER}/uncrystal_wood_pillar_side.png", f"textures/blocks/backroom/") 
wallpaper_tex.add_texture_with_dest(f"{BLOCKS_FOLDER}/wallpaper.png", f"textures/blocks/backroom/") 
wallpaper_corner_tex.add_texture_with_dest(f"{BLOCKS_FOLDER}/wallpaper_corner.png", f"textures/blocks/backroom/")

uncrystal_wood_pillar_tex_top.build(twisted)

uncrystal_wood_planks.add_texture(uncrystal_wood_planks_tex)
uncrystal_wood_pillar.add_texture(uncrystal_wood_pillar_tex_side)
#wallpaper.add_texture(wallpaper_tex)
#wallpaper_corner.add_texture(wallpaper_corner_tex)

#MATERIAL
uncrystal_top_mat = api.Material(None, None, api.RenderMethod.AlphaTest, f"{twisted.namespace}:uncrystal_wood_pillar_top")
uncrystal_side_mat = api.Material(None, None, api.RenderMethod.AlphaTest, f"{twisted.namespace}:uncrystal_wood_pillar_side")
uncrystal_wood_pillar.add_component(api.MaterialInstancesComponent(
    all=uncrystal_side_mat,
    up=uncrystal_top_mat,
    down=uncrystal_top_mat
))

wallpaper_mat = api.Material(None, None, api.RenderMethod.AlphaTest, f"{twisted.namespace}:backrooms_wallpaper")
wallpaper.add_component(api.MaterialInstancesComponent(
    all=wallpaper_mat
))
wallpaper_corner.add_component(api.MaterialInstancesComponent(
    all=wallpaper_mat
))

#GEOMETRY
wallpaper_geo = api.BlockGeometry("geometry.wallpaper_wallpaper", "wallpaper_wallpaper.geo.json", "assets/geometry/")
wallpaper_corner_geo = api.BlockGeometry("geometry.wallpaper_corner", "wallpaper_corner.geo.json", "assets/geometry/")
wallpaper_geo.copy_texture(twisted)
wallpaper_corner_geo.copy_texture(twisted)
wallpaper.add_component(api.GeometryComponent(wallpaper_geo))
wallpaper_corner.add_component(api.GeometryComponent(wallpaper_corner_geo))

#REGISTERING
twisted.registerBlock(uncrystal_wood_planks)
twisted.registerBlock(uncrystal_wood_pillar)
twisted.registerBlock(wallpaper)
twisted.registerBlock(wallpaper_corner)

twisted.build()
