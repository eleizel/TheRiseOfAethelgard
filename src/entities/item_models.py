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
    RUNE = auto()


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
    on_hit_status: tuple[tuple[str, float], ...] = ()
    status_immunities: tuple[str, ...] = ()
    passive_statuses: tuple[str, ...] = ()
    on_hit_received_status: tuple[tuple[str, float], ...] = ()
    rune_slot: str | None = None  # "weapon" | "armor" for ItemType.RUNE


def format_item_special_effects(item: ItemDefinition) -> list[str]:
    """Return human-readable special effect strings for equipment tooltips/details."""
    effects: list[str] = []
    for st_name, chance in item.on_hit_status:
        pct = int(round(chance * 100))
        effects.append(f"On Hit: {pct}% {st_name.replace('_', ' ').title()}")
    if item.status_immunities:
        names = ", ".join(s.replace("_", " ").title() for s in item.status_immunities)
        effects.append(f"Immune: {names}")
    for st_name in item.passive_statuses:
        effects.append(f"Passive: {st_name.replace('_', ' ').title()}")
    for st_name, chance in item.on_hit_received_status:
        pct = int(round(chance * 100))
        effects.append(f"On Hit Received: {pct}% {st_name.replace('_', ' ').title()}")
    return effects
