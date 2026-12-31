from enum import Enum
from pathlib import Path
import json

from .definitions import FormatVersion, MenuCategory, GroupCategory, Component, Description
from .lang import Lang, Language, TranslationType
from .texture import TerrainTexture
from .geometry import BlockGeometry

### ==== BLOCK COMPONENTS ==== ###

class CollisionBoxComponent(Component):
    def __init__(self, is_collidable = True, size = [], origin = []):
        super().__init__("minecraft:collision_box")
        self.is_collidable = is_collidable
        self.size = size
        self.origin = origin
    
    def get_obj(self):
        obj = {}

        if self.is_collidable is False:
            obj = self.is_collidable
            return obj
        if len(self.size) == 3:
            obj["size"] = self.size
        
        if len(self.origin) == 3:
            obj["origin"] = self.origin

        return obj

class SelectionBoxComponent(Component):
    def __init__(self, is_selectable = True, size = [], origin = []):
        super().__init__("minecraft:selection_box")
        self.is_selectable = is_selectable
        self.size = size
        self.origin = origin
    
    def get_obj(self):
        obj = {}

        if self.is_selectable is False:
            obj = self.is_selectable
            return obj
        if len(self.size) == 3:
            obj["size"] = self.size
        
        if len(self.origin) == 3:
            obj["origin"] = self.origin

        return obj

class CraftingTableComponent(Component):
    def __init__(self, crafting_tags = [], grid_size = None, table_name = None):
        super().__init__("minecraft:crafting_table")
        self.crafting_tags = crafting_tags
        self.grid_size = grid_size
        self.table_name = table_name

    def get_obj(self):
        obj = {}

        if self.crafting_tags:
            obj["crafting_tags"] = self.crafting_tags
        if self.grid_size is not None:
            obj["grid_size"] = self.grid_size
        if self.table_name:
            obj["table_name"] = self.table_name

        return obj

class DestructibleByExplosionComponent(Component):
    def __init__(self, explosion_resistance=None):
        super().__init__("minecraft:destructible_by_explosion")
        self.explosion_resistance = explosion_resistance

    def get_obj(self):
        obj = {}

        if type(self.explosion_resistance) is int or type(self.explosion_resistance) is float:
            obj["explosion_resistance"] = self.explosion_resistance
        elif type(self.explosion_resistance) is bool:
            obj = self.explosion_resistance

        return obj

class DestructibleByMiningComponent(Component):
    def __init__(self, seconds_to_destroy=None):
        super().__init__("minecraft:destructible_by_mining")
        self.seconds_to_destroy = seconds_to_destroy

    def get_obj(self):
        obj = {}

        if type(self.seconds_to_destroy) is int or type(self.seconds_to_destroy) is float:
            obj["seconds_to_destroy"] = self.seconds_to_destroy
        elif type(self.seconds_to_destroy) is bool:
            obj = self.seconds_to_destroy

        return obj

class DisplayNameComponent(Component):
    def __init__(self, display_name: str):
        super().__init__("minecraft:display_name")
        self.display_name = display_name

    def get_obj(self):
        obj = {}

        if type(self.display_name) is str:
            obj = self.display_name

        return obj

class FrictionComponent(Component):
    def __init__(self, friction: float):
        super().__init__("minecraft:friction")
        self.friction = friction

    def get_obj(self):
        obj = {}

        if type(self.friction) is float:
            obj = self.friction

        return obj

class LootComponent(Component):
    def __init__(self, loot_table: str):
        super().__init__("minecraft:loot")
        self.loot_table = loot_table

    def get_obj(self):
        obj = {}

        if type(self.loot_table) is str:
            obj = self.loot_table

        return obj

class MapColorComponent(Component):
    def __init__(self, color = "#FFFFFF"):
        super().__init__("minecraft:map_color")
        self.color = color

    def get_obj(self):
        obj = {}

        if type(self.color) is str:
            obj = self.color

        return obj

