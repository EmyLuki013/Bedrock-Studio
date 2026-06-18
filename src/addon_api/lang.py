from enum import Enum
import chardet
import re
import os
from pathlib import Path
import json

class Language(Enum):
    id_ID = "id_ID",	#Indonesian	Indonesia
    da_DK = "da_DK",	#Danish	Denmark
    de_DE = "de_DE",	#German	Germany
    en_GB = "en_GB",	#English	Great Britain
    en_US = "en_US",	#English	North America
    es_ES = "es_ES",	#Spanish	Spain
    es_MX = "es_MX",	#Mexican Spanish	Mexico
    fr_CA = "fr_CA",	#Canadian French	Canada
    fr_FR = "fr_FR",	#French	France
    it_IT = "it_IT",	#Italian	Italy
    hu_HU = "hu_HU",	#Hungarian	Hungary
    nl_NL = "nl_NL",	#Dutch	Netherlands
    nb_NO = "nb_NO",	#Bokm�l	Norway
    pl_PL = "pl_PL",	#Polish	Poland
    pt_BR = "pt_BR",	#Brazilian Portuguese	Brazil
    pt_PT = "pt_PT",	#Portuguese	Portugal
    sk_SK = "sk_SK",	#Slovak	Slovakia
    fi_FI = "fi_FI",	#Finnish	Finland
    sv_SE = "sv_SE",	#Swedish	Sweden
    tr_TR = "tr_TR",	#Turkish	Turkey
    cs_CZ = "cs_CZ",	#Czech	Czech Republic
    el_GR = "el_GR",	#Greek	Greece
    bg_BG = "bg_BG",	#Bulgarian	Bulgaria
    ru_RU = "ru_RU",	#Russian	Russia
    uk_UA = "uk_UA",	#Ukrainian	Ukraine
    ja_JP = "ja_JP",	#Japanese	Japan
    zh_CN = "zh_CN",	#Chinese(Simplified)	China
    zh_TW = "zh_TW",	#Chinese(Traditional)	Taiwan
    ko_KR = "ko_KR"	    #Korean	Korea

class TranslationType(Enum):
    Entity = "entity."
    Item = "item."
    Block = "tile."
    SpawnEgg = "item.spawn_egg.entity."
    Custom = "custom"

class Lang:
    def __init__(self, language: Language, translation: str, type: TranslationType):
        self.translations = dict()
        self.translation = translation
        self.language = language
        self.type = type
        self.custom_translation_key = ""
        self.build_to_rp = True
        self.build_to_bp = False

        self.translations[self.language.value] = self.translation
    
    def change_language(self, language: Language):
        self.translations.clear()
        self.translations[language.value] = self.translation
    
    def get_formated_translation(self, translation, stuffName):
        formated = ""
        if self.type == TranslationType.Block:
            formated = TranslationType.Block.value + stuffName + ".name=" + translation
        elif self.type == TranslationType.Entity:
            formated = TranslationType.Entity.value + stuffName + ".name=" + translation
        elif self.type == TranslationType.Item:
            formated = TranslationType.Item.value + stuffName + "=" + translation
        elif self.type == TranslationType.SpawnEgg:
            formated = TranslationType.SpawnEgg.value + stuffName + ".name=" + translation
        elif self.type == TranslationType.Custom:
            formated = self.custom_translation_key + "=" + translation

        return formated

    def add_translation(self, language: Language, translation: str):
        if language != self.language:
            self.translations[language.value] = translation
        else:
            print(f"Já existe tradução para {language.value}")

    def _modify_file_translation(self, lang_file, lang, stuffName):
        os.makedirs(os.path.dirname(lang_file), exist_ok=True)
        
        if not os.path.exists(lang_file):
            print(f"Arquivo {lang_file} não encontrado. Criando novo arquivo...")
            with open(lang_file, 'w', encoding='utf-8') as f:
                pass
        
        try:
            with open(lang_file, 'rb') as f:
                raw_data = f.read()
                if raw_data:
                    result = chardet.detect(raw_data)
                    encoding = result['encoding']
                else:
                    encoding = 'utf-8'
        except FileNotFoundError:
            encoding = 'utf-8'
        
        try:
            with open(lang_file, 'r', encoding=encoding) as f:
                content = f.read()
        except FileNotFoundError:
            content = ""
        
        new_translation = self.get_formated_translation(self.translations[lang], stuffName)
        key = new_translation.split('=')[0]
        
        pattern = rf'^{re.escape(key)}=.*$'
        if re.search(pattern, content, re.MULTILINE):
            print(f"Chave '{key}' já existe em {lang_file}")
            return
        
        if content and not content.endswith('\n'):
            content += '\n'
        content += new_translation
        
        with open(lang_file, 'w', encoding=encoding) as f:
            f.write(content)
        
        print(f"Tradução '{key}' adicionada em {os.path.basename(lang_file)}")

    def createLanguageFile(self, addon):
        languages = []
        for lang in self.translations:
            languages.append(lang[0])

        if self.build_to_rp:
            language_file = f"{addon.rp_path}/texts/languages.json"
            with open(language_file, 'w') as file:
                json.dump(languages, file, indent=2)
        if self.build_to_bp:
            language_file = f"{addon.bp_path}/texts/languages.json"
            with open(language_file, 'w') as file:
                json.dump(languages, file, indent=2)

    def build(self, addon, stuffName):
        for lang in self.translations:
            if self.build_to_rp:
                print(f"Compilando lang para RP ({lang[0]}):")
                lang_file = addon.rp_path + "/texts/" + lang[0] + ".lang"
                self._modify_file_translation(lang_file, lang, stuffName)
            if self.build_to_bp:
                print(f"Compilando lang para BP ({lang[0]}):")
                lang_file = addon.bp_path + "/texts/" + lang[0] + ".lang"
                self._modify_file_translation(lang_file, lang, stuffName)