from pathlib import Path
import shutil
import json

from .definitions import FormatVersion

class Animation:
    def __init__(self, name: str, loop: bool, anim_length=1):
        self.name = name
        self.loop = loop
        self.anim_length = anim_length
        self.override_previous_animation = None
        self.sound_effects = {}
        self.bones_animations = {}

    def add_bone_animation(self, bone: str, time: float, rotation: list, position: list, scale: list):
        if bone not in self.bones_animations:
            self.bones_animations[bone] = {}
        
        if rotation is not None and len(rotation) == 3:
            if "rotation" not in self.bones_animations[bone]:
                self.bones_animations[bone]["rotation"] = {}
            self.bones_animations[bone]["rotation"][str(time)] = rotation
        
        if position is not None and len(position) == 3:
            if "position" not in self.bones_animations[bone]:
                self.bones_animations[bone]["position"] = {}
            self.bones_animations[bone]["position"][str(time)] = position
        
        if scale is not None and len(scale) == 3:
            if "scale" not in self.bones_animations[bone]:
                self.bones_animations[bone]["scale"] = {}
            self.bones_animations[bone]["scale"][str(time)] = scale
    
    def add_sound_effect(self, time: float, effect: str):
        self.sound_effects[f"{time}"] = {"effect": effect}

    def get_obj(self):
        obj = {}

        if self.loop:
            obj["loop"] = self.loop
        if self.anim_length:
            obj["animation_length"] = self.anim_length
        if self.override_previous_animation:
            obj["override_previous_animation"] = self.override_previous_animation

        if self.bones_animations:
            obj["bones"] = self.bones_animations
        if self.sound_effects:
            obj["sound_effects"] = self.sound_effects

        return obj

class Animations:
    def __init__(self, identifier: str, formatVersion: FormatVersion):
        self.identifier = identifier
        self.format_version = formatVersion
        self.path = "/animations/"
        self.animations = {}

    def set_subfolder(self, subfolder: str):
        self.path = f"/animations/{subfolder}/"
    
    def add_animation(self, animation: Animation):
        self.animations[f"animation.{animation.name}"] = animation.get_obj()

    def build(self, addon):
        namespace = addon.namespace + ":" + self.identifier

        print(f"Compilando animation: {namespace}")

        animationsObj = {
            "format_version": self.format_version.value,
            "animations": self.animations
        }

        animations_path = Path(addon.rp_path + self.path)
        animations_path.mkdir(parents=True, exist_ok=True)
        with open(animations_path / f'{self.identifier}.json', 'w') as file:
            json.dump(animationsObj, file, indent=2)
            print(f"Animation salvo em: {animations_path / f'{self.identifier}.json'}")