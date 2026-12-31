from pathlib import Path
import json

from .definitions import Description, FormatVersion
from .lang import Lang, Language, TranslationType
from .texture import ItemTexture, Texture

class EntityRP:
    def __init__(self, identifier: str, formatVersion: FormatVersion):
        self.identifier = identifier
        self.format_version = formatVersion
        self.description = Description(identifier)
        self.texture = None
        self.path = "/entity/"
        self.materials = {}
        self.textures = {}
        self.geometry = {}
        self.animations = {}
        self.render_controllers = []
        self.pre_animations = []
        self.animates = []
        self.parent_setup = None
        self.spawn_egg_texture = None
        self.base_color = None
        self.overlay_color = None
    
    def set_spawn_egg_texture(self, texture: str):
        self.spawn_egg_texture = texture
    
    def set_spawn_egg_texture_from_color(self, base_color: str="#000000", overlay_color: str="#FFFFFF"):
        self.base_color = base_color
        self.overlay_color = overlay_color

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
        self.path = f"/entity/{subfolder}/"
    
    def build(self, addon):
        namespace = addon.namespace + ":" + self.identifier
        self.description._identifier = namespace

        print(f"Compilando entity RP: {namespace}")

        entity = {
            "description": self.description.get_obj()
        }

        if self.materials:
            entity["description"]["materials"] = self.materials

        if self.textures:
            entity["description"]["textures"] = self.textures

        if self.geometry:
            entity["description"]["geometry"] = self.geometry
        
        if self.animations:
            entity["description"]["animations"] = self.animations

        #SPAWN EGG
        spawn_egg = {}
        if self.spawn_egg_texture:
            spawn_egg["texture"] = self.spawn_egg_texture
        if self.base_color and self.overlay_color:
            spawn_egg["base_color"] = self.base_color
            spawn_egg["overlay_color"] = self.overlay_color
        
        if spawn_egg:
            entity["description"]["spawn_egg"] = spawn_egg

        scripts = {}
        if self.parent_setup:
            scripts["parent_setup"] = self.parent_setup
        if self.pre_animations:
            scripts["pre_animation"] = self.pre_animations
        if self.animates:
            scripts["animate"] = self.animates
        
        if scripts:
            entity["description"]["scripts"] = scripts
        
        if self.render_controllers:
            entity["description"]["render_controllers"] = self.render_controllers

        entityObj = {
            "format_version": self.format_version.value,
            "minecraft:client_entity": entity
        }

        entity_path = Path(addon.rp_path + self.path)
        entity_path.mkdir(parents=True, exist_ok=True)
        with open(entity_path / f'{self.identifier}.json', 'w') as file:
            json.dump(entityObj, file, indent=2)
            print(f"Entity salvo em: {entity_path / f'{self.identifier}.json'}")

class EntityBP:
    def __init__(self, identifier: str, formatVersion: FormatVersion):
        self.identifier = identifier
        self.format_version = formatVersion
        self.description = Description(identifier)
        self.path = "/entities/"
        self.is_spawnable = True
        self.is_summonable = True
        self.is_experimental = False
        self.component_groups = {}
        self.components = {}
        self.events = {}
    
    def set_subfolder(self, subfolder: str):
        self.path = f"/entities/{subfolder}/"
    
    def add_component_group(self, name: str, components: dict):
        self.component_groups[name] = components

    def add_component(self, name: str, component: dict):
        self.components[name] = component

    def add_event(self, name: str, event: dict):
        self.events[name] = event

    def build(self, addon):
        namespace = addon.namespace + ":" + self.identifier
        self.description._identifier = namespace

        print(f"Compilando entity BP: {namespace}")

        entity = {
            "description": self.description.get_obj()
        }

        entity["description"]["is_spawnable"] = self.is_spawnable
        entity["description"]["is_summonable"] = self.is_summonable
        entity["description"]["is_experimental"] = self.is_experimental

        if self.component_groups:
            entity["component_groups"] = self.component_groups
        if self.components:
            entity["components"] = self.components
        if self.events:
            entity["events"] = self.events

        entityObj = {
            "format_version": self.format_version.value,
            "minecraft:entity": entity
        }

        entity_path = Path(addon.bp_path + self.path)
        entity_path.mkdir(parents=True, exist_ok=True)
        with open(entity_path / f'{self.identifier}.json', 'w') as file:
            json.dump(entityObj, file, indent=2)
            print(f"Entity salvo em: {entity_path / f'{self.identifier}.json'}")

class Entity:
    def __init__(self, identifier: str, display_name: str, texturesFolder: str, formatVersion: FormatVersion):
        self.identifier = identifier
        self.display_name = display_name
        self.texturesFolder = texturesFolder
        self.format_version = formatVersion
        self.rp = EntityRP(identifier, formatVersion)
        self.bp = EntityBP(identifier, formatVersion)
        self.entity_lang = Lang(Language.en_US, self.display_name, TranslationType.Entity)
        self.spawn_egg_lang = Lang(Language.en_US, f"Spawn {self.display_name}", TranslationType.SpawnEgg)
        self.spawn_egg_item_texture = None
        self.compile_rp = True
        self.compile_bp = True

    def set_spawn_egg_item_texture(self, texturePath: str):
        self.spawn_egg_item_texture = ItemTexture(f"{self.identifier}_spawn_egg")
        self.spawn_egg_item_texture.add_texture_with_dest(texturePath, "textures/items/spawn_eggs/")

    def build(self, addon):
        if self.compile_rp:
            self.entity_lang.build(addon, addon.namespace + ":" + self.identifier)

            if self.rp.textures:
                for texture in self.rp.textures.values():
                    filename = texture.split("/")[-1] + ".png"
                    from_path = Path(self.texturesFolder, filename)
                    to_path = texture.replace(self.identifier, "")
                    tex = Texture(from_path, to_path, self.identifier, None)
                    tex.copy_texture(addon)     

            if self.rp.spawn_egg_texture or (self.rp.base_color and self.rp.overlay_color):
                self.spawn_egg_lang.build(addon, addon.namespace + ":" + self.identifier)
            
            if self.spawn_egg_item_texture:
                spawn_egg_name = f"{addon.namespace}:{self.spawn_egg_item_texture.identifier}"
                self.rp.spawn_egg_texture = spawn_egg_name
                self.spawn_egg_item_texture.identifier = spawn_egg_name
                self.spawn_egg_item_texture.build(addon)
            
            self.rp.build(addon)

        if self.compile_bp:
            self.bp.build(addon)