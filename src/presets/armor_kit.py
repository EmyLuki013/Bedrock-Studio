import addon_api.addon_api as api

class ArmorKit:
    def __init__(self, addon: api.Addon, name: str, identifier: str, itemsTexFolder: str, armorTexFolder: str, formatVersion: api.FormatVersion):
        self.addon = addon
        self.name = name
        self.identifier = identifier
        self.itemsTexFolder = itemsTexFolder
        self.armorTexFolder = armorTexFolder
        self.formatVersion = formatVersion

        #AMOR PIECES
        self.helmet = api.Item(f"{identifier}_helmet", f"{name} Helmet", self.formatVersion)
        self.chestplate = api.Item(f"{identifier}_chestplate", f"{name} Chestplate", self.formatVersion)
        self.leggings = api.Item(f"{identifier}_leggings", f"{name} Leggings", self.formatVersion)
        self.boots = api.Item(f"{identifier}_boots", f"{name} Boots", self.formatVersion)

        self.helmet.set_subfolder(f"armors/{identifier}")
        self.chestplate.set_subfolder(f"armors/{identifier}")
        self.leggings.set_subfolder(f"armors/{identifier}")
        self.boots.set_subfolder(f"armors/{identifier}")

        #TEXTURES
        self.helmet_texture = api.ItemTexture(f"{addon.namespace}:{identifier}_helmet")
        self.chestplate_texture = api.ItemTexture(f"{addon.namespace}:{identifier}_chestplate")
        self.leggings_texture = api.ItemTexture(f"{addon.namespace}:{identifier}_leggings")
        self.boots_texture = api.ItemTexture(f"{addon.namespace}:{identifier}_boots")

        #SETTING TEXTURES
        self.helmet_texture.add_texture_with_dest(f"{self.armorTexFolder}/{identifier}_helmet.png", f"textures/items/armors/{identifier}/")
        self.chestplate_texture.add_texture_with_dest(f"{self.armorTexFolder}/{identifier}_chestplate.png", f"textures/items/armors/{identifier}/")
        self.leggings_texture.add_texture_with_dest(f"{self.armorTexFolder}/{identifier}_leggings.png", f"textures/items/armors/{identifier}/")
        self.boots_texture.add_texture_with_dest(f"{self.armorTexFolder}/{identifier}_boots.png", f"textures/items/armors/{identifier}/")

        self.helmet.add_texture(self.helmet_texture)
        self.chestplate.add_texture(self.chestplate_texture)
        self.leggings.add_texture(self.leggings_texture)
        self.boots.add_texture(self.boots_texture)

        #MENU CATEGORY
        self.helmet.description.add_menu_category(api.MenuCategory.Equipment, api.GroupCategory.Helmet)
        self.chestplate.description.add_menu_category(api.MenuCategory.Equipment, api.GroupCategory.Chestplate)
        self.leggings.description.add_menu_category(api.MenuCategory.Equipment, api.GroupCategory.Leggings)
        self.boots.description.add_menu_category(api.MenuCategory.Equipment, api.GroupCategory.Boots)

        #Armor Attachables TEXTURES
        self.armor_tex1 = api.Texture(f"{self.armorTexFolder}/{identifier}_1.png", "textures/models/armor/", None, None)
        self.armor_tex2 = api.Texture(f"{self.armorTexFolder}/{identifier}_2.png", "textures/models/armor/", None, None)

        #Armor Attachables
        self.helmet_attachable = api.Attachable(f"{identifier}_helmet", self.formatVersion)
        self.chestplate_attachable = api.Attachable(f"{identifier}_chestplate", self.formatVersion)
        self.leggings_attachable = api.Attachable(f"{identifier}_leggings", self.formatVersion)
        self.boots_attachable = api.Attachable(f"{identifier}_boots", self.formatVersion)

        self.helmet_attachable.set_subfolder(f"armors/{identifier}")
        self.chestplate_attachable.set_subfolder(f"armors/{identifier}")
        self.leggings_attachable.set_subfolder(f"armors/{identifier}")
        self.boots_attachable.set_subfolder(f"armors/{identifier}")

    def set_durability(self, durability: int):
        self.helmet.add_component(api.DurabilityComponent(durability, 100, 60))
        self.chestplate.add_component(api.DurabilityComponent(durability, 100, 60))
        self.leggings.add_component(api.DurabilityComponent(durability, 100, 60))
        self.boots.add_component(api.DurabilityComponent(durability, 100, 60))

    def set_protection(self, helmet_protection: int, chestplate_protection: int, leggings_protection: int, boots_protection: int):
        self.helmet.add_component(api.WearableComponent(helmet_protection, api.ArmorSlots.Head))
        self.chestplate.add_component(api.WearableComponent(chestplate_protection, api.ArmorSlots.Chest))
        self.leggings.add_component(api.WearableComponent(leggings_protection, api.ArmorSlots.Legs))
        self.boots.add_component(api.WearableComponent(boots_protection, api.ArmorSlots.Feet))

    def createRecipes(self):
        helmet_recipe = api.RecipeShaped(f"{self.identifier}_helmet", self.formatVersion)
        chest_recipe = api.RecipeShaped(f"{self.identifier}_chestplate", self.formatVersion)
        legging_recipe = api.RecipeShaped(f"{self.identifier}_leggings", self.formatVersion)
        boots_recipe = api.RecipeShaped(f"{self.identifier}_boots", self.formatVersion)

        #Helmet
        helmet_recipe.add_tag(api.RecipeTag.CraftingTable)
        helmet_recipe.set_subfolder(f"crafting_table/armors/{self.identifier}")
        helmet_recipe.add_key("#", f"{self.addon.namespace}:{self.identifier}")
        helmet_recipe.add_result(f"{self.addon.namespace}:{self.identifier}_helmet")
        helmet_recipe.add_unlock(f"{self.addon.namespace}:{self.identifier}")

        helmet_recipe.set_pattern([
            "###",
			"# #"
        ])

        # ======================================================================

        #Chestplate
        chest_recipe.add_tag(api.RecipeTag.CraftingTable)
        chest_recipe.set_subfolder(f"crafting_table/armors/{self.identifier}")
        chest_recipe.add_key("#", f"{self.addon.namespace}:{self.identifier}")
        chest_recipe.add_result(f"{self.addon.namespace}:{self.identifier}_chestplate")
        chest_recipe.add_unlock(f"{self.addon.namespace}:{self.identifier}")

        chest_recipe.set_pattern([
            "# #",
			"###",
			"###"
        ])

         # ======================================================================

        #Leggings
        legging_recipe.add_tag(api.RecipeTag.CraftingTable)
        legging_recipe.set_subfolder(f"crafting_table/armors/{self.identifier}")
        legging_recipe.add_key("#", f"{self.addon.namespace}:{self.identifier}")
        legging_recipe.add_result(f"{self.addon.namespace}:{self.identifier}_leggings")
        legging_recipe.add_unlock(f"{self.addon.namespace}:{self.identifier}")

        legging_recipe.set_pattern([
            "###",
			"# #",
			"# #"
        ])

         # ======================================================================

        #Boots
        boots_recipe.add_tag(api.RecipeTag.CraftingTable)
        boots_recipe.set_subfolder(f"crafting_table/armors/{self.identifier}")
        boots_recipe.add_key("#", f"{self.addon.namespace}:{self.identifier}")
        boots_recipe.add_result(f"{self.addon.namespace}:{self.identifier}_boots")
        boots_recipe.add_unlock(f"{self.addon.namespace}:{self.identifier}")

        boots_recipe.set_pattern([
            "# #",
			"# #"
        ])

         # ======================================================================

        self.addon.registerRecipe(helmet_recipe)
        self.addon.registerRecipe(chest_recipe)
        self.addon.registerRecipe(legging_recipe)
        self.addon.registerRecipe(boots_recipe)

    def createKit(self):
        #COMMON COMPONENTS
        stack_size = api.MaxStackSizeComponent(1)

        for tool in [self.helmet, self.chestplate, self.leggings, self.boots]:
            repairable = api.RepairableComponent()
            repairable.add_repair_item([f"{self.addon.namespace}:{self.identifier}"], "query.max_durability*0.25")
            repairable.add_repair_item([f"{self.addon.namespace}:{self.identifier}_{tool.identifier.split('_')[-1]}"], "context.other->query.remaining_durability+0.12*context.other->query.max_durability")
            tool.add_component(repairable)

        #Helmet
        self.helmet.add_component(stack_size)
        self.helmet.add_component(api.EnchantableComponent(9, api.EnchantableSlots.ArmorHead))

        #Chestplate
        self.chestplate.add_component(stack_size)
        self.chestplate.add_component(api.EnchantableComponent(9, api.EnchantableSlots.ArmorTorso))
        #Leggings
        self.leggings.add_component(stack_size)
        self.leggings.add_component(api.EnchantableComponent(9, api.EnchantableSlots.ArmorLegs))

        #Boots
        self.boots.add_component(stack_size)
        self.boots.add_component(api.EnchantableComponent(9, api.EnchantableSlots.ArmorFeet))

        #Registering items
        self.addon.registerItem(self.helmet)
        self.addon.registerItem(self.chestplate)
        self.addon.registerItem(self.leggings)
        self.addon.registerItem(self.boots)

        # ==== ATTACHABLES====

        #Materials for attachables
        self.helmet_attachable.add_material("default", "armor")
        self.helmet_attachable.add_material("enchanted", "armor_enchanted")

        self.chestplate_attachable.add_material("default", "armor")
        self.chestplate_attachable.add_material("enchanted", "armor_enchanted")

        self.leggings_attachable.add_material("default", "armor")
        self.leggings_attachable.add_material("enchanted", "armor_enchanted")

        self.boots_attachable.add_material("default", "armor")
        self.boots_attachable.add_material("enchanted", "armor_enchanted")

        #Textures for attachables
        self.helmet_attachable.add_texture("default", self.armor_tex1.toPath + self.armor_tex1.fromPath.split('/')[-1].replace(".png", ""))
        self.helmet_attachable.add_texture("enchanted", "textures/misc/enchanted_item_glint")

        self.chestplate_attachable.add_texture("default", self.armor_tex1.toPath + self.armor_tex1.fromPath.split('/')[-1].replace(".png", ""))
        self.chestplate_attachable.add_texture("enchanted", "textures/misc/enchanted_item_glint")

        self.leggings_attachable.add_texture("default", self.armor_tex2.toPath + self.armor_tex2.fromPath.split('/')[-1].replace(".png", ""))
        self.leggings_attachable.add_texture("enchanted", "textures/misc/enchanted_item_glint")

        self.boots_attachable.add_texture("default", self.armor_tex1.toPath + self.armor_tex1.fromPath.split('/')[-1].replace(".png", ""))
        self.boots_attachable.add_texture("enchanted", "textures/misc/enchanted_item_glint")

        self.armor_tex1.copy_texture(self.addon)
        self.armor_tex2.copy_texture(self.addon)

        #Geometry for attachables
        self.helmet_attachable.add_geometry("default", "geometry.humanoid.armor.helmet")
        self.chestplate_attachable.add_geometry("default", "geometry.humanoid.armor.chestplate")
        self.leggings_attachable.add_geometry("default", "geometry.humanoid.armor.leggings")
        self.boots_attachable.add_geometry("default", "geometry.humanoid.armor.boots")

        #Scripts for attachables
        self.helmet_attachable.set_parent_setup("variable.helmet_layer_visible = 0.0;")
        self.chestplate_attachable.set_parent_setup("variable.chest_layer_visible = 0.0;")
        self.leggings_attachable.set_parent_setup("variable.leg_layer_visible = 0.0;")
        self.boots_attachable.set_parent_setup("variable.boot_layer_visible = 0.0;")

        #Render Controllers for attachables
        for attachable in [self.helmet_attachable, self.chestplate_attachable, self.leggings_attachable, self.boots_attachable]:
            attachable.add_render_controller("controller.render.armor")

        #Registering attachables
        self.addon.registerAttachable(self.helmet_attachable)
        self.addon.registerAttachable(self.chestplate_attachable)
        self.addon.registerAttachable(self.leggings_attachable)
        self.addon.registerAttachable(self.boots_attachable)