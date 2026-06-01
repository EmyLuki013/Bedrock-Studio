import addon_api.addon_api as api

class ConstructionBlockPreset:
    def __init__(self, addon: api.Addon, name: str, identifier: str, textureFolder: str, formatVersion: api.FormatVersion):
        self.addon = addon
        self.identifier = identifier
        self.formatVersion = formatVersion
        self.texturePath = textureFolder
        self.sound = "stone"
        self.tags = ["tag:minecraft:is_pickaxe_item_destructible"]
        self.map_color = "#FFFFFF"
        self.explosion_resistance = 1
        self.mining_time = 1

        self.block = api.Block(identifier, name, self.formatVersion)
        self.block.set_subfolder("construction")
        self.block.description.add_menu_category(api.MenuCategory.Construction)

        self.block_texture = api.TerrainTexture(f"{addon.namespace}:{identifier}")
        self.block_texture.add_texture_with_dest(f"{textureFolder}/{identifier}.png", f"textures/blocks/construction/")
        self.block.add_texture(self.block_texture)

    def createPreset(self):
        if self.tags:
            for tag in self.tags:
                self.block.add_component(api.TagComponent(tag))
        self.block.add_component(api.MapColorComponent(self.map_color))     
        self.block.add_component(api.DestructibleByExplosionComponent(self.explosion_resistance))
        self.block.add_component(api.DestructibleByMiningComponent(self.mining_time))
        self.block.set_sound(self.sound)

        self.addon.registerBlock(self.block)