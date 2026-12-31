from enum import Enum
from pathlib import Path
import json

from .definitions import FormatVersion, MenuCategory, GroupCategory, Component, Description
from .lang import Lang, Language, TranslationType
from .texture import ItemTexture

### ==== ITEM COMPONENTS ==== ###

class IconComponent(Component):
    def __init__(self, texture: str):
        super().__init__("minecraft:icon")
        self.texture = texture
        
    def get_obj(self):
        obj = {}

        if type(self.texture) is str:
            obj = self.texture

        return obj

class DisplayNameComponent(Component):
    def __init__(self, display_name: str):
        super().__init__("minecraft:display_name")
        self.display_name = display_name
        
    def get_obj(self):
        obj = {}

        if type(self.display_name) is str:
            obj["value"] = self.display_name

        return obj
    
class AllowOffHandComponent(Component):
    def __init__(self, value: bool):
        super().__init__("minecraft:allow_off_hand")
        self.value = value

    def get_obj(self):
        obj = {}

        if type(self.value) is bool:
            obj = self.value

        return obj
    
class GlintComponent(Component):
    def __init__(self, value: bool):
        super().__init__("minecraft:glint")
        self.value = value

    def get_obj(self):
        obj = {}

        if type(self.value) is bool:
            obj = self.value

        return obj

class LiquidClippedComponent(Component):
    def __init__(self, value: bool):
        super().__init__("minecraft:liquid_clipped")
        self.value = value

    def get_obj(self):
        obj = {}

        if type(self.value) is bool:
            obj = self.value

        return obj

class HandEquippedComponent(Component):
    def __init__(self, value: bool):
        super().__init__("minecraft:hand_equipped")
        self.value = value

    def get_obj(self):
        obj = {}

        if type(self.value) is bool:
            obj = self.value

        return obj
    
class CanDestroyInCreativeComponent(Component):
    def __init__(self, value: bool):
        super().__init__("minecraft:can_destroy_in_creative")
        self.value = value

    def get_obj(self):
        obj = {}

        if type(self.value) is bool:
            obj = self.value

        return obj

class ShouldDespawnComponent(Component):
    def __init__(self, value: bool):
        super().__init__("minecraft:should_despawn")
        self.value = value

    def get_obj(self):
        obj = {}

        if type(self.value) is bool:
            obj = self.value

        return obj
    
class InteractButtonComponent(Component):
    def __init__(self, value: bool):
        super().__init__("minecraft:interact_button")
        self.value = value

    def get_obj(self):
        obj = {}

        if type(self.value) is bool:
            obj = self.value

        return obj
    
class StackedByDataComponent(Component):
    def __init__(self, value: bool):
        super().__init__("minecraft:stacked_by_data")
        self.value = value

    def get_obj(self):
        obj = {}

        if type(self.value) is bool:
            obj = self.value

        return obj
    
class MaxStackSizeComponent(Component):
    def __init__(self, value: int):
        super().__init__("minecraft:max_stack_size")
        self.value = value

    def get_obj(self):
        obj = {}

        if type(self.value) is int and self.value > 0 and self.value <= 64:
            obj = self.value

        return obj

class UseAnimation(Enum):
    Block = "block"
    Bow = "bow"
    Brush = "brush"
    Camera = "camera"
    Crossbow = "crossbow"
    Drink = "drink"
    Eat = "eat"
    Spear = "spear"
    Spyglass = "spyglass"
    NONE = "none"

class UseAnimationComponent(Component):
    def __init__(self, value: UseAnimation):
        super().__init__("minecraft:use_animation")
        self.value = value

    def get_obj(self):
        obj = {}

        if type(self.value) is UseAnimation:
            obj = self.value.value

        return obj

class TextColors(Enum):
    Aqua = "aqua"
    Black = "black"
    Blue = "blue"
    DarkAqua = "dark_aqua"
    DarkBlue = "dark_blue"
    DarkGray = "dark_gray"
    DarkGreen = "dark_green"
    DarkPurple = "dark_purple"
    DarkRed = "dark_red"
    Gold = "gold"
    Gray = "gray"
    Green = "green"
    LightPurple = "light_purple"
    MinecoinGold = "minecoin_gold"
    Red = "red"
    White = "white"
    Yellow = "yellow"

