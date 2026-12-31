import addon_api.addon_api as api

class OrePreset:
    def __init__(self, addon: api.Addon, name: str, identifier: str, textureFolder: str, formatVersion: api.FormatVersion, count: int=8, iterations: int=10):
        self.addon = addon
        self.identifier = identifier
        self.formatVersion = formatVersion
        self.texturePath = textureFolder
        self.sound = "stone"
        self.tags = ["tag:minecraft:is_pickaxe_item_destructible", "tag:stone"]
        self.map_color = "#C9C9C9"
        self.explosion_resistance = 15
        self.mining_time = 4
        self.hasLoot = False

        #BLOCK
        self.block = api.Block(identifier, name, self.formatVersion)
        self.block.set_subfolder("ores")
        self.block.description.add_menu_category(api.MenuCategory.Nature, api.GroupCategory.Ore)

        #TEXTURE
        self.block_texture = api.TerrainTexture(f"{addon.namespace}:{identifier}")
        self.block_texture.add_texture_with_dest(f"{textureFolder}/{identifier}.png", f"textures/blocks/ores/")
        self.block.add_texture(self.block_texture)

        #RECIPE
        self.crafting_subfolder = "furnace/ores"
        self.craftingTags = [api.RecipeTag.Furnace, api.RecipeTag.BlastFurnace]

        #FEATURE
        self.feature = api.OreFeature(identifier, formatVersion, count)
        self.feature.add_replace_rule(f"{addon.namespace}:{identifier}", "minecraft:stone")
        self.feature.add_replace_rule(f"{addon.namespace}:{identifier}", "minecraft:deepslate")

        #FEATURE RULE
        self.feature_rule = api.FeatureRule(
            identifier,
            self.feature,
            api.PlacementPass.UNDERGROUND_PASS,
            iterations,
            formatVersion
        )
        self.feature_rule.add_biome_filter()
        self.feature_rule.set_x_distribution(api.DistributionType.UNIFORM)
        self.feature_rule.set_y_distribution(api.DistributionType.UNIFORM)
        self.feature_rule.set_z_distribution(api.DistributionType.UNIFORM)

    def createRecipe(self, materialItem: str):
        self.recipe = api.RecipeFurnace(
                    self.identifier,
                    self.formatVersion,
                    f"{self.addon.namespace}:{self.identifier}",
                    materialItem
                )
        for tag in self.craftingTags:
            self.recipe.add_tag(tag)

        self.recipe.set_subfolder(self.crafting_subfolder)
        self.addon.registerRecipe(self.recipe)

    def createLootTable(self, materialItem: str):
        self.hasLoot = True
        self.loot = api.LootTable(self.identifier)
        self.loot.set_subfolder("blocks/ores")

        # ==== POOL 1 ====
        self.pool = api.Pool()

        self.entry = api.Entry(api.EntryType.Item, materialItem, None)
        self.condition = api.Condition(api.ConditionType.MatchTool, {"minecraft:match_tool_filter_all": [
						"minecraft:is_tool",
						"minecraft:is_pickaxe"
					],
					"minecraft:match_tool_filter_any": [
						"minecraft:iron_tier",
						"minecraft:gold_tier",
						"minecraft:diamond_tier",
						"minecraft:netherite_tier"
					],
					"count": 1})
        
        self.pool.add_condition(self.condition)
        self.pool.add_entry(self.entry)
        self.loot.add_pool(self.pool)
        #===================================

        # ==== POOL 2 ====
        self.pool2 = api.Pool()

        self.entry2 = api.Entry(api.EntryType.Item, materialItem, None)
        self.condition2 = api.Condition(api.ConditionType.MatchTool, {"enchantments": [
						{
							"fortune": {
								"levels": {
									"range_min": 1,
									"range_max": 3
								}
							}
						}
					],
					"count": 1})
        
        self.pool2.add_condition(self.condition2)

        self.function = api.Function2(api.FunctionType.SetCount, {"count": {
								"min": 1,
								"max": 3
							}})
        self.entry2.add_function(self.function)

        self.pool2.add_entry(self.entry2)
        self.loot.add_pool(self.pool2)
        #===================================

        self.addon.registerLootTable(self.loot)

    def createPreset(self):
        if self.tags:
            for tag in self.tags:
                self.block.add_component(api.TagComponent(tag))
        self.block.add_component(api.MapColorComponent(self.map_color))     
        self.block.add_component(api.DestructibleByExplosionComponent(self.explosion_resistance))
        self.block.add_component(api.DestructibleByMiningComponent(self.mining_time))
        if self.hasLoot:
            self.block.add_component(api.LootComponent(f"loot_tables/blocks/ores/{self.identifier}.json"))
        self.block.set_sound(self.sound)

        self.addon.registerBlock(self.block)
        self.addon.registerFeature(self.feature)
        self.addon.registerFeatureRule(self.feature_rule)