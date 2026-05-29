import addon_api.addon_api as api

class FoodPreset:
    def __init__(self, addon: api.Addon, name: str, identifier: str, textureFolder: str, formatVersion: api.FormatVersion, nutrition: int, saturation_modifier: float):
        self.addon = addon
        self.identifier = identifier
        self.formatVersion = formatVersion
        self.texturePath = textureFolder
        self.movement_modifier = 0.33
        self.use_duration = 1.6
        self.tags = ["minecraft:is_food"]
        self.can_always_eat = None
        self.using_converts_to = None
        self.nutrition = nutrition
        self.saturation_modifier = saturation_modifier

        #Food
        self.food = api.Item(identifier, name, self.formatVersion)
        self.food.set_subfolder("food")
        self.food.description.add_menu_category(api.MenuCategory.Nature)

        #Texture
        self.texture = api.ItemTexture(f"{addon.namespace}:{identifier}")
        self.texture.add_texture_with_dest(f"{textureFolder}/{identifier}.png", f"textures/items/food/")
        self.food.add_texture(self.texture)

    def createPreset(self):
        self.food.add_component(api.UseAnimationComponent(api.UseAnimation.Eat))
        self.food.add_component(api.TagsComponent(self.tags))
        self.food.add_component(api.UseModifiersComponent(self.movement_modifier, self.use_duration))
        self.food.add_component(api.FoodComponent(
            self.can_always_eat,
            self.nutrition,
            self.saturation_modifier,
            self.using_converts_to
        ))

        self.addon.registerItem(self.food)