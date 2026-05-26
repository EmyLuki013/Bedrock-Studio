import addon_api.addon_api as api

twisted = api.Addon("Twisted Dimensions", "..", "twisted")

# === RECIPES ===

recipe = api.RecipeShapeless("twisted_apple", api.FormatVersion.v1_20_80)
recipe.add_ingredient("minecraft:apple")
recipe.add_ingredient("minecraft:apple")
recipe.add_result("twisted:twisted_apple")
recipe.add_unlock("minecraft:apple")

recipe2 = api.RecipeShaped("twisted_apple_shaped", api.FormatVersion.v1_20_80)
recipe2.add_result("twisted:twisted_apple")
recipe2.add_unlock("minecraft:apple")
recipe2.add_key("X", "minecraft:apple")
recipe2.set_pattern([
    "XXX",
    "XXX",
    "XXX"
])

# ===============

twisted.registerRecipe(recipe)
twisted.registerRecipe(recipe2)

twisted.build()
