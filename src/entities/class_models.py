"""Pure-domain character class archetype definition model."""

from __future__ import annotations

from dataclasses import dataclass, field

from src.entities.actor import Stats


@dataclass(frozen=True)
class ClassDefinition:
    id: str
    name: str
    description: str
    base_stats: Stats
    growth_per_level: Stats
    starting_abilities: list[str] = field(default_factory=list)
