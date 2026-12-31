"""Lista de itemGroup disponível em addon_api.definitions.GroupCategory."""

from __future__ import annotations

from dataclasses import dataclass

from .api_catalog import API_DIR  # garante que api/ está no sys.path

try:
    from addon_api.definitions import GroupCategory
except ImportError:
    GroupCategory = None

GROUP_LABELS = {
    "itemGroup.name.sword": "Espada",
    "itemGroup.name.axe": "Machado",
    "itemGroup.name.pickaxe": "Picareta",
    "itemGroup.name.shovel": "Pá",
    "itemGroup.name.hoe": "Enxada",
    "itemGroup.name.shears": "Tesoura",
    "itemGroup.name.bow": "Arco",
    "itemGroup.name.crossbow": "Besta",
    "itemGroup.name.helmet": "Capacete",
    "itemGroup.name.chestplate": "Peitoral",
    "itemGroup.name.leggings": "Calças",
    "itemGroup.name.boots": "Botas",
    "itemGroup.name.rawFood": "Comida crua",
    "itemGroup.name.cookedFood": "Comida cozida",
    "itemGroup.name.miscFood": "Outras comidas",
    "itemGroup.name.ore": "Minério",
    "itemGroup.name.planks": "Tábuas",
    "itemGroup.name.log": "Troncos",
    "itemGroup.name.stone": "Pedra",
    "itemGroup.name.stairs": "Escadas",
    "itemGroup.name.slab": "Lajes",
    "itemGroup.name.walls": "Muros",
    "itemGroup.name.door": "Portas",
    "itemGroup.name.trapdoor": "Alçapões",
    "itemGroup.name.buttons": "Botões",
    "itemGroup.name.rail": "Trilhos",
    "itemGroup.name.dye": "Corantes",
    "itemGroup.name.potion": "Poções",
    "itemGroup.name.seed": "Sementes",
    "itemGroup.name.flower": "Flores",
    "itemGroup.name.grass": "Grama",
    "itemGroup.name.leaves": "Folhas",
    "itemGroup.name.candles": "Velas",
    "itemGroup.name.lanterns": "Lanternas",
    "itemGroup.name.boat": "Barcos",
    "itemGroup.name.anvil": "Bigornas",
    "itemGroup.name.products": "Produtos",
    "itemGroup.name.mobEgg": "Ovos de mob",
    "itemGroup.name.record": "Discos",
    "itemGroup.name.sign": "Placas",
    "itemGroup.name.spear": "Lanças",
    "itemGroup.name.shield": "Escudos",
    "itemGroup.name.bundles": "Pacotes",
    "itemGroup.name.hanging_sign": "Placas penduradas",
    "itemGroup.name.chest": "Baús",
    "itemGroup.name.concrete": "Concreto",
    "itemGroup.name.wool": "Lã",
    "itemGroup.name.glass": "Vidro",
    "itemGroup.name.wood": "Madeira",
}


@dataclass(frozen=True)
class ItemGroup:
    value: str
    label: str


def group_label(value: str) -> str:
    if value in GROUP_LABELS:
        return GROUP_LABELS[value]
    name = value.removeprefix("itemGroup.name.")
    return name.replace("_", " ").replace(".", " ").title()


def _load_groups() -> list[ItemGroup]:
    if GroupCategory is None:
        return []
    groups = [ItemGroup(str(member.value), group_label(str(member.value))) for member in GroupCategory]
    return sorted(groups, key=lambda item: item.label.lower())


ITEM_GROUPS: list[ItemGroup] = _load_groups()
GROUP_BY_VALUE: dict[str, ItemGroup] = {group.value: group for group in ITEM_GROUPS}
