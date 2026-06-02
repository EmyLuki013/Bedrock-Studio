from pathlib import Path
import json

from .definitions import FormatVersion, MenuCategory
from .lang import Lang, Language, TranslationType

class ItemCatalog:
    def __init__(self, formatVersion: FormatVersion):
        self.format_version = formatVersion
        self.path = "/item_catalog/"
        self.categories = []
        self.translations = []
    
    def add_category(self, addon, name: str, category: MenuCategory, icon: str, items: list[str]):
        identifier = addon.namespace + ":" + name.lower().replace(" ", "_") + ".group"
        name_lang = Lang(Language.en_US, name, TranslationType.Custom)
        name_lang.custom_translation_key = identifier
        self.translations.append(name_lang)

        category = {
            "category_name": category.value,
            "groups": [
                {
                    "group_identifier": {
                        "icon": icon,
                        "name": identifier
                    },
                    "items": items
                }
            ]
        }
        self.categories.append(category)

    def build(self, addon):
        print(f"Compilando ItemCatalogs: {addon.namespace}")

        for translation in self.translations:
            translation.build(addon, None)

        item_catalog = Path(addon.bp_path + "/item_catalog/crafting_item_catalog.json")
        if item_catalog.exists():
            with open(item_catalog, 'r', encoding='utf-8') as f:
                data = json.load(f)
                catetories = data["minecraft:crafting_items_catalog"]["categories"]
                for cat in self.categories:
                   catetories.append(cat)
        else:
            data = {
                "format_version": self.format_version.value,
                "minecraft:crafting_items_catalog": {
                    "categories": self.categories
                }
            }
        
        Path(addon.bp_path + self.path).mkdir(parents=True, exist_ok=True)
        with open(item_catalog, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)