"""Pure-domain item and equipment definition models."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto

from src.entities.actor import Stats


class ItemType(Enum):
    CONSUMABLE = auto()
    WEAPON = auto()
    ARMOR = auto()
    ACCESSORY = auto()
    MATERIAL = auto()


@dataclass(frozen=True)
class ItemDefinition:
    id: str
    name: str
    description: str
    item_type: ItemType
    value: int = 10
    stat_bonus: Stats | None = None
    heal_hp: int = 0
    heal_mp: int = 0
    cleanse_status: bool = False
    revive: bool = False
    tier: int = 0
    shop_category: str | None = None
    sellable: bool = True
    target_all_allies: bool = False
    revive_hp_ratio: float = 0.40
    apply_status: str | None = None
    apply_status_duration: int = 3
    apply_status_magnitude: int = 0
