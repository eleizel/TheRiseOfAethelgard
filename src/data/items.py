"""Declarative item and equipment catalog aggregator."""

from __future__ import annotations

from typing import Final

from src.data.items_catalog import (
    ARMORY_ITEMS,
    CONSUMABLE_ITEMS,
    EQUIPMENT_ITEMS,
    MATERIAL_ITEMS,
    RUNE_ITEMS,
)
from src.data.story.sidequests_wave2_data import SIDEQUEST_W2_ITEMS
from src.data.story.sidequests_world_data import SIDEQUEST_WORLD_ITEMS
from src.entities.item_models import ItemDefinition, ItemType

ITEM_REGISTRY: Final[dict[str, ItemDefinition]] = {
    **CONSUMABLE_ITEMS,
    **EQUIPMENT_ITEMS,
    **ARMORY_ITEMS,
    **MATERIAL_ITEMS,
    **RUNE_ITEMS,
    **SIDEQUEST_W2_ITEMS,
    **SIDEQUEST_WORLD_ITEMS,
}

__all__ = ["ITEM_REGISTRY", "ItemDefinition", "ItemType"]
