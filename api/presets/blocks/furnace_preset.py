import addon_api.addon_api as api

class FurnacePreset:
    def __init__(self, addon: api.Addon, name: str, identifier: str, textureFolder: str, formatVersion: api.FormatVersion):
        self.addon = addon
        self.identifier = identifier
        self.formatVersion = formatVersion
        self.texturePath = textureFolder
        self.sound = "stone"
        self.tags = ["tag:minecraft:is_pickaxe_item_destructible"]
        self.map_color = "#FFFFFF"
        self.explosion_resistance = 3.5
        self.mining_time = 3.5

        # ==== BLOCK ====
        self.block = api.Block(identifier, name, self.formatVersion)
        self.block.description.add_menu_category(api.MenuCategory.Items)

        # ==== TEXTURES ====
        self.texture_front_on = api.TerrainTexture(f"{addon.namespace}:{identifier}_front_on")
        self.texture_front_off = api.TerrainTexture(f"{addon.namespace}:{identifier}_front_off")
        self.texture_side = api.TerrainTexture(f"{addon.namespace}:{identifier}_side")
        self.texture_top = api.TerrainTexture(f"{addon.namespace}:{identifier}_top")
        self.texture_bottom = api.TerrainTexture(f"{addon.namespace}:{identifier}_bottom")

        self.texture_front_on.add_texture_with_dest(f"{textureFolder}/{identifier}_front_on.png", f"textures/blocks/{identifier}/")
        self.texture_front_off.add_texture_with_dest(f"{textureFolder}/{identifier}_front_off.png", f"textures/blocks/{identifier}/")
        self.texture_side.add_texture_with_dest(f"{textureFolder}/{identifier}_side.png", f"textures/blocks/{identifier}/")
        self.texture_top.add_texture_with_dest(f"{textureFolder}/{identifier}_top.png", f"textures/blocks/{identifier}/")
        self.texture_bottom.add_texture_with_dest(f"{textureFolder}/{identifier}_bottom.png", f"textures/blocks/{identifier}/")

        # ==== LOOT TABLE ====
        self.loot = api.LootTable(self.identifier)
        self.loot.set_subfolder("blocks")

        self.pool = api.Pool()

        self.entry = api.Entry(api.EntryType.Item, identifier, None)
        self.condition = api.Condition(api.ConditionType.MatchTool, {"count": 1})
        self.entry.add_condition(self.condition)
        self.pool.add_entry(self.entry)

        self.loot.add_pool(self.pool)

        # ==== RECIPE ====
        self.recipe = api.RecipeShaped(self.identifier, self.formatVersion)
        self.crafting_subfolder = "crafting_table"
        self.craftingTags = [api.RecipeTag.CraftingTable]
        self.recipe_pattern = [
            "###", 
            "# #", 
            "###"
        ]

    def createRecipe(self, materialItem: str):
        for tag in self.craftingTags:
            self.recipe.add_tag(tag)

        self.recipe.set_subfolder(self.crafting_subfolder)
        self.recipe.add_key("#", materialItem)
        self.recipe.add_result(f"{self.addon.namespace}:{self.identifier}")
        self.recipe.add_unlock(materialItem)
        self.recipe.set_pattern(self.recipe_pattern)

        self.addon.registerRecipe(self.recipe)

    def createPreset(self):
        # ==== COMPONENTS ====
        if self.tags:
            for tag in self.tags:
                self.block.add_component(api.TagComponent(tag))

        self.block.add_component(api.GeometryComponent("minecraft:geometry.full_block"))
        self.block.add_component(api.LootComponent(f"loot_tables/blocks/{self.identifier}.json"))
        self.block.add_component(api.MapColorComponent(self.map_color))     
        self.block.add_component(api.DestructibleByExplosionComponent(self.explosion_resistance))
        self.block.add_component(api.DestructibleByMiningComponent(self.mining_time))
        self.block.set_sound(self.sound)

        # ==== MATERIAL AND TEXTURES ====
        self.texture_front_on.build(self.addon)
        self.texture_front_off.build(self.addon)
        self.texture_side.build(self.addon)
        self.texture_top.build(self.addon)
        self.texture_bottom.build(self.addon)

        material_front_on = api.Material(None, None, api.RenderMethod.Opaque, self.texture_front_on.identifier)
        material_front_off = api.Material(None, None, api.RenderMethod.Opaque, self.texture_front_off.identifier)
        material_side = api.Material(True, True, api.RenderMethod.Opaque, self.texture_side.identifier)
        material_top = api.Material(None, None, api.RenderMethod.Opaque, self.texture_top.identifier)
        material_bottom = api.Material(None, None, api.RenderMethod.Opaque, self.texture_bottom.identifier)

        self.block.add_component(api.MaterialInstancesComponent(
            all=material_side,
            south=material_front_off,
            up=material_top,
            down=material_bottom
        ))

        self.addon.registerBlock(self.block)
        self.addon.registerLootTable(self.loot)