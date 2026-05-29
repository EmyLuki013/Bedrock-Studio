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
    
class FoodMeatPreset:
    def __init__(self, addon: api.Addon, name: str, identifier: str, textureFolder: str, formatVersion: api.FormatVersion, raw_nutrition: int, raw_saturation: float, cooked_nutrition: int, cooked_saturation: float):
        self.addon = addon
        self.identifier = identifier
        self.formatVersion = formatVersion
        self.texturePath = textureFolder
        self.cooked_nutrition = raw_nutrition
        self.cooked_saturation = cooked_saturation
        self.raw_nutrition = raw_nutrition
        self.raw_saturation = raw_saturation

        #FOODS
        self.raw_meat = FoodPreset(addon, f"raw_{name}", f"raw_{identifier}", textureFolder, formatVersion, raw_nutrition, raw_saturation)
        self.cooked_meat = FoodPreset(addon, f"cooked_{name}", f"cooked_{identifier}", textureFolder, formatVersion, cooked_nutrition, cooked_saturation)

    def createCookingRecipe(self):
        input = f"{self.addon.namespace}:raw_{self.identifier}"
        output = f"{self.addon.namespace}:cooked_{self.identifier}"

        recipe = api.RecipeFurnace(f"cooked_{self.identifier}", self.formatVersion, input, output)
        recipe.set_subfolder("furnace/cooked")
        recipe.add_tag(api.RecipeTag.Furnace)
        recipe.add_tag(api.RecipeTag.Smoker)
        recipe.add_tag(api.RecipeTag.Campfire)

        self.addon.registerRecipe(recipe)

    def createPresets(self):
        self.raw_meat.createPreset()
        self.cooked_meat.createPreset()