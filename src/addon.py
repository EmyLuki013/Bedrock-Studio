import addon_api.addon_api as api
import presets.api_presets as preset

twisted = api.Addon("Twisted Dimensions", "../Twisted-Lands-Addon", "twisted")

BLOCKS_FOLDER = "assets/blocks"
ITEMS_FOLDER = "assets/items"
ARMORS_FOLDER = "assets/armors"

# ==== FEATURES ====
ore_feature = api.OreFeature("tigers_eye_ore", api.FormatVersion.v1_20_80)
ore_feature.add_replace_rule("twisted:tigers_eye_ore", "minecraft:stone")
ore_feature.add_replace_rule("twisted:tigers_eye_ore", "minecraft:deepslate")
twisted.registerFeature(ore_feature)

ore_feature_rule = api.FeatureRule(
    "tigers_eye_ore_rule",
    ore_feature,
    api.PlacementPass.UNDERGROUND_PASS,
    7,
    api.FormatVersion.v1_20_80
)
ore_feature_rule.set_subfolder("ores")
ore_feature_rule.add_biome_filter()
ore_feature_rule.set_x_distribution(api.DistributionType.UNIFORM, [0, 16])
ore_feature_rule.set_y_distribution(api.DistributionType.UNIFORM, [0, 16])
ore_feature_rule.set_z_distribution(api.DistributionType.UNIFORM, [0, 16])
twisted.registerFeatureRule(ore_feature_rule)

twisted.build()
