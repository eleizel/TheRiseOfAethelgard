"""Player character entity model."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from src.core.math_utils import calculate_exp_threshold
from src.entities.actor import ActiveStatus, Stats

UPGRADE_STAT_MULTIPLIERS: dict[int, float] = {
    0: 1.0,
    1: 1.15,
    2: 1.30,
    3: 1.50,
}


def _scale_stat_bonus(bonus: Stats, mult: float) -> Stats:
    if mult == 1.0:
        return bonus
    return Stats(
        max_hp=int(round(bonus.max_hp * mult)),
        max_mp=int(round(bonus.max_mp * mult)),
        attack=int(round(bonus.attack * mult)),
        defense=int(round(bonus.defense * mult)),
        magic_attack=int(round(bonus.magic_attack * mult)),
        magic_defense=int(round(bonus.magic_defense * mult)),
        speed=int(round(bonus.speed * mult)),
        crit_chance=round(bonus.crit_chance * mult, 4),
    )


@dataclass
class Equipment:
    weapon: str | None = None
    armor: str | None = None
    accessory: str | None = None
    weapon_rune: str | None = None
    armor_rune: str | None = None
    weapon_upgrade_level: int = 0
    armor_upgrade_level: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "weapon": self.weapon,
            "armor": self.armor,
            "accessory": self.accessory,
            "weapon_rune": self.weapon_rune,
            "armor_rune": self.armor_rune,
            "weapon_upgrade_level": int(self.weapon_upgrade_level),
            "armor_upgrade_level": int(self.armor_upgrade_level),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Equipment:
        return cls(
            weapon=data.get("weapon"),
            armor=data.get("armor"),
            accessory=data.get("accessory"),
            weapon_rune=data.get("weapon_rune"),
            armor_rune=data.get("armor_rune"),
            weapon_upgrade_level=int(data.get("weapon_upgrade_level", 0)),
            armor_upgrade_level=int(data.get("armor_upgrade_level", 0)),
        )


@dataclass
class Character:
    id: str
    name: str
    class_id: str
    level: int = 1
    current_exp: int = 0
    current_hp: int = 100
    current_mp: int = 30
    base_stats: Stats = field(default_factory=Stats)
    equipment: Equipment = field(default_factory=Equipment)
    learned_abilities: list[str] = field(default_factory=list)
    skill_points: int = 0
    statuses: list[ActiveStatus] = field(default_factory=list)
    astral_resonance: int = 0
    fused_abilities: dict[str, dict[str, Any]] = field(default_factory=dict)

    @property
    def is_alive(self) -> bool:
        return self.current_hp > 0

    @property
    def effective_stats(self) -> Stats:
        """Combine base stats with all equipped items, upgrade tiers, and socketed runes."""
        from src.data.items import ITEM_REGISTRY

        total = self.base_stats
        slots = (
            (self.equipment.weapon, UPGRADE_STAT_MULTIPLIERS.get(self.equipment.weapon_upgrade_level, 1.0)),
            (self.equipment.armor, UPGRADE_STAT_MULTIPLIERS.get(self.equipment.armor_upgrade_level, 1.0)),
            (self.equipment.accessory, 1.0),
            (self.equipment.weapon_rune, 1.0),
            (self.equipment.armor_rune, 1.0),
        )
        for item_id, mult in slots:
            if item_id and item_id in ITEM_REGISTRY:
                item_def = ITEM_REGISTRY[item_id]
                if item_def.stat_bonus:
                    total = total.add(_scale_stat_bonus(item_def.stat_bonus, mult))
        return total

    @property
    def exp_to_next_level(self) -> int:
        return calculate_exp_threshold(self.level)

    def gain_exp(self, amount: int) -> list[int]:
        """Add EXP, apply class stat growth per level, and return levels gained."""
        if amount <= 0:
            return []

        from src.data.classes import CLASS_REGISTRY

        self.current_exp += amount
        levels_gained: list[int] = []
        class_def = CLASS_REGISTRY.get(self.class_id)

        while self.current_exp >= self.exp_to_next_level:
            self.current_exp -= self.exp_to_next_level
            self.level += 1
            self.skill_points += 1
            if class_def is not None:
                growth = class_def.growth_per_level
                self.base_stats = self.base_stats.add(growth)
                self.current_hp = min(self.effective_stats.max_hp, self.current_hp + growth.max_hp)
                self.current_mp = min(self.effective_stats.max_mp, self.current_mp + growth.max_mp)
            levels_gained.append(self.level)

        return levels_gained

    def heal(self, amount: int) -> int:
        """Restore HP up to effective max_hp. Returns amount actually healed."""
        effective_max = self.effective_stats.max_hp
        old_hp = self.current_hp
        self.current_hp = min(effective_max, self.current_hp + max(0, amount))
        return self.current_hp - old_hp

    def restore_mp(self, amount: int) -> int:
        """Restore MP up to effective max_mp. Returns amount actually restored."""
        effective_max = self.effective_stats.max_mp
        old_mp = self.current_mp
        self.current_mp = min(effective_max, self.current_mp + max(0, amount))
        return self.current_mp - old_mp

    def clear_negative_statuses(self) -> None:
        """Remove all negative status conditions from this character."""
        from src.entities.actor import NEGATIVE_STATUSES

        self.statuses = [s for s in self.statuses if s.status not in NEGATIVE_STATUSES]

    def take_damage(self, amount: int) -> int:
        """Apply damage clamped to 0. Returns damage taken."""
        actual = max(0, min(self.current_hp, amount))
        self.current_hp -= actual
        return actual

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "class_id": self.class_id,
            "level": self.level,
            "current_exp": self.current_exp,
            "current_hp": self.current_hp,
            "current_mp": self.current_mp,
            "base_stats": self.base_stats.to_dict(),
            "equipment": self.equipment.to_dict(),
            "learned_abilities": list(self.learned_abilities),
            "skill_points": self.skill_points,
            "astral_resonance": int(self.astral_resonance),
            "fused_abilities": {k: dict(v) for k, v in self.fused_abilities.items()},
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Character:
        return cls(
            id=data["id"],
            name=data["name"],
            class_id=data["class_id"],
            level=int(data.get("level", 1)),
            current_exp=int(data.get("current_exp", 0)),
            current_hp=int(data.get("current_hp", 100)),
            current_mp=int(data.get("current_mp", 30)),
            base_stats=Stats.from_dict(data.get("base_stats", {})),
            equipment=Equipment.from_dict(data.get("equipment", {})),
            learned_abilities=list(data.get("learned_abilities", [])),
            skill_points=int(data.get("skill_points", 0)),
            astral_resonance=max(0, min(100, int(data.get("astral_resonance", 0)))),
            fused_abilities={k: dict(v) for k, v in data.get("fused_abilities", {}).items()},
        )
