import addon_api.addon_api as api
import presets.api_presets as preset

twisted = api.Addon("Twisted Dimensions", "../Twisted-Lands-Addon", "twisted")

BLOCKS_FOLDER = "assets/blocks"
ITEMS_FOLDER = "assets/items"
ARMORS_FOLDER = "assets/armors"
ENTITY_FOLDER = "assets/entity"

# ==== RAINBOW ANT ====

rainbow_ant = api.Entity(
    "rainbow_ant",
    "Rainbow Ant",
    ENTITY_FOLDER,
    api.FormatVersion.v1_20_80
)

#Resource Pack
rainbow_ant.rp.add_material("default", "entity_alphatest")
rainbow_ant.rp.add_texture("default", "textures/entity/rainbow_ant")
rainbow_ant.rp.add_geometry("default", "geometry.brown_ant")
rainbow_ant.rp.add_render_controller("controller.render.brown_ant")

rainbow_ant.set_spawn_egg_item_texture("assets/items/rainbow_ant_egg_worker.png")
rainbow_ant.rp.set_spawn_egg_texture(rainbow_ant.spawn_egg_item_texture.identifier)

#animations
rainbow_ant.rp.add_animation("look_at_target", "animation.brown_ant.look_at_target")
rainbow_ant.rp.add_animation("idle", "animation.brown_ant.idle")
rainbow_ant.rp.add_animation("walk", "animation.brown_ant.walking")
rainbow_ant.rp.add_animation("climbing", "animation.brown_ant.climbing")
rainbow_ant.rp.add_animation("attack", "animation.brown_ant.attack")

#scripts-animate
rainbow_ant.rp.add_animate("look_at_target")
rainbow_ant.rp.add_animate_with_molang("climbing", "query.is_wall_climbing && !variable.attack_time > 0 && !query.is_jumping")
rainbow_ant.rp.add_animate_with_molang("idle", "query.modified_move_speed<=0.01")
rainbow_ant.rp.add_animate_with_molang("walk", "query.modified_move_speed>=0.1 && !variable.attack_time > 0")
rainbow_ant.rp.add_animate_with_molang("attack", "variable.attack_time>0")

twisted.registerEntity(rainbow_ant)

# =======================

twisted.build()