class HoverTextColorComponent(Component):
    def __init__(self, value: TextColors):
        super().__init__("minecraft:hover_text_color")
        self.value = value

    def get_obj(self):
        obj = {}

        if type(self.value) is TextColors:
            obj = self.value.value

        return obj

class DamageComponent(Component):
    def __init__(self, damage: int):
        super().__init__("minecraft:damage")
        self.damage = damage

    def get_obj(self):
        obj = {}

        if type(self.damage) is int:
            obj["value"] = self.damage

        return obj

class RecordComponent(Component):
    def __init__(self, duration: int, sound_event: str, comparator_signal: int):
        super().__init__("minecraft:record")
        self.comparator_signal = comparator_signal
        self.duration = duration
        self.sound_event = sound_event

    def get_obj(self):
        obj = {}

        if self.duration is not None:
            obj["duration"] = self.duration
        if self.sound_event is not None:
            obj["sound_event"] = self.sound_event
        if self.comparator_signal is not None:
            obj["comparator_signal"] = self.comparator_signal

        return obj

class CooldownComponent(Component):
    def __init__(self, category: str, duration: int):
        super().__init__("minecraft:cooldown")
        self.category = category
        self.duration = duration

    def get_obj(self):
        obj = {}

        if self.duration is not None:
            obj["duration"] = self.duration
        if self.category is not None:
            obj["category"] = self.category
        if self.duration is not None:
            obj["duration"] = self.duration

        return obj
    
class UseModifiersComponent(Component):
    def __init__(self, movement_modifier: float, use_duration: int):
        super().__init__("minecraft:use_modifiers")
        self.movement_modifier = movement_modifier
        self.use_duration = use_duration

    def get_obj(self):
        obj = {}

        if self.use_duration is not None:
            obj["use_duration"] = self.use_duration
        if self.movement_modifier is not None:
            obj["movement_modifier"] = self.movement_modifier

        return obj

class FuelComponent(Component):
    def __init__(self, duration: int):
        super().__init__("minecraft:fuel")
        self.duration = duration

    def get_obj(self):
        obj = {}

        if self.duration is not None:
            obj["duration"] = self.duration

        return obj

class BlockPlacerComponent(Component):
    def __init__(self, block: str, use_on: list):
        super().__init__("minecraft:block_placer")
        self.block = block
        self.use_on = use_on

    def get_obj(self):
        obj = {}

        if self.block is not None:
            obj["block"] = self.block
        if self.use_on:
            obj["use_on"] = self.use_on

        return obj

class EntityPlacerComponent(Component):
    def __init__(self, entity: str, use_on: list, dispense_on: list = []):
        super().__init__("minecraft:entity_placer")
        self.entity = entity
        self.use_on = use_on
        self.dispense_on = dispense_on

    def get_obj(self):
        obj = {}

        if self.entity is not None:
            obj["entity"] = self.entity
        if self.use_on:
            obj["use_on"] = self.use_on
        if self.dispense_on:
            obj["dispense_on"] = self.dispense_on

        return obj

class FoodComponent(Component):
    def __init__(self, can_always_eat: bool, nutrition: int, saturation_modifier: float, using_converts_to: str):
        super().__init__("minecraft:food")
        self.can_always_eat = can_always_eat
        self.nutrition = nutrition
        self.saturation_modifier = saturation_modifier
        self.using_converts_to = using_converts_to

    def get_obj(self):
        obj = {}

        if self.can_always_eat is not None:
            obj["can_always_eat"] = self.can_always_eat
        if self.nutrition is not None:
            obj["nutrition"] = self.nutrition
        if self.saturation_modifier is not None:
            obj["saturation_modifier"] = self.saturation_modifier
        if self.using_converts_to is not None:
            obj["using_converts_to"] = self.using_converts_to

        return obj

class ProjectileComponent(Component):
    def __init__(self, minimum_critical_power: float, projectile_entity: str):
        super().__init__("minecraft:projectile")
        self.minimum_critical_power = minimum_critical_power
        self.projectile_entity = projectile_entity

    def get_obj(self):
        obj = {}

        if self.minimum_critical_power is not None:
            obj["minimum_critical_power"] = self.minimum_critical_power
        if self.projectile_entity is not None:
            obj["projectile_entity"] = self.projectile_entity

        return obj

