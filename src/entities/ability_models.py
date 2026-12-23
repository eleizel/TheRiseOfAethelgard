"""Pure-domain combat ability definition models."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto


class TargetScope(Enum):
    SINGLE_ENEMY = auto()
    ALL_ENEMIES = auto()
    SINGLE_ALLY = auto()
    ALL_ALLIES = auto()
    SELF = auto()


class AbilityElement(Enum):
    PHYSICAL = auto()
    FIRE = auto()
    FROST = auto()
    EARTH = auto()
    HOLY = auto()
    DARK = auto()
    HEAL = auto()


@dataclass(frozen=True)
class AbilityDefinition:
    id: str
    name: str
    description: str
    mp_cost: int
    scope: TargetScope
    element: AbilityElement
    power: int  # Base damage / heal amount
    accuracy: float = 1.0
    status_inflict: str | None = None
    status_chance: float = 0.0
    extra_statuses: tuple[tuple[str, float], ...] = ()
    cleanse_status: bool = False
    crit_bonus: float = 0.0
    bonus_vs_status: float = 0.0
    self_heal_power: int = 0
    self_status_inflict: str | None = None
    self_status_chance: float = 0.0
    is_fused: bool = False
    base_ability_id: str | None = None
    donor_ability_id: str | None = None
