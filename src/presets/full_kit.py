from .tools_kit import ToolsKit
from .armor_kit import ArmorKit
from .sword_preset import SwordPreset
import addon_api.addon_api as api

class FullKit:
    def __init__(self, addon: api.Addon, name: str, identifier: str, itemsTexFolder: str, armorTexFolder: str, formatVersion: api.FormatVersion):
        self.addon = addon
        self.identifier = identifier
        self.formatVersion = formatVersion
        self.tools_kit = ToolsKit(addon, name, identifier, itemsTexFolder, formatVersion)
        self.armor_kit = ArmorKit(addon, name, identifier, itemsTexFolder, armorTexFolder, formatVersion)

        #Sword
        self.sword = SwordPreset(
            addon,
            name,
            identifier,
            itemsTexFolder,
            formatVersion,
            self.tools_kit.destroySpeed,
            self.tools_kit.durability,
            self.tools_kit.damage
        )

    def createFullKit(self, createRecipes: bool):
        self.tools_kit.createKit()
        self.armor_kit.createKit()
        self.sword.createPreset()

        if createRecipes:
            self.tools_kit.createRecipes()
            self.armor_kit.createRecipes()
            self.sword.createRecipe()