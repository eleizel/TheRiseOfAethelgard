"""Modular item catalog grouped by item category."""

from src.data.items_catalog.armory import ARMORY_ITEMS
from src.data.items_catalog.consumables import CONSUMABLE_ITEMS
from src.data.items_catalog.equipment import EQUIPMENT_ITEMS
from src.data.items_catalog.materials import MATERIAL_ITEMS
from src.data.items_catalog.runes import RUNE_ITEMS

__all__ = [
    "ARMORY_ITEMS",
    "CONSUMABLE_ITEMS",
    "EQUIPMENT_ITEMS",
    "MATERIAL_ITEMS",
    "RUNE_ITEMS",
]
