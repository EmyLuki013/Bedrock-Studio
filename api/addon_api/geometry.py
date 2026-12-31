from pathlib import Path
import shutil
import json

from .definitions import Description, FormatVersion

class Cube:
    def __init__(self):
        self.origin = []
        self.size = []
        self.pivot = []
        self.rotation = []
        self.uv = []

    def set_origin(self, x=0, y=0, z=0):
        self.origin = [x, y, z]

    def set_size(self, x=0, y=0, z=0):
        self.size = [x, y, z]

    def set_pivot(self, x=0, y=0, z=0):
        self.pivot = [x, y, z]

    def set_rotation(self, x=0, y=0, z=0):
        self.rotation = [x, y, z]
    
    def set_uv(self, x=0, y=0):
        self.uv = [x, y]

    def get_obj(self):
        obj = {}

        if self.origin:
            obj["origin"] = self.origin
        if self.size:
            obj["size"] = self.size
        if self.pivot:
            obj["pivot"] = self.pivot
        if self.rotation:
            obj["rotation"] = self.rotation
        if self.uv:
            obj["uv"] = self.uv

        return obj

class Bone:
    def __init__(self, name: str, parent=None):
        self.name = name
        self.parent = parent
        self.pivot = [0, 0, 0]
        self.rotation = []
        self.size = []
        self.cubes = []
    
    def set_pivot(self, x=0, y=0, z=0):
        self.pivot = [x, y, z]

    def set_rotation(self, x=0, y=0, z=0):
        self.rotation = [x, y, z]
    
    def set_size(self, x=0, y=0, z=0):
        self.size = [x, y, z]

    def add_cube(self, cube: Cube):
        self.cubes.append(cube.get_obj())

    def get_obj(self):
        obj = {
            "name": self.name,
        }

        if self.parent:
            obj["parent"] = self.parent.name
        if self.pivot:
            obj["pivot"] = self.pivot
        if self.rotation:
            obj["rotation"] = self.rotation
        if self.size:
            obj["size"] = self.size
        if self.cubes:
            obj["cubes"] = self.cubes

        return obj

class BlockGeometry:
    def __init__(self, identifier: str, geometry_file: str, fromPath: str):
        self.identifier = identifier
        self.fromPath = fromPath
        self.geometry_file = geometry_file
        self.path = "/models/blocks/"

    def copy_texture(self, addon):
        fromFile = Path(self.fromPath + self.geometry_file)
        destPath = Path(addon.rp_path + "/" + self.path)
        if fromFile.is_file():
            destPath.mkdir(parents=True, exist_ok=True)
            shutil.copy(fromFile, destPath)
            print(f"Geometry de bloco copiada de {fromFile} para {destPath}")
        else:
            print(f"Erro: O arquivo de geometria de bloco '{fromFile}' não existe.")

class EntityGeometry:
    def __init__(self, identifier: str, geometry_file: str, fromPath: str):
        self.identifier = identifier
        self.fromPath = fromPath
        self.geometry_file = geometry_file
        self.path = "/models/entity/"

    def copy_texture(self, addon):
        fromFile = Path(self.fromPath + self.geometry_file)
        destPath = Path(addon.rp_path + "/" + self.path)
        if fromFile.is_file():
            destPath.mkdir(parents=True, exist_ok=True)
            shutil.copy(fromFile, destPath)
            print(f"Geometry de entidade copiada de {fromFile} para {destPath}")
        else:
            print(f"Erro: O arquivo de geometria de entidade '{fromFile}' não existe.")

class Geometry:
    def __init__(self, identifier: str, formatVersion: FormatVersion, texWidth=16, texHeight=16):
        self.identifier = identifier
        self.format_version = formatVersion
        self.description = Description(identifier)
        self.path = "/models/"
        self.texture_width = texWidth
        self.texture_height = texHeight
        self.visible_bounds_width = 0
        self.visible_bounds_height = 0
        self.visible_bounds_offset = []
        self.bones = []

    def add_bone(self, bone: Bone):
        self.bones.append(bone)

    def set_description(self, texWidth=16, texHeight=16, visible_bounds_width=0, visible_bounds_height=0, visible_bounds_offset: list=[]):
        if texWidth:
            self.texture_width = texWidth
        if texHeight:
            self.texture_height = texHeight
        if visible_bounds_width:
            self.visible_bounds_width = visible_bounds_width
        if visible_bounds_height:
            self.visible_bounds_height = visible_bounds_height
        if len(visible_bounds_offset) == 3:
            self.visible_bounds_offset = visible_bounds_offset

    def build(self, addon):
        namespace = "geometry." + self.identifier
        self.description._identifier = namespace

        print(f"Compilando geometry: {namespace}")

        # ==== DESCRIPTION ==== #
        geometry = {
            "description": self.description.get_obj(),
            "bones": []
        }

        geometry["description"]["texture_width"] = self.texture_width
        geometry["description"]["texture_height"] = self.texture_height

        if self.visible_bounds_width:
            geometry["description"]["visible_bounds_width"] = self.visible_bounds_width
        if self.visible_bounds_height:
            geometry["description"]["visible_bounds_height"] = self.visible_bounds_height
        if self.visible_bounds_offset:
            geometry["description"]["visible_bounds_offset"] = self.visible_bounds_offset

        # ===================== #

        # ==== BONES ==== #
        if len(self.bones) >= 1:
            for bone in self.bones:
                print(f"Compilando Bones: {bone.name}")
                geometry["bones"].append(bone.get_obj())

        # ===================== #

        geometryObj = {
            "format_version": self.format_version.value,
            "minecraft:geometry": [geometry]
        }

        geometry_path = Path(addon.rp_path + self.path)
        geometry_path.mkdir(parents=True, exist_ok=True)
        with open(geometry_path / f'{self.identifier}.geo.json', 'w') as file:
            json.dump(geometryObj, file, indent=2)
            print(f"Geometry salvo em: {geometry_path / f'{self.identifier}.geo.json'}")