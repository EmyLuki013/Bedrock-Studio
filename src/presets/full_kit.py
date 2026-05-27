from .tools_kit import ToolsKit
from .armor_kit import ArmorKit
import addon_api.addon_api as api

class FullKit:
    def __init__(self, addon: api.Addon, name: str, identifier: str, itemsTexFolder: str, armorTexFolder: str, formatVersion: api.FormatVersion):
        self.addon = addon
        self.identifier = identifier
        self.formatVersion = formatVersion
        self.tools_kit = ToolsKit(addon, name, identifier, itemsTexFolder, formatVersion)
        self.armor_kit = ArmorKit(addon, name, identifier, itemsTexFolder, armorTexFolder, formatVersion)

        #Sword
        self.sword = api.Item(f"{identifier}_sword", f"{name} Sword", self.formatVersion)
        self.sword.set_subfolder("weapons")
        self.sword.description.add_menu_category(api.MenuCategory.Equipment, api.GroupCategory.Sword)

        #Texture
        self.sword_texture = api.ItemTexture(f"{addon.namespace}:{identifier}_sword")
        self.sword_texture.add_texture_with_dest(f"{itemsTexFolder}/{identifier}_sword.png", f"textures/items/weapons/")
        self.sword.add_texture(self.sword_texture)

    def createFullKit(self, createRecipes: bool):
        self.tools_kit.createKit()
        self.armor_kit.createKit()

        #Sword Components
        self.sword.add_component(api.MaxStackSizeComponent(1))
        self.sword.add_component(api.HandEquippedComponent(True))
        self.sword.add_component(api.CanDestroyInCreativeComponent(False))
        self.sword.add_component(api.DurabilityComponent(self.tools_kit.durability, None, None))
        self.sword.add_component(api.DamageComponent(self.tools_kit.damage))
        self.sword.add_component(api.EnchantableComponent(14, api.EnchantableSlots.Sword))

        repairable = api.RepairableComponent()
        repairable.add_repair_item([f"{self.addon.namespace}:{self.identifier}"], "query.max_durability*0.25")
        repairable.add_repair_item([f"{self.addon.namespace}:{self.identifier}_{self.sword.identifier.split('_')[-1]}"], "context.other->query.remaining_durability+0.12*context.other->query.max_durability")
        self.sword.add_component(repairable)

        digger = api.DiggerComponent(True)
        digger.add_destroy_speed("minecraft:web", self.tools_kit.destroySpeed)
        digger.add_destroy_speed("minecraft:bamboo", self.tools_kit.destroySpeed)

        self.sword.add_component(digger)
        self.sword.add_component(api.TagsComponent(["minecraft:is_sword", "minecraft:is_tool"]))

        self.addon.registerItem(self.sword)

        if createRecipes:
            self.tools_kit.createRecipes()
            self.armor_kit.createRecipes()

            sword_recipe = api.RecipeShaped(f"{self.identifier}_sword", self.formatVersion)
            sword_recipe.add_tag(api.RecipeTag.CraftingTable)
            sword_recipe.set_subfolder("crafting_table/weapons")
            sword_recipe.add_key("A", f"{self.addon.namespace}:{self.identifier}")
            sword_recipe.add_key("B", "minecraft:stick")
            sword_recipe.add_result(f"{self.addon.namespace}:{self.identifier}_sword")
            sword_recipe.add_unlock(f"{self.addon.namespace}:{self.identifier}")

            sword_recipe.set_pattern([
                "A",
                "A",
                "B"
            ])

            self.addon.registerRecipe(sword_recipe)