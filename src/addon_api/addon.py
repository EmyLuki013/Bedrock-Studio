from .block import Block
from .item import Item
from .attachable import Attachable
from .recipe import Recipe
from .loot_table import LootTable
from .manifest import Manifest
from .feature import Feature
from .feature_rule import FeatureRule
from .function import Function
from .script import Script
from .entity import Entity, EntityRP, EntityBP
from .animation import Animations
from .render_controller import RenderControllers

class Addon:
    def __init__(self, addonName: str, addonFolder: str, addonNamespace: str):
        self.addonName = addonName
        self.namespace = addonNamespace
        self.path = addonFolder
        self.rp_path = addonFolder + "/RP/" + addonName + " RP"
        self.bp_path = addonFolder + "/BP/" + addonName + " BP"
        self.blocks = []
        self.items = []
        self.attachables = []
        self.recipes = []
        self.loot_tables = []
        self.manifests = []
        self.features = []
        self.features_rules = []
        self.functions = []
        self.scripts = []
        self.entities = []
        self.animations = []
        self.render_controllers = []

    def registerBlock(self, block: Block):
        if type(block) == Block:
            self.blocks.append(block)
        else:
            print("Erro: O tipo do objeto esperado é 'Block'")

    def registerItem(self, item: Item):
        if type(item) == Item:
            self.items.append(item)
        else:
            print("Erro: O tipo do objeto esperado é 'Item'")

    def registerAttachable(self, attachable: Attachable):
        if type(attachable) == Attachable:
            self.attachables.append(attachable)
        else:
            print("Erro: O tipo do objeto esperado é 'Attachable'")
    
    def registerRecipe(self, recipe: Recipe):
        if isinstance(recipe, Recipe):
            self.recipes.append(recipe)
        else:
            print("Erro: O tipo do objeto esperado é 'Recipe'")
    
    def registerLootTable(self, loot_table: LootTable):
        if type(loot_table) == LootTable:
            self.loot_tables.append(loot_table)
        else:
            print("Erro: O tipo do objeto esperado é 'LootTable'")
    
    def registerManifest(self, manifest: Manifest):
        if type(manifest) == Manifest:
            self.manifests.append(manifest)
        else:
            print("Erro: O tipo do objeto esperado é 'Manifest'")

    def registerFeature(self, feature: Feature):
        if isinstance(feature, Feature):
            self.features.append(feature)
        else:
            print("Erro: O tipo do objeto esperado é 'Feature'")

    def registerFeatureRule(self, feature_rule: FeatureRule):
        if isinstance(feature_rule, FeatureRule):
            self.features_rules.append(feature_rule)
        else:
            print("Erro: O tipo do objeto esperado é 'FeatureRule'")

    def registerFunction(self, function: Function):
        if isinstance(function, Function):
            self.functions.append(function)
        else:
            print("Erro: O tipo do objeto esperado é 'Function'")

    def registerScript(self, script: Script):
        if isinstance(script, Script):
            self.scripts.append(script)
        else:
            print("Erro: O tipo do objeto esperado é 'Script'")

    def registerEntity(self, entity: Entity):
        if isinstance(entity, Entity):
            self.entities.append(entity)
        else:
            print("Erro: O tipo do objeto esperado é 'Entity'")
    
    def registerAnimations(self, animations: Animations):
        if isinstance(animations, Animations):
            self.animations.append(animations)
        else:
            print("Erro: O tipo do objeto esperado é 'Animations'")

    def registerRenderControllers(self, render_controllers: RenderControllers):
        if isinstance(render_controllers, RenderControllers):
            self.render_controllers.append(render_controllers)
        else:
            print("Erro: O tipo do objeto esperado é 'RenderControllers'")

    def build(self):
        print(f"Iniciando Compilação do addon {self.addonName}...")
        
        if len(self.manifests) >= 1:
            print("Compilando Manifests:")
            for manifest in self.manifests:
                manifest.build(self)
        if len(self.blocks) >= 1:
            print("Compilando Blocos:")
            for block in self.blocks:
                block.build(self)
        if len(self.items) >= 1:
            print("Compilando Itens:")
            for item in self.items:
                item.build(self)
        if len(self.attachables) >= 1:
            print("Compilando Attachables:")
            for attachable in self.attachables:
                attachable.build(self)  
        if len(self.recipes) >= 1:
            print("Compilando Receitas:")
            for recipe in self.recipes:
                recipe.build(self)
        if len(self.loot_tables) >= 1:
            print("Compilando Tabelas de Saque:")
            for loot_table in self.loot_tables:
                loot_table.build(self)
        if len(self.features) >= 1:
            print("Compilando Features:")
            for feature in self.features:
                feature.build(self)
        if len(self.features_rules) >= 1:
            print("Compilando Feature Rules:")
            for feature_rule in self.features_rules:
                feature_rule.build(self)
        if len(self.functions) >= 1:
            print("Compilando Functions:")
            for function in self.functions:
                function.build(self)
        if len(self.scripts) >= 1:
            print("Compilando Scripts:")
            for script in self.scripts:
                script.build(self)
        if len(self.entities) >= 1:
            print("Compilando Entidades:")
            for entity in self.entities:
                entity.build(self)
        if len(self.animations) >= 1:
            print("Compilando Animations:")
            for anim in self.animations:
                anim.build(self)
        if len(self.render_controllers) >= 1:
            print("Compilando Render Controllrs:")
            for render in self.render_controllers:
                render.build(self)

        print(f"Addon {self.addonName} Compilado com sucesso!")