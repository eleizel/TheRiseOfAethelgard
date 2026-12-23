"""Pure-domain combat difficulty presets and modifiers."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Final


class DifficultyLevel(Enum):
    STORY = "story"
    CLASSIC = "classic"
    TACTICAL = "tactical"


@dataclass(frozen=True)
class DifficultyModifiers:
    enemy_hp_mult: float = 1.0
    enemy_damage_mult: float = 1.0
    player_damage_mult: float = 1.0
    exp_mult: float = 1.0
    gold_mult: float = 1.0


DIFFICULTY_PRESETS: Final[dict[DifficultyLevel, DifficultyModifiers]] = {
    DifficultyLevel.STORY: DifficultyModifiers(
        enemy_hp_mult=0.80,
        enemy_damage_mult=0.70,
        player_damage_mult=1.20,
        exp_mult=1.25,
        gold_mult=1.20,
    ),
    DifficultyLevel.CLASSIC: DifficultyModifiers(
        enemy_hp_mult=1.0,
        enemy_damage_mult=1.0,
        player_damage_mult=1.0,
        exp_mult=1.0,
        gold_mult=1.0,
    ),
    DifficultyLevel.TACTICAL: DifficultyModifiers(
        enemy_hp_mult=1.25,
        enemy_damage_mult=1.25,
        player_damage_mult=0.95,
        exp_mult=1.0,
        gold_mult=1.0,
    ),
}


def resolve_difficulty(value: str | DifficultyLevel | None) -> DifficultyLevel:
    if isinstance(value, DifficultyLevel):
        return value
    if isinstance(value, str):
        normalized = value.strip().lower()
        for level in DifficultyLevel:
            if level.value == normalized or level.name.lower() == normalized:
                return level
    return DifficultyLevel.CLASSIC


def get_difficulty_modifiers(value: str | DifficultyLevel | None) -> DifficultyModifiers:
    return DIFFICULTY_PRESETS[resolve_difficulty(value)]
