from pathlib import Path
import shutil
import json

from .definitions import FormatVersion

class RenderController:
    def __init__(self, name: str, default_geometry: str="Geometry.default", default_material: str="Material.default", default_texture: str="Texture.default"):
        self.name = name
        self.default_geometry = default_geometry
        self.default_material = default_material
        self.default_texture = default_texture
        self.textures = []
        self.materials = []
        self.texture_arrays = {}
        self.geometry_arrays = {}

        self.textures.append(self.default_texture)
        self.materials.append({"*": self.default_material})

    def add_texture_array(self, name: str, array: list):
        self.texture_arrays[f"array.{name}"] = array

    def add_geometry_array(self, name: str, array: list):
        self.geometry_arrays[f"array.{name}"] = array

    def add_texture(self, texture: str):
        self.textures.append(texture)

    def add_material(self, name: str, material: str):
        self.materials.append({name: material})

    def get_obj(self):
        obj = {}

        if self.texture_arrays or self.geometry_arrays:
            obj["arrays"] = {}

        if self.texture_arrays:
            obj["arrays"]["textures"] = self.texture_arrays

        if self.geometry_arrays:
            obj["arrays"]["geometries"] = self.geometry_arrays

        if self.default_geometry:
            obj["geometry"] = self.default_geometry
        if self.default_material:
            obj["materials"] = self.materials
        if self.default_texture:
            obj["textures"] = self.textures

        return obj

class RenderControllers:
    def __init__(self, identifier: str, formatVersion: FormatVersion):
        self.identifier = identifier
        self.format_version = formatVersion
        self.path = "/render_controllers/"
        self.render_controllers = {}

    def set_subfolder(self, subfolder: str):
        self.path = f"/render_controllers/{subfolder}/"
    
    def add_render_controller(self, render_controller: RenderController):
        self.render_controllers[f"controller.render.{render_controller.name}"] = render_controller.get_obj()

    def build(self, addon):
        namespace = addon.namespace + ":" + self.identifier

        print(f"Compilando render_controller: {namespace}")

        render_controllers_Obj = {
            "format_version": self.format_version.value,
            "render_controllers": self.render_controllers
        }

        render_controllers_path = Path(addon.rp_path + self.path)
        render_controllers_path.mkdir(parents=True, exist_ok=True)
        with open(render_controllers_path / f'{self.identifier}.json', 'w') as file:
            json.dump(render_controllers_Obj, file, indent=2)
            print(f"Render Controller salvo em: {render_controllers_path / f'{self.identifier}.json'}")