"""Pure-domain elemental chemistry reactions between abilities and active statuses."""

from __future__ import annotations

from dataclasses import dataclass

from src.entities.ability_models import AbilityElement
from src.entities.actor import NEGATIVE_STATUSES, ActiveStatus, StatusType


@dataclass(frozen=True)
class ChemistryReaction:
    """Resolved elemental/status synergy triggered during combat execution."""

    name: str
    bonus_damage: int = 0
    inflict_status: StatusType | None = None
    inflict_duration: int = 1
    consume_status: StatusType | None = None
    extend_statuses: tuple[StatusType, ...] = ()
    message: str = ""


def evaluate_chemistry(
    element: AbilityElement,
    target_statuses: list[ActiveStatus],
    base_damage: int,
    applied_status: StatusType | None = None,
) -> ChemistryReaction | None:
    """Evaluate elemental and status reactions on a hit target."""
    active_types = {s.status for s in target_statuses}

    # 1. EARTH vs BURN -> Detonation
    if element == AbilityElement.EARTH and StatusType.BURN in active_types:
        bonus = max(8, int(round(base_damage * 0.45)))
        return ChemistryReaction(
            name="Detonation",
            bonus_damage=bonus,
            consume_status=StatusType.BURN,
            message=f"Detonation! (+{bonus} dmg)",
        )

    # 2. POISON + BLEED -> Virulent Blight
    if (
        (applied_status == StatusType.POISON and StatusType.BLEED in active_types)
        or (applied_status == StatusType.BLEED and StatusType.POISON in active_types)
    ):
        return ChemistryReaction(
            name="Virulent Blight",
            inflict_status=StatusType.WEAKEN,
            inflict_duration=2,
            extend_statuses=(StatusType.POISON, StatusType.BLEED),
            message="Virulent Blight! (Extended & Weaken)",
        )

    # 3. FROST vs VULNERABLE -> Shatter
    if element == AbilityElement.FROST and StatusType.VULNERABLE in active_types:
        bonus = max(6, int(round(base_damage * 0.30)))
        return ChemistryReaction(
            name="Shatter",
            bonus_damage=bonus,
            inflict_status=StatusType.STUN,
            inflict_duration=1,
            message=f"Shatter! (+{bonus} dmg & Stun)",
        )

    # 4. HOLY vs any negative status -> Solar Purge
    if element == AbilityElement.HOLY and any(st in NEGATIVE_STATUSES for st in active_types):
        bonus = max(6, int(round(base_damage * 0.25)))
        return ChemistryReaction(
            name="Solar Purge",
            bonus_damage=bonus,
            message=f"Solar Purge! (+{bonus} dmg)",
        )

    return None
