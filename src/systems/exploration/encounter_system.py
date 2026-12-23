"""Encounter manager handling hybrid random step encounters and visible elite entities."""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Any

from src.core.contracts import VictoryRewards
from src.core.events import AudioCue
from src.entities.enemy import Enemy, EnemyTier


@dataclass
class WanderingElite:
    """A visible monster patrolling the map."""
    id: str
    name: str
    x: float
    y: float
    radius: float = 16.0
    patrol_direction: int = 1
    speed: float = 20.0
    aggro_range: float = 64.0

    def update(self, dt: float, min_x: float, max_x: float) -> None:
        self.x += self.patrol_direction * self.speed * dt
        if self.x <= min_x:
            self.x = min_x
            self.patrol_direction = 1
        elif self.x >= max_x:
            self.x = max_x
            self.patrol_direction = -1

    def is_touching_player(self, px: float, py: float, touch_radius: float = 24.0) -> bool:
        dist_sq = (self.x - px) ** 2 + (self.y - py) ** 2
        return dist_sq <= touch_radius ** 2


class EncounterSystem:
    """Manages wild encounter step thresholds and elite encounters."""

    SAFE_ZONES = {
        "oakhaven_village",
        "oakhaven_village_main",
        "shop_interior_oakhaven",
        "armory_interior_oakhaven",
        "inn_interior_oakhaven",
        "townhall_interior_oakhaven",
        "amberfell_pass_north",
        "amberfell_town",
        "amberfell_inn_interior",
        "lyceum_courtyard",
        "broken_light_priory",
        "priory_chapel_interior",
        "lindenbrook_village",
        "rowan_mother_cottage",
        "capital_lower_district",
        "capital_safehouse_tavern",
        "armory_interior_amberfell",
        "shop_interior_amberfell",
        "armory_interior_priory",
        "shop_interior_priory",
        "armory_interior_capital",
        "shop_interior_capital",
        "royal_audience_hall",
        "aethelgard_coronation_hall",
    }

    def __init__(self, seed: int | None = None) -> None:
        self.rng = random.Random(seed)
        self.step_counter: float = 0.0
        self.min_steps_between_encounters: float = 180.0  # ~3 seconds of continuous movement
        self.encounter_rate: float = 0.006

    def record_movement(self, distance_pixels: float, map_id: str) -> bool:
        """Accumulate movement. Returns True if a wild combat encounter is triggered."""
        if map_id in self.SAFE_ZONES or distance_pixels <= 0.0:
            return False

        self.step_counter += distance_pixels
        if self.step_counter < self.min_steps_between_encounters:
            return False

        # Dice roll for encounter
        roll = self.rng.random()
        threshold = self.encounter_rate * (self.step_counter - self.min_steps_between_encounters) / 100.0
        if roll < threshold:
            self.step_counter = 0.0
            return True

        return False

    def reset_steps(self) -> None:
        self.step_counter = 0.0

    def get_danger_ratio(self, map_id: str) -> float:
        """Return encounter danger gauge ratio (0.0 in safe zones, 0.0..1.0 in wild zones)."""
        if map_id in self.SAFE_ZONES:
            return 0.0
        scale = max(1.0, self.min_steps_between_encounters * 2.5)
        return max(0.0, min(1.0, self.step_counter / scale))


def can_auto_win_encounter(
    party: Any,
    enemies: list[Enemy],
    auto_victory_enabled: bool = True,
    level_gap: float = 6.0,
) -> bool:
    """Return True if encounter qualifies for instant Auto-Victory.

    Astral-injected enemies, Elites, and Bosses NEVER trigger Auto-Victory.
    """
    if not auto_victory_enabled or not enemies:
        return False
    if any(e.tier in (EnemyTier.ELITE, EnemyTier.BOSS) or e.is_astral_injection for e in enemies):
        return False
    return max(e.level for e in enemies) <= (party.average_active_level - level_gap)


def resolve_auto_victory(
    session: Any,
    enemies: list[Enemy],
    rng: random.Random | None = None,
    reserve_ratio: float = 0.60,
) -> VictoryRewards:
    """Grant 100% EXP (with reserve share), gold, loot drops, and quest credit without entering CombatView."""
    gen = rng or session.rng
    total_exp = sum(e.exp_reward for e in enemies)
    total_gold = sum(e.gold_reward for e in enemies)
    session.party.gold += total_gold

    survivors = [m for m in session.party.active_members if m.is_alive]
    exp_per_member = total_exp // max(1, len(survivors))
    level_ups: dict[str, list[int]] = {}
    for member in survivors:
        leveled = member.gain_exp(exp_per_member)
        if leveled:
            level_ups[member.name] = leveled

    reserve_exp = int(round(exp_per_member * reserve_ratio)) if session.party.reserve_members else 0
    if reserve_exp > 0:
        for res_member in session.party.reserve_members:
            leveled = res_member.gain_exp(reserve_exp)
            if leveled:
                level_ups[res_member.name] = leveled

    dropped_items: list[str] = []
    for enemy in enemies:
        session.quest_manager.on_enemy_defeated(enemy.sprite_id or enemy.id)
        for item_id, chance in enemy.loot_drops:
            if gen.random() < chance:
                session.party.add_item(item_id, 1)
                dropped_items.append(item_id)
    session.quest_manager.on_inventory_changed(session.party)
    from src.systems.codex.codex_service import CodexService

    CodexService.record_enemies_defeated(session, [e.sprite_id or e.id for e in enemies])
    session.event_bus.emit_audio(AudioCue.VICTORY)
    return VictoryRewards(
        total_exp=total_exp,
        exp_per_member=exp_per_member,
        reserve_exp=reserve_exp,
        total_gold=total_gold,
        dropped_items=dropped_items,
        level_ups=level_ups,
    )


def open_chest_trigger(session: Any, trigger: Any) -> tuple[bool, str]:
    """Open a persistent chest trigger, storing its ID in session & party state."""
    opened_set = set(getattr(session, "opened_chests", [])) | set(
        getattr(session.party, "opened_chests", [])
    )
    if trigger.id in opened_set:
        return False, "This chest is already empty."

    parts: list[str] = []
    chest_item_id = getattr(trigger, "chest_item_id", None)
    chest_qty = int(getattr(trigger, "chest_qty", 1) or 1)
    chest_gold = int(getattr(trigger, "chest_gold", 0) or 0)

    if chest_item_id:
        session.party.add_item(chest_item_id, max(1, chest_qty))
        parts.append(f"{chest_qty}x {chest_item_id.replace('_', ' ').title()}")
    if chest_gold > 0:
        session.party.gold += chest_gold
        parts.append(f"{chest_gold} G")

    opened_set.add(trigger.id)
    session.opened_chests = sorted(opened_set)
    session.party.opened_chests = sorted(opened_set)
    session.quest_manager.on_inventory_changed(session.party)
    session.event_bus.emit_audio(AudioCue.CHEST)

    reward_text = ", ".join(parts) if parts else "nothing inside"
    return True, f"Opened chest: received {reward_text}!"
