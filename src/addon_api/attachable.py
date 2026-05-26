from pathlib import Path
import json

from .definitions import Description, FormatVersion

class Attachable:
    def __init__(self, identifier: str, formatVersion: FormatVersion):
        self.identifier = identifier
        self.format_version = formatVersion
        self.description = Description(identifier)
        self.texture = None
        self.path = "/attachables/"
        self.materials = {}
        self.textures = {}
        self.geometry = {}
        self.animations = {}
        self.render_controllers = []
        self.pre_animations = []
        self.animates = []
        self.parent_setup = None

    def add_texture(self, name: str, texture: str):
        self.textures[name] = texture

    def add_material(self, name: str, material: str):
        self.materials[name] = material

    def add_geometry(self, name: str, geometry: str):
        self.geometry[name] = geometry
    
    def add_animation(self, name: str, animation: str):
        self.animations[name] = animation
    
    def add_render_controller(self, controller: str):
        self.render_controllers.append(controller)

    #SCRIPTS
    def add_pre_animation(self, pre_animation: str):
        self.pre_animations.append(pre_animation)

    def add_animate_with_molang(self, name: str, molang: str):
        animateObj = {}
        animateObj[name] = molang
        self.animates.append(animateObj)
    
    def add_animate(self, name: str):
        self.animates.append(name)
    
    def set_parent_setup(self, parent_setup: str):
        self.parent_setup = parent_setup
    
    # === #

    def set_subfolder(self, subfolder: str):
        self.path = f"/attachables/{subfolder}/"
    
    def build(self, addon):
        namespace = addon.namespace + ":" + self.identifier
        self.description._identifier = namespace

        print(f"Compilando attachable: {namespace}")

        attachable = {
            "description": self.description.get_obj()
        }

        if self.materials:
            attachable["description"]["materials"] = self.materials

        if self.textures:
            attachable["description"]["textures"] = self.textures

        if self.geometry:
            attachable["description"]["geometry"] = self.geometry
        
        if self.animations:
            attachable["description"]["animations"] = self.animations

        scripts = {}
        if self.parent_setup:
            scripts["parent_setup"] = self.parent_setup
        if self.pre_animations:
            scripts["pre_animation"] = self.pre_animations
        if self.animates:
            scripts["animate"] = self.animates
        
        if scripts:
            attachable["description"]["scripts"] = scripts
        
        if self.render_controllers:
            attachable["description"]["render_controllers"] = self.render_controllers

        attachableObj = {
            "format_version": self.format_version.value,
            "minecraft:attachable": attachable
        }

        attachable_path = Path(addon.rp_path + self.path)
        attachable_path.mkdir(parents=True, exist_ok=True)
        with open(attachable_path / f'{self.identifier}.json', 'w') as file:
            json.dump(attachableObj, file, indent=2)
            print(f"Attachable salvo em: {attachable_path / f'{self.identifier}.json'}")
