from pathlib import Path
import shutil
import json

class Texture:
    def __init__(self, fromPath: str, toPath: str, identifier: str, default_folder: str):
        self.fromPath = fromPath
        self.toPath = toPath
        self.identifier = identifier
        self.default_folder = default_folder
        self.copy_to_bp = False

    def add_texture_from_path(self, texturePath: str):
        self.fromPath = texturePath
        self.toPath = self.default_folder
    
    def add_texture_with_dest(self, fromPath: str, toPath: str):
        self.fromPath = fromPath
        self.toPath = toPath

    def copy_texture(self, addon):
        fromFile = Path(self.fromPath)
        if self.copy_to_bp:
            destPath = Path(addon.bp_path + "/" + self.toPath)
        else:
            destPath = Path(addon.rp_path + "/" + self.toPath)

        if fromFile.is_file():
            destPath.mkdir(parents=True, exist_ok=True)
            shutil.copy(fromFile, destPath)
            print(f"Textura copiada de {fromFile} para {destPath}")
        else:
            print(f"Erro: O arquivo de textura '{fromFile}' não existe.")

class ItemTexture(Texture):
    def __init__(self, identifier: str):
        self.identifier = identifier
        super().__init__(None, None, identifier, "textures/items/")

    def build(self, addon):
        self.copy_texture(addon)

        texture_object = {
            "textures": self.toPath + self.fromPath.split("/")[-1].replace(".png", "")
        }

        item_texture = Path(addon.rp_path + "/textures/item_texture.json")
        if item_texture.exists():
            with open(item_texture, 'r', encoding='utf-8') as f:
                data = json.load(f)
                data["texture_data"][self.identifier] = texture_object
        else:
            data = {}
            data["resource_pack_name"] = addon.addonName
            data["texture_name"] = "atlas.items"

            texture_data = {}
            texture_data[self.identifier] = texture_object
            data["texture_data"] = texture_data
        
        with open(item_texture, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

class TerrainTexture(Texture):
    def __init__(self, identifier: str):
        super().__init__(None, None, identifier, "textures/blocks/")
    
    def build(self, addon):
        self.copy_texture(addon)

        texture_object = {
            "textures": self.toPath + self.fromPath.split("/")[-1].replace(".png", "")
        }

        terrain_texture = Path(addon.rp_path + "/textures/terrain_texture.json")
        if terrain_texture.exists():
            with open(terrain_texture, 'r', encoding='utf-8') as f:
                data = json.load(f)
                data["texture_data"][self.identifier] = texture_object
        else:
            data = {}
            data["num_mip_levels"] = 4
            data["padding"] = 8
            data["resource_pack_name"] = addon.addonName
            data["texture_name"] = "atlas.terrain"

            texture_data = {}
            texture_data[self.identifier] = texture_object
            data["texture_data"] = texture_data
        
        with open(terrain_texture, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)