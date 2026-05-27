import addon_api.addon_api as api

class SwordPreset:
    def __init__(self, addon: api.Addon, name: str, identifier: str, textureFolder: str, formatVersion: api.FormatVersion, destroySpeed: int, durability: int, damage: int):
        self.addon = addon
        self.identifier = identifier
        self.formatVersion = formatVersion
        self.texturePath = textureFolder
        self.destroySpeed = destroySpeed
        self.durability = durability
        self.damage = damage
        self.stickItem = "minecraft:stick"
        self.materialItem = f"{self.addon.namespace}:{self.identifier}"
        self.craftingTags = [api.RecipeTag.CraftingTable]

        self.sword = api.Item(f"{identifier}_sword", f"{name} Sword", self.formatVersion)
        self.sword.set_subfolder("weapons")
        self.sword.description.add_menu_category(api.MenuCategory.Equipment, api.GroupCategory.Sword)

        #Texture
        self.sword_texture = api.ItemTexture(f"{addon.namespace}:{identifier}_sword")
        self.sword_texture.add_texture_with_dest(f"{textureFolder}/{identifier}_sword.png", f"textures/items/weapons/")
        self.sword.add_texture(self.sword_texture)

    def createRecipe(self):
        sword_recipe = api.RecipeShaped(f"{self.identifier}_sword", self.formatVersion)
        for tag in self.craftingTags:
            sword_recipe.add_tag(tag)
        sword_recipe.set_subfolder("crafting_table/weapons")
        sword_recipe.add_key("A", self.materialItem)
        sword_recipe.add_key("B", self.stickItem)
        sword_recipe.add_result(f"{self.addon.namespace}:{self.identifier}_sword")
        sword_recipe.add_unlock(self.materialItem)

        sword_recipe.set_pattern([
            "A",
            "A",
            "B"
        ])

        self.addon.registerRecipe(sword_recipe)

    def createPreset(self):
        self.sword.add_component(api.MaxStackSizeComponent(1))
        self.sword.add_component(api.HandEquippedComponent(True))
        self.sword.add_component(api.CanDestroyInCreativeComponent(False))
        self.sword.add_component(api.DurabilityComponent(self.durability, None, None))
        self.sword.add_component(api.DamageComponent(self.damage))
        self.sword.add_component(api.EnchantableComponent(14, api.EnchantableSlots.Sword))

        repairable = api.RepairableComponent()
        repairable.add_repair_item([self.materialItem], "query.max_durability*0.25")
        repairable.add_repair_item([f"{self.addon.namespace}:{self.identifier}_{self.sword.identifier.split('_')[-1]}"], "context.other->query.remaining_durability+0.12*context.other->query.max_durability")
        self.sword.add_component(repairable)

        digger = api.DiggerComponent(True)
        digger.add_destroy_speed("minecraft:web", self.destroySpeed)
        digger.add_destroy_speed("minecraft:bamboo", self.destroySpeed)

        self.sword.add_component(digger)
        self.sword.add_component(api.TagsComponent(["minecraft:is_sword", "minecraft:is_tool"]))

        self.addon.registerItem(self.sword)