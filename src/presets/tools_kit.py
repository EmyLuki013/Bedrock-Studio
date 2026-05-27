import addon_api.addon_api as api

class ToolsKit:
    def __init__(self, addon: api.Addon, name: str, identifier: str, texturesFolder: str, formatVersion: api.FormatVersion):
        self.addon = addon
        self.name = name
        self.identifier = identifier
        self.texturesFolder = texturesFolder
        self.formatVersion = formatVersion
        self.destroySpeed = 1
        self.durability = 0
        self.damage = 0

        #TOOLS
        self.axe = api.Item(f"{identifier}_axe", f"{name} Axe", self.formatVersion)
        self.hoe = api.Item(f"{identifier}_hoe", f"{name} Hoe", self.formatVersion)
        self.pickaxe = api.Item(f"{identifier}_pickaxe", f"{name} Pickaxe", self.formatVersion)
        self.shovel = api.Item(f"{identifier}_shovel", f"{name} Shovel", self.formatVersion)

        self.axe.set_subfolder(f"tools/{identifier}")
        self.hoe.set_subfolder(f"tools/{identifier}")
        self.pickaxe.set_subfolder(f"tools/{identifier}")
        self.shovel.set_subfolder(f"tools/{identifier}")

        #TEXTURES
        self.axe_texture = api.ItemTexture(f"{addon.namespace}:{identifier}_axe")
        self.hoe_texture = api.ItemTexture(f"{addon.namespace}:{identifier}_hoe")
        self.pickaxe_texture = api.ItemTexture(f"{addon.namespace}:{identifier}_pickaxe")
        self.shovel_texture = api.ItemTexture(f"{addon.namespace}:{identifier}_shovel")

        #SETTING TEXTURES
        self.axe_texture.add_texture_with_dest(f"{texturesFolder}/{identifier}_axe.png", f"textures/items/tools/{identifier}/")
        self.hoe_texture.add_texture_with_dest(f"{texturesFolder}/{identifier}_hoe.png", f"textures/items/tools/{identifier}/")
        self.pickaxe_texture.add_texture_with_dest(f"{texturesFolder}/{identifier}_pickaxe.png", f"textures/items/tools/{identifier}/")
        self.shovel_texture.add_texture_with_dest(f"{texturesFolder}/{identifier}_shovel.png", f"textures/items/tools/{identifier}/")

        self.axe.add_texture(self.axe_texture)
        self.hoe.add_texture(self.hoe_texture)
        self.pickaxe.add_texture(self.pickaxe_texture)
        self.shovel.add_texture(self.shovel_texture)

        #MENU CATEGORY
        self.axe.description.add_menu_category(api.MenuCategory.Equipment, api.GroupCategory.Axe)
        self.hoe.description.add_menu_category(api.MenuCategory.Equipment, api.GroupCategory.Hoe)
        self.pickaxe.description.add_menu_category(api.MenuCategory.Equipment, api.GroupCategory.Pickaxe)
        self.shovel.description.add_menu_category(api.MenuCategory.Equipment, api.GroupCategory.Shovel)

    def set_durability(self, durability: int):
        self.durability = durability
        self.axe.add_component(api.DurabilityComponent(durability, None, None))
        self.hoe.add_component(api.DurabilityComponent(durability, None, None))
        self.pickaxe.add_component(api.DurabilityComponent(durability, None, None))
        self.shovel.add_component(api.DurabilityComponent(durability, None, None))

    def set_damage_values(self, axe_damage: int, hoe_damage: int, pickaxe_damage: int, shovel_damage: int):
        self.damage = axe_damage
        self.axe.add_component(api.DamageComponent(axe_damage))
        self.hoe.add_component(api.DamageComponent(hoe_damage))
        self.pickaxe.add_component(api.DamageComponent(pickaxe_damage))
        self.shovel.add_component(api.DamageComponent(shovel_damage))

    def set_destroy_speed(self, destroySpeed: float):
        self.destroySpeed = destroySpeed

    def add_custom_durability_component(self, componentIdentifier: str):
        self.axe.add_custom_component(componentIdentifier, {})
        self.hoe.add_custom_component(componentIdentifier, {})
        self.pickaxe.add_custom_component(componentIdentifier, {})
        self.shovel.add_custom_component(componentIdentifier, {})

    def createRecipes(self):
        axe_recipe = api.RecipeShaped(f"{self.identifier}_helmet", self.formatVersion)
        hoe_recipe = api.RecipeShaped(f"{self.identifier}_chestplate", self.formatVersion)
        pickaxe_recipe = api.RecipeShaped(f"{self.identifier}_leggings", self.formatVersion)
        shovel_recipe = api.RecipeShaped(f"{self.identifier}_boots", self.formatVersion)

        #Axe
        axe_recipe.add_tag(api.RecipeTag.CraftingTable)
        axe_recipe.set_subfolder(f"crafting_table/tools/{self.identifier}")
        axe_recipe.add_key("A", f"{self.addon.namespace}:{self.identifier}")
        axe_recipe.add_key("B", "minecraft:stick")
        axe_recipe.add_result(f"{self.addon.namespace}:{self.identifier}_axe")
        axe_recipe.add_unlock(f"{self.addon.namespace}:{self.identifier}")

        axe_recipe.set_pattern([
            "AA",
			"AB",
			" B"
        ])

        # ======================================================================

        #Hoe
        hoe_recipe.add_tag(api.RecipeTag.CraftingTable)
        hoe_recipe.set_subfolder(f"crafting_table/tools/{self.identifier}")
        hoe_recipe.add_key("A", f"{self.addon.namespace}:{self.identifier}")
        hoe_recipe.add_key("B", "minecraft:stick")
        hoe_recipe.add_result(f"{self.addon.namespace}:{self.identifier}_hoe")
        hoe_recipe.add_unlock(f"{self.addon.namespace}:{self.identifier}")

        hoe_recipe.set_pattern([
            "AA",
			" B",
			" B"
        ])

         # ======================================================================

        #Pickaxe
        pickaxe_recipe.add_tag(api.RecipeTag.CraftingTable)
        pickaxe_recipe.set_subfolder(f"crafting_table/tools/{self.identifier}")
        pickaxe_recipe.add_key("A", f"{self.addon.namespace}:{self.identifier}")
        pickaxe_recipe.add_key("B", "minecraft:stick")
        pickaxe_recipe.add_result(f"{self.addon.namespace}:{self.identifier}_pickaxe")
        pickaxe_recipe.add_unlock(f"{self.addon.namespace}:{self.identifier}")

        pickaxe_recipe.set_pattern([
            "AAA",
			" B ",
			" B "
        ])

         # ======================================================================

        #Shovel
        shovel_recipe.add_tag(api.RecipeTag.CraftingTable)
        shovel_recipe.set_subfolder(f"crafting_table/tools/{self.identifier}")
        shovel_recipe.add_key("A", f"{self.addon.namespace}:{self.identifier}")
        shovel_recipe.add_key("B", "minecraft:stick")
        shovel_recipe.add_result(f"{self.addon.namespace}:{self.identifier}_shovel")
        shovel_recipe.add_unlock(f"{self.addon.namespace}:{self.identifier}")

        shovel_recipe.set_pattern([
            "A",
			"B",
			"B"
        ])

         # ======================================================================

        self.addon.registerRecipe(axe_recipe)
        self.addon.registerRecipe(hoe_recipe)
        self.addon.registerRecipe(pickaxe_recipe)
        self.addon.registerRecipe(shovel_recipe)

    def createKit(self):
        #COMMON COMPONENTS
        stack_size = api.MaxStackSizeComponent(1)
        hand_equipped = api.HandEquippedComponent(True)
        
        axe_digger = api.DiggerComponent()
        axe_digger.add_destroy_speed({"tags": "query.any_tag('wood', 'pumpkin', 'plant', 'log', 'minecraft:is_axe_item_destructible')"}, self.destroySpeed)
        axe_digger.add_destroy_speed("minecraft:chest", self.destroySpeed)
        axe_digger.add_destroy_speed("minecraft:melon_block", self.destroySpeed)

        hoe_digger = api.DiggerComponent()
        hoe_digger.add_destroy_speed({"tags": "query.any_tag('minecraft:is_hoe_item_destructible')"}, self.destroySpeed)

        pickaxe_digger = api.DiggerComponent()
        pickaxe_digger.add_destroy_speed({"tags": "query.any_tag('stone', 'metal', 'minecraft:is_pickaxe_item_destructible')"}, self.destroySpeed)
        pickaxe_digger.add_destroy_speed("minecraft:ice", self.destroySpeed)
        pickaxe_digger.add_destroy_speed("minecraft:sandstone", self.destroySpeed)
        pickaxe_digger.add_destroy_speed("minecraft:trial_spawner", self.destroySpeed)

        shovel_digger = api.DiggerComponent()
        shovel_digger.add_destroy_speed({"tags": "query.any_tag('dirt', 'sand', 'gravel', 'grass', 'snow', 'minecraft:is_shovel_item_destructible')"}, self.destroySpeed)

        for tool in [self.axe, self.hoe, self.pickaxe, self.shovel]:
            repairable = api.RepairableComponent()
            repairable.add_repair_item([f"{self.addon.namespace}:{self.identifier}"], "query.max_durability*0.25")
            repairable.add_repair_item([f"{self.addon.namespace}:{self.identifier}_{tool.identifier.split('_')[-1]}"], "context.other->query.remaining_durability+0.12*context.other->query.max_durability")
            tool.add_component(repairable)

        #AXE
        self.axe.add_component(stack_size)
        self.axe.add_component(hand_equipped)
        self.axe.add_component(axe_digger)
        self.axe.add_component(api.EnchantableComponent(14, api.EnchantableSlots.Axe))
        self.axe.add_component(api.TagsComponent(["minecraft:is_axe"]))

        #Hoe
        self.hoe.add_component(stack_size)
        self.hoe.add_component(hand_equipped)
        self.hoe.add_component(hoe_digger)
        self.hoe.add_component(api.EnchantableComponent(14, api.EnchantableSlots.Hoe))
        self.hoe.add_component(api.TagsComponent(["minecraft:is_hoe"]))

        #Pickaxe
        self.pickaxe.add_component(stack_size)
        self.pickaxe.add_component(hand_equipped)
        self.pickaxe.add_component(pickaxe_digger)
        self.pickaxe.add_component(api.EnchantableComponent(14, api.EnchantableSlots.Pickaxe))
        self.pickaxe.add_component(api.TagsComponent([
                    "minecraft:is_tool",
					"minecraft:is_pickaxe",
					"minecraft:iron_tier",
					"minecraft:gold_tier",
					"minecraft:diamond_tier",
					"minecraft:netherite_tier"
            ]))

        #Shovel
        self.shovel.add_component(stack_size)
        self.shovel.add_component(hand_equipped)
        self.shovel.add_component(shovel_digger)
        self.shovel.add_component(api.EnchantableComponent(14, api.EnchantableSlots.Shovel))
        self.shovel.add_component(api.TagsComponent(["minecraft:is_shovel"]))

        #Registering items
        self.addon.registerItem(self.axe)
        self.addon.registerItem(self.hoe)
        self.addon.registerItem(self.pickaxe)
        self.addon.registerItem(self.shovel)