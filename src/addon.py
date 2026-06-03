import addon_api.addon_api as api
import presets.api_presets as preset

twisted = api.Addon("Twisted Dimensions", "../Twisted-Lands-Addon", "twisted")

BLOCKS_FOLDER = "assets/blocks"
ITEMS_FOLDER = "assets/items"
ARMORS_FOLDER = "assets/armors"

entity = api.Entity("twisted_zombie", "Twisted Zombie", api.FormatVersion.v1_20_80)
entity.rp.add_texture("texture", "twisted_zombie.png")
entity.rp.set_spawn_egg_texture("twisted_zombie_spawn_egg.png")
entity.bp.add_component("minecraft:type_family", {"family": "undead"})

twisted.registerEntity(entity)

twisted.build()