class GeometryComponent(Component):
    def __init__(self, geometry: any):
        super().__init__("minecraft:geometry")
        self.geometry = geometry

    def get_obj(self):
        obj = {}

        if type(self.geometry) is str:
            obj = self.geometry
        elif type(self.geometry) is BlockGeometry:
            obj = self.geometry.identifier

        return obj

class LightDampeningComponent(Component):
    def __init__(self, light_dampening: int):
        super().__init__("minecraft:light_dampening")
        self.light_dampening = light_dampening

    def get_obj(self):
        obj = {}

        if type(self.light_dampening) is int:
            obj = self.light_dampening

        return obj
    
class LightEmissionComponent(Component):
    def __init__(self, light_emission: int):
        super().__init__("minecraft:light_emission")
        self.light_emission = light_emission

    def get_obj(self):
        obj = {}

        if type(self.light_emission) is int:
            obj = self.light_emission

        return obj

class FlammableComponent(Component):
    def __init__(self, is_flammable=None, catch_chance_modifier=0, destroy_chance_modifier=0):
        super().__init__("minecraft:flammable")
        self.is_flammable = is_flammable
        self.catch_chance_modifier = catch_chance_modifier
        self.destroy_chance_modifier = destroy_chance_modifier

    def get_obj(self):
        obj = {}

        if self.is_flammable is not None:
            obj = self.is_flammable
            return obj
        if self.catch_chance_modifier != 0:
            obj["catch_chance_modifier"] = self.catch_chance_modifier
        if self.destroy_chance_modifier != 0:
            obj["destroy_chance_modifier"] = self.destroy_chance_modifier

        return obj

class TransformationComponent(Component):
    def __init__(self, rotation: list = [], rotation_pivot: list = [], scale: list = [], scale_pivot: list = [], translation: list = []):
        super().__init__("minecraft:transformation")
        self.rotation = rotation
        self.rotation_pivot = rotation_pivot
        self.scale = scale
        self.scale_pivot = scale_pivot
        self.translation = translation

    def get_obj(self):
        obj = {}

        if len(self.rotation) == 3:
            obj["rotation"] = self.rotation
        if len(self.rotation_pivot) == 3:
            obj["rotation_pivot"] = self.rotation_pivot
        if len(self.scale) == 3:
            obj["scale"] = self.scale
        if len(self.scale_pivot) == 3:
            obj["scale_pivot"] = self.scale_pivot
        if len(self.translation) == 3:
            obj["translation"] = self.translation

        return obj

class RenderMethod(Enum):
    AlphaTest = "alpha_test"
    AlphaTestSingleSided = "alpha_test_single_sided"
    Blend = "blend"
    DoubleSided = "double_sided"
    Opaque = "opaque"

class Material():
    def __init__(self, ambient_occlusion = None, face_dimming = None, render_method = RenderMethod.Opaque, texture = "stone"):
        self.ambient_occlusion = ambient_occlusion
        self.face_dimming = face_dimming
        self.render_method = render_method
        self.texture = texture

    def get_obj(self):
        obj = {}

        if self.ambient_occlusion is not None:
            obj["ambient_occlusion"] = self.ambient_occlusion
        if self.face_dimming is not None:
            obj["face_dimming"] = self.face_dimming
        if self.render_method:
            obj["render_method"] = self.render_method.value
        if self.texture:
            obj["texture"] = self.texture

        return obj

class MaterialInstancesComponent(Component):
    def __init__(self, all: Material = None, down: Material = None, east: Material = None, north: Material = None, south: Material = None, up: Material = None, west: Material = None):
        super().__init__("minecraft:material_instances")
        self.all = all
        self.down = down
        self.east = east
        self.north = north
        self.south = south
        self.up = up
        self.west = west

    def get_obj(self):
        obj = {}

        if self.all:
            obj["*"] = self.all.get_obj()
        if self.down:
            obj["down"] = self.down.get_obj()
        if self.east:
            obj["east"] = self.east.get_obj()
        if self.north:
            obj["north"] = self.north.get_obj()
        if self.south:
            obj["south"] = self.south.get_obj()
        if self.up:
            obj["up"] = self.up.get_obj()
        if self.west:
            obj["west"] = self.west.get_obj()

        return obj

class BlockFace(Enum):
    All = "all"
    Down = "down"
    Up = "up"
    North = "north"
    South = "south"
    West = "west"
    East = "east"
    Side = "side"

class PlacementCondition:
    def __init__(self, allowed_faces: list = [], block_filter: list = []):
        self.allowed_faces = allowed_faces
        self.block_filter = block_filter

    def get_allowed_faces(self):
        return [face.value for face in self.allowed_faces]

class PlacementFilterComponent(Component):
    def __init__(self):
        super().__init__("minecraft:placement_filter")
        self.conditions = []
    
    def add_condition(self, condition: PlacementCondition):
        self.conditions.append({
            "allowed_faces": condition.get_allowed_faces(),
            "block_filter": condition.block_filter
        })

    def get_obj(self):
        obj = {}

        if self.conditions:
            obj["conditions"] = self.conditions

        return obj

class TagComponent(Component):
    def __init__(self, tagName: str):
        super().__init__(tagName)

    def get_obj(self):
        obj = {}
        return obj

### ==== BLOCK HEADER ==== ###

class Block:
    def __init__(self, identifier: str, display_name: str, formatVersion: FormatVersion):
        self.identifier = identifier
        self.display_name = display_name
        self.format_version = formatVersion
        self.description = Description(identifier)
        self.lang = Lang(Language.en_US, display_name, TranslationType.Block)
        self.texture = None
        self.sound = None
        self.path = "/blocks/"
        self.components = []
        self.custom_component = []
    
    def add_component(self, component: Component):
        self.components.append(component)

    def add_custom_component(self, identifier: str, obj):
        self.custom_component.append((identifier, obj))
    
    def add_texture(self, texture: TerrainTexture):
        self.texture = texture

    def set_sound(self, sound: str):
        self.sound = sound

    def set_subfolder(self, subfolder: str):
        self.path = f"/blocks/{subfolder}/"

    def build(self, addon):
        namespace = addon.namespace + ":" + self.identifier
        self.description._identifier = namespace

        print(f"Compilando bloco: {namespace}")

        minecraft_block = {
            "description": self.description.get_obj(),
            "components": {}
        }

        if len(self.components) >= 1:
            for component in self.components:
                print(f"Compilando Component: {component.identifier}")
                minecraft_block["components"][component.identifier] = component.get_obj()
        
        if len(self.custom_component) >= 1:
            for custom in self.custom_component:
                print(f"Adicionando Custom Component: {custom[0]}")
                #verificar se a versão é 1.21.100 ou maior para adicionar o componente customizado
                if self.format_version == FormatVersion.v1_21_100:
                    minecraft_block["components"][custom[0]] = custom[1]
                else:
                    custom_components = []
                    custom_components.append(custom[0])
                    minecraft_block["components"]["minecraft:custom_components"] = custom_components

        blockObj = {
            "format_version": self.format_version.value,
            "minecraft:block": minecraft_block
        }

        block_path = Path(addon.bp_path + self.path)
        block_path.mkdir(parents=True, exist_ok=True)
        with open(block_path / f'{self.identifier}.json', 'w') as file:
            json.dump(blockObj, file, indent=2)
            print(f"Bloco salvo em: {block_path / f'{self.identifier}.json'}")

        print("Criando traduções do bloco:")
        self.lang.build(addon, namespace)

        if (self.texture):
            print("Criando textura do bloco:")
            self.texture.build(addon)

        self._add_block_to_blocks_json(addon, namespace)
        
    def _add_block_to_blocks_json(self, addon, namespace):
        block_object = {}

        if self.texture:
            block_object["textures"] = self.texture.identifier

        if self.sound:
            block_object["sound"] = self.sound

        block_path = Path(addon.rp_path + "/blocks.json")
        if block_path.exists():
            with open(block_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                data[namespace] = block_object

        else:
            data = {}
            data["format_version"] = self.format_version.value
            data[namespace] = block_object
        
        with open(block_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)