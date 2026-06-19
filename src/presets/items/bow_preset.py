import addon_api.addon_api as api

class BowPreset:
    def __init__(self, addon: api.Addon, name: str, identifier: str, textureFolder: str, formatVersion: api.FormatVersion):
        self.addon = addon
        self.identifier = identifier
        self.formatVersion = formatVersion
        self.texturePath = textureFolder
        self.stickItem = "minecraft:stick"
        self.stringItem = "minecraft:string"
        self.arrowItem = "minecraft:arrow"
        self.craftingTags = [api.RecipeTag.CraftingTable]
        self.durability = 200
        self.render_ctl_name = "custom_bow"

        self.bow = api.Item(f"{identifier}", f"{name}", self.formatVersion)
        self.bow.set_subfolder("bow")
        self.bow.description.add_menu_category(api.MenuCategory.Equipment)

        #Texture
        self.bow_texture = api.ItemTexture(f"{addon.namespace}:{identifier}")
        self.bow_texture.add_texture_with_dest(f"{textureFolder}/{identifier}.png", f"textures/items/bow/")
        self.bow.add_texture(self.bow_texture)

        #Attachable
        self.attachable = api.Attachable(self.identifier, self.formatVersion)
        self.attachable.set_subfolder("bows")

    def createAttachable(self):
        # ===== ATTACHABLE =====
        self.attachable.add_material("default", "entity_alphatest")
        self.attachable.add_material("enchanted", "entity_alphatest_glint")

        self.attachable.add_texture("default", f"textures/items/bow/{self.identifier}")
        self.attachable.add_texture("bow_pulling_0", f"textures/items/bow/{self.identifier}")
        self.attachable.add_texture("bow_pulling_1", f"textures/items/bow/{self.identifier}")
        self.attachable.add_texture("bow_pulling_2", f"textures/items/bow/{self.identifier}")
        self.attachable.add_texture("enchanted", "textures/misc/enchanted_item_glint")

        self.attachable.add_geometry("default", "geometry.bow_standby")
        self.attachable.add_geometry("bow_pulling_0", "geometry.bow_pulling_0")
        self.attachable.add_geometry("bow_pulling_1", "geometry.bow_pulling_1")
        self.attachable.add_geometry("bow_pulling_2", "geometry.bow_pulling_2")

        self.attachable.add_animation("wield", "animation.player.bow_custom.first_person")
        self.attachable.add_animation("thierd", "animation.player.bow_custom")
        self.attachable.add_animation("wield_first_person_pull", "animation.bow.wield_first_person_pull")

        self.attachable.add_pre_animation("variable.charge_amount = math.clamp((query.main_hand_item_max_duration - (query.main_hand_item_use_duration - query.frame_alpha + 1.0)) / 10.0, 0.0, 1.0f);")
        self.attachable.add_pre_animation(f"v.arrow = q.is_item_name_any('slot.weapon.offhand', 0, '{self.arrowItem}') || q.is_item_name_any('slot.hotbar', 0, '{self.arrowItem}') || q.is_item_name_any('slot.hotbar', 1, '{self.arrowItem}') || q.is_item_name_any('slot.hotbar', 2, '{self.arrowItem}') || q.is_item_name_any('slot.hotbar', 3, '{self.arrowItem}') || q.is_item_name_any('slot.hotbar', 4, '{self.arrowItem}') || q.is_item_name_any('slot.hotbar', 5, '{self.arrowItem}') || q.is_item_name_any('slot.hotbar', 6, '{self.arrowItem}') || q.is_item_name_any('slot.hotbar', 7, '{self.arrowItem}') || q.is_item_name_any('slot.hotbar', 8, '{self.arrowItem}') || q.is_item_name_any('slot.inventory', 0, '{self.arrowItem}') || q.is_item_name_any('slot.inventory', 1, '{self.arrowItem}') || q.is_item_name_any('slot.inventory', 2, '{self.arrowItem}') || q.is_item_name_any('slot.inventory', 3, '{self.arrowItem}') || q.is_item_name_any('slot.inventory', 4, '{self.arrowItem}') || q.is_item_name_any('slot.inventory', 5, '{self.arrowItem}') || q.is_item_name_any('slot.inventory', 6, '{self.arrowItem}') || q.is_item_name_any('slot.inventory', 7, '{self.arrowItem}') || q.is_item_name_any('slot.inventory', 8, '{self.arrowItem}') || q.is_item_name_any('slot.inventory', 9, '{self.arrowItem}') || q.is_item_name_any('slot.inventory', 10, '{self.arrowItem}') || q.is_item_name_any('slot.inventory', 11, '{self.arrowItem}') || q.is_item_name_any('slot.inventory', 12, '{self.arrowItem}') || q.is_item_name_any('slot.inventory', 13, '{self.arrowItem}') || q.is_item_name_any('slot.inventory', 14, '{self.arrowItem}') || q.is_item_name_any('slot.inventory', 15, '{self.arrowItem}') || q.is_item_name_any('slot.inventory', 16, '{self.arrowItem}') || q.is_item_name_any('slot.inventory', 17, '{self.arrowItem}') || q.is_item_name_any('slot.inventory', 18, '{self.arrowItem}') || q.is_item_name_any('slot.inventory', 19, '{self.arrowItem}') || q.is_item_name_any('slot.inventory', 20, '{self.arrowItem}') || q.is_item_name_any('slot.inventory', 21, '{self.arrowItem}') || q.is_item_name_any('slot.inventory', 22, '{self.arrowItem}') || q.is_item_name_any('slot.inventory', 23, '{self.arrowItem}') || q.is_item_name_any('slot.inventory', 24, '{self.arrowItem}') || q.is_item_name_any('slot.inventory', 25, '{self.arrowItem}') || q.is_item_name_any('slot.inventory', 26, '{self.arrowItem}');")

        self.attachable.add_animate_with_molang("wield", "c.is_first_person")
        self.attachable.add_animate_with_molang("thierd", "!c.is_first_person")
        self.attachable.add_animate_with_molang("wield_first_person_pull", "query.is_using_item && c.is_first_person && (temp.value = 0; temp.index = 0; loop(27, {temp.value = (query.is_item_name_any('slot.inventory', temp.index, " + f"'{self.arrowItem}') || (query.is_item_name_any('slot.hotbar', temp.index, '{self.arrowItem}'))); temp.value ?" + " {return temp.value;}; temp.index = temp.index+1;}););")

        self.attachable.add_render_controller(f"controller.render.{self.render_ctl_name}")

        self.addon.registerAttachable(self.attachable)

        # ===== ANIMATION =====
        bow_custom_animations = api.Animations("bow_custom", api.FormatVersion.v1_8_0)

        bow_custom_anim = api.Animation("player.bow_custom", True, 0.0)
        bow_custom_anim.add_bone_animation("rightitem", 0.0, None, [0.5, -2, 0], None)
        bow_custom_animations.add_animation(bow_custom_anim)

        bow_custom_first_person_anim = api.Animation("player.bow_custom.first_person", True, 0.0)
        bow_custom_first_person_anim.add_bone_animation(
            "rightitem", 0.0,

            ["c.is_first_person?30:0",
            "c.is_first_person?-120:0",
            "c.is_first_person?-60:0"],

            ["c.is_first_person?-6:0",
            "c.is_first_person?-5:0",
            "c.is_first_person?-2:0"],
            None
            )
        bow_custom_animations.add_animation(bow_custom_first_person_anim)

        self.addon.registerAnimations(bow_custom_animations)

        # ===== RENDER CONTROLLER =====
        render_controller = """{
	"format_version": "1.10.0",
	"render_controllers": {
		"controller.render.custom_bow": {
			"arrays": {
				"textures": {
					"array.bow_texture_frames": [
						"texture.default",
						"texture.bow_pulling_0",
						"texture.bow_pulling_1",
						"texture.bow_pulling_2"
					]
				},
				"geometries": {
					"array.bow_geo_frames": [
						"geometry.default",
						"geometry.bow_pulling_0",
						"geometry.bow_pulling_1",
						"geometry.bow_pulling_2"
					]
				}
			},
			"geometry": "array.bow_geo_frames[math.abs(query.item_in_use_duration) > 150 && query.main_hand_item_use_duration > 0 ? 3 : math.abs(query.item_in_use_duration / 50)]",
			"materials": [
				{
					"*": "variable.is_enchanted?material.enchanted:material.default"
				}
			],
			"textures": [
				"array.bow_texture_frames[math.abs(query.item_in_use_duration) > 150 && query.main_hand_item_use_duration > 0 ? 3 : math.abs(query.item_in_use_duration / 50)]",
				"texture.enchanted"
			]
		}
	}
}"""
        render_controller_file = f"{self.addon.rp_path}/render_controllers/{self.render_ctl_name}.json"
        with open(render_controller_file, 'w') as file:
            file.write(render_controller)

    def createRecipe(self):
        recipe = api.RecipeShaped(f"{self.identifier}", self.formatVersion)
        for tag in self.craftingTags:
            recipe.add_tag(tag)
        recipe.set_subfolder("crafting_table/bow")
        recipe.add_key("S", self.stringItem)
        recipe.add_key("#", self.stickItem)
        recipe.add_result(f"{self.addon.namespace}:{self.identifier}")
        recipe.add_unlock(self.stringItem)

        recipe.set_pattern([
            " #S",
			"# S",
			" #S"
        ])

        self.addon.registerRecipe(recipe)

    def createPreset(self):
        self.bow.add_component(api.UseAnimationComponent(api.UseAnimation.Bow))
        self.bow.add_component(api.DurabilityComponent(self.durability, None, None))
        self.bow.add_component(api.StackedByDataComponent(False))
        self.bow.add_component(api.MaxStackSizeComponent(1))
        self.bow.add_component(api.UseModifiersComponent(0.35, 99999999))
        self.bow.add_component(api.HandEquippedComponent(True))
        self.bow.add_component(api.EnchantableComponent(10, api.EnchantableSlots.Bow))
        self.bow.add_component(api.ShooterComponent(
            [
                {
                    "item": "minecraft:arrow",
                    "use_offhand": True,
                    "search_inventory": True,
                    "use_in_creative": True
                }
            ],
            None,
            None,
            1.5,
            None,
            True
        ))

        self.addon.registerItem(self.bow)