class ShooterComponent(Component):
    def __init__(self, ammunition: list, charge_on_draw: bool, launch_power_scale: float, max_draw_duration: int, max_launch_power: float, scale_power_by_draw_duration: bool):
        super().__init__("minecraft:shooter")
        self.ammunition = ammunition
        self.charge_on_draw = charge_on_draw
        self.launch_power_scale = launch_power_scale
        self.max_draw_duration = max_draw_duration
        self.max_launch_power = max_launch_power
        self.scale_power_by_draw_duration = scale_power_by_draw_duration

    def get_obj(self):
        obj = {}

        if self.ammunition:
            obj["ammunition"] = self.ammunition
        if self.charge_on_draw is not None:
            obj["charge_on_draw"] = self.charge_on_draw
        if self.launch_power_scale is not None:
            obj["launch_power_scale"] = self.launch_power_scale
        if self.max_draw_duration is not None:
            obj["max_draw_duration"] = self.max_draw_duration
        if self.max_launch_power is not None:
            obj["max_launch_power"] = self.max_launch_power
        if self.scale_power_by_draw_duration is not None:
            obj["scale_power_by_draw_duration"] = self.scale_power_by_draw_duration

        return obj

class ThrowableComponent(Component):
    def __init__(self, do_swing_animation: bool, launch_power_scale: float, max_draw_duration: int, max_launch_power: float, min_draw_duration: int, scale_power_by_draw_duration: bool):
        super().__init__("minecraft:throwable")
        self.do_swing_animation = do_swing_animation
        self.launch_power_scale = launch_power_scale
        self.max_draw_duration = max_draw_duration
        self.max_launch_power = max_launch_power
        self.min_draw_duration = min_draw_duration
        self.scale_power_by_draw_duration = scale_power_by_draw_duration

    def get_obj(self):
        obj = {}

        if self.do_swing_animation is not None:
            obj["do_swing_animation"] = self.do_swing_animation
        if self.launch_power_scale is not None:
            obj["launch_power_scale"] = self.launch_power_scale
        if self.max_draw_duration is not None:
            obj["max_draw_duration"] = self.max_draw_duration
        if self.max_launch_power is not None:
            obj["max_launch_power"] = self.max_launch_power
        if self.min_draw_duration is not None:
            obj["min_draw_duration"] = self.min_draw_duration
        if self.scale_power_by_draw_duration is not None:
            obj["scale_power_by_draw_duration"] = self.scale_power_by_draw_duration

        return obj

class ArmorSlots(Enum):
    Armor = "slot.armor"
    Head = "slot.armor.head"
    Chest = "slot.armor.chest"
    Legs = "slot.armor.legs"
    Feet = "slot.armor.feet"
    Offhand = "slot.weapon.offhand"

class WearableComponent(Component):
    def __init__(self, protection: int, slot: ArmorSlots):
        super().__init__("minecraft:wearable")
        self.protection = protection
        self.slot = slot

    def get_obj(self):
        obj = {}

        if self.protection is not None:
            obj["protection"] = self.protection
        if type(self.slot) is ArmorSlots:
            obj["slot"] = self.slot.value

        return obj

class EnchantableSlots(Enum):
    All = "all"
    ArmorFeet = "armor_feet"
    ArmorHead = "armor_head"
    ArmorLegs = "armor_legs"
    ArmorTorso = "armor_torso"
    Axe = "axe"
    Bow = "bow"
    CarrotStick = "carrot_stick"
    CosmeticHead = "cosmetic_head"
    Crossbow = "crossbow"
    Elytra = "elytra"
    FishingRod = "fishing_rod"
    Flintsteel = "flintsteel"
    gArmor = "g_armor"
    gDigging = "g_digging"
    gTool = "g_tool"
    Hoe = "hoe"
    Pickaxe = "pickaxe"
    Shears = "shears"
    Shield = "shield"
    Shovel = "shovel"
    Spear = "spear"
    Sword = "sword"
    NONE = "none"

class EnchantableComponent(Component):
    def __init__(self, value: int, slot: EnchantableSlots):
        super().__init__("minecraft:enchantable")
        self.value = value
        self.slot = slot

    def get_obj(self):
        obj = {}

        if self.value is not None:
            obj["value"] = self.value
        if type(self.slot) is EnchantableSlots:
            obj["slot"] = self.slot.value

        return obj

class TagsComponent(Component):
    def __init__(self, tags: list):
        super().__init__("minecraft:tags")
        self.tags = tags

    def get_obj(self):
        obj = {}

        if self.tags is not None:
            obj["tags"] = self.tags

        return obj

class DurabilityComponent(Component):
    def __init__(self, max_durability: int, damage_chance_max: float, damage_chance_min: float):
        super().__init__("minecraft:durability")
        self.max_durability = max_durability
        self.damage_chance_max = damage_chance_max
        self.damage_chance_min = damage_chance_min

    def get_obj(self):
        obj = {}

        if self.max_durability is not None:
            obj["max_durability"] = self.max_durability
        if self.damage_chance_max is not None or self.damage_chance_min is not None:
            damage_chance = {}
            if self.damage_chance_max is not None:
                damage_chance["max"] = self.damage_chance_max
            if self.damage_chance_min is not None:
                damage_chance["min"] = self.damage_chance_min
            obj["damage_chance"] = damage_chance

        return obj

class RepairableComponent(Component):
    def __init__(self):
        super().__init__("minecraft:repairable")
        self.repair_items = []

    def add_repair_item(self, items: list, repair_amount: int):
        repair_item = {
            "items": items,
            "repair_amount": repair_amount
        }
        self.repair_items.append(repair_item)

    def get_obj(self):
        obj = {}

        if self.repair_items:
            obj["repair_items"] = self.repair_items

        return obj

class DiggerComponent(Component):
    def __init__(self, use_efficiency: bool = None):
        super().__init__("minecraft:digger")
        self.use_efficiency = use_efficiency
        self.destroy_speeds = []

    def add_destroy_speed(self, block: str, speed: float):
        destroy_speed = {
            "block": block,
            "speed": speed
        }
        self.destroy_speeds.append(destroy_speed)

    def get_obj(self):
        obj = {}

        if self.use_efficiency:
            obj["use_efficiency"] = self.use_efficiency

        if self.destroy_speeds:
            obj["destroy_speeds"] = self.destroy_speeds

        return obj

### ==== ITEM HEADER ==== ###

class Item:
    def __init__(self, identifier: str, display_name: str, formatVersion: FormatVersion):
        self.identifier = identifier
        self.display_name = display_name
        self.format_version = formatVersion
        self.description = Description(identifier)
        self.lang = Lang(Language.en_US, display_name, TranslationType.Item)
        self.texture = None
        self.path = "/items/"
        self.components = []
        self.custom_component = []

    def add_component(self, component: Component):
        self.components.append(component)

    def add_custom_component(self, identifier: str, obj):
        self.custom_component.append((identifier, obj))

    def add_texture(self, texture: ItemTexture):
        self.texture = texture
        self.add_component(IconComponent(texture.identifier))

    def set_subfolder(self, subfolder: str):
        self.path = f"/items/{subfolder}/"

    def build(self, addon):
        namespace = addon.namespace + ":" + self.identifier
        self.description._identifier = namespace

        print(f"Compilando item: {namespace}")

        minecraft_item = {
            "description": self.description.get_obj(),
            "components": {}
        }

        if len(self.components) >= 1:
            for component in self.components:
                print(f"Compilando Component: {component.identifier}")
                minecraft_item["components"][component.identifier] = component.get_obj()

        if len(self.custom_component) >= 1:
            for custom in self.custom_component:
                print(f"Adicionando Custom Component: {custom[0]}")
                custom_components = []
                custom_components.append(custom[0])
                minecraft_item["components"]["minecraft:custom_components"] = custom_components

        itemObj = {
            "format_version": self.format_version.value,
            "minecraft:item": minecraft_item
        }

        item_path = Path(addon.bp_path + self.path)
        item_path.mkdir(parents=True, exist_ok=True)
        with open(item_path / f'{self.identifier}.json', 'w') as file:
            json.dump(itemObj, file, indent=2)
            print(f"Item salvo em: {item_path / f'{self.identifier}.json'}")

        print("Criando traduções do item:")
        self.lang.build(addon, namespace)

        if (self.texture):
            print("Criando textura do item:")
            self.texture.build(addon)