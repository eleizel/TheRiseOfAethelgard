"""Classic 4-member round-based combat engine with turn initiative and formulas."""

from __future__ import annotations

import random
from dataclasses import dataclass
from enum import Enum, auto
from typing import Any

from src.core.events import AudioCue, EventBus, StatusAppliedEvent
from src.core.math_utils import calculate_damage
from src.data.abilities import ABILITY_REGISTRY, AbilityElement, TargetScope
from src.data.items import ITEM_REGISTRY
from src.entities.actor import (
    NEGATIVE_STATUSES,
    ActiveStatus,
    StatusType,
    resolve_status_type,
)
from src.entities.character import Character
from src.entities.enemy import Enemy, EnemyTier
from src.entities.party import Party
from src.systems.combat.action import ActionType, CombatAction


class CombatPhase(Enum):
    COMMAND_INPUT = auto()
    ACTION_EXECUTION = auto()
    VICTORY = auto()
    DEFEAT = auto()
    ESCAPED = auto()


@dataclass(frozen=True)
class TurnOrderEntry:
    actor_id: str
    name: str
    is_player: bool
    speed: float
    is_defending: bool = False


@dataclass
class ActionResult:
    source_name: str
    action_name: str
    target_names: list[str]
    damage_dealt: list[int]
    healing_dealt: list[int]
    is_crit: bool
    status_applied: str | None
    message: str
    ability_id: str | None = None
    target_ids: list[str] | None = None
    weakness_hit: bool = False
    resistance_hit: bool = False
    is_telegraphed: bool = False


class RoundCombat:
    """Manages full lifecycle of a 4-member party turn-based combat encounter."""

    def __init__(
        self,
        party: Party,
        enemies: list[Enemy],
        event_bus: EventBus | None = None,
        seed: int | None = None,
    ) -> None:
        self.party = party
        self.enemies = enemies
        self.event_bus = event_bus or EventBus()
        self.rng = random.Random(seed)

        self.phase = CombatPhase.COMMAND_INPUT
        self.round_number = 1
        self.current_party_idx = 0
        self.pending_player_actions: list[CombatAction] = []
        self.action_queue: list[CombatAction] = []
        self.defending_actors: set[str] = set()
        self.telegraphed_actions: dict[str, str] = {}
        self.boss_phase2_triggered: set[str] = set()

        self.victory_rewards: dict[str, Any] = {}
        self.last_action_result: ActionResult | None = None
        self.combat_log: list[str] = [f"Battle began against {', '.join(e.name for e in self.enemies)}!"]

    @property
    def living_party(self) -> list[Character]:
        return [m for m in self.party.active_members if m.is_alive]

    @property
    def living_enemies(self) -> list[Enemy]:
        return [e for e in self.enemies if e.is_alive]

    @property
    def active_input_character(self) -> Character | None:
        living = self.living_party
        if 0 <= self.current_party_idx < len(living):
            return living[self.current_party_idx]
        return None

    def queue_player_action(self, action: CombatAction) -> bool:
        """Queue action for active input character and advance to next party member."""
        if self.phase != CombatPhase.COMMAND_INPUT:
            return False

        living = self.living_party
        if not living:
            self.phase = CombatPhase.DEFEAT
            return False

        self.pending_player_actions.append(action)
        self.current_party_idx += 1

        # If all living party members have inputted commands, begin execution!
        if self.current_party_idx >= len(living):
            self.start_round_execution()

        return True

    def cancel_last_player_action(self) -> bool:
        """Step back to previous party member to re-select actions."""
        if self.phase != CombatPhase.COMMAND_INPUT or self.current_party_idx <= 0:
            return False

        self.current_party_idx -= 1
        if self.pending_player_actions:
            self.pending_player_actions.pop()
        return True

    def start_round_execution(self) -> None:
        """Roll enemy AI and assemble speed-ordered round action queue."""
        self.phase = CombatPhase.ACTION_EXECUTION
        self.defending_actors.clear()
        all_actions: list[CombatAction] = list(self.pending_player_actions)

        # Roll Enemy Actions
        living_party = self.living_party
        for enemy in self.living_enemies:
            if not living_party:
                break

            chosen_ability, target, is_telegraphed = self._choose_enemy_action(enemy, living_party)
            act_type = ActionType.ABILITY if chosen_ability != "basic_attack" else ActionType.ATTACK

            all_actions.append(
                CombatAction(
                    actor_id=enemy.id,
                    is_player=False,
                    action_type=act_type,
                    target_id=target.id,
                    ability_id=chosen_ability,
                    speed_initiative=float(self._effective_speed(enemy) + self.rng.uniform(-1.0, 1.0)),
                    is_telegraphed=is_telegraphed,
                )
            )

        # Calculate initiative for player actions
        for act in all_actions:
            if act.is_player:
                char = next((c for c in self.party.active_members if c.id == act.actor_id), None)
                speed = self._effective_speed(char) if char else 10.0
                act.speed_initiative = float(speed + self.rng.uniform(-1.0, 1.0))
                # Defend priority
                if act.action_type == ActionType.DEFEND:
                    act.speed_initiative += 100.0

        # Sort descending by initiative speed
        all_actions.sort(key=lambda a: a.speed_initiative, reverse=True)
        self.action_queue = all_actions

    def _choose_enemy_action(
        self, enemy: Enemy, living_party: list[Character]
    ) -> tuple[str, Character, bool]:
        """Tier-aware tactical enemy AI with Boss Phase 2 and telegraphed heavy strikes."""
        usable = [ab for ab in enemy.abilities if ab in ABILITY_REGISTRY]
        if not usable:
            usable = ["basic_attack"]

        # 1. Execute previously telegraphed strike
        if enemy.id in self.telegraphed_actions:
            tele_ab = self.telegraphed_actions.pop(enemy.id)
            target = min(living_party, key=lambda c: c.current_hp)
            return tele_ab, target, True

        # 2. Boss Phase 2 & Telegraphing
        if enemy.tier == EnemyTier.BOSS:
            entering_p2 = (
                enemy.current_hp <= enemy.stats.max_hp * 0.5
                and enemy.id not in self.boss_phase2_triggered
            )
            if entering_p2:
                self.boss_phase2_triggered.add(enemy.id)
                self._apply_status(enemy, StatusType.ATTACK_UP, duration=2, magnitude=0)
                self.combat_log.append(f"{enemy.name} unleashes its true fury! (Phase 2)")

            heavy_candidates = [
                ab_id
                for ab_id in usable
                if ab_id != "basic_attack"
                and (
                    ABILITY_REGISTRY[ab_id].scope == TargetScope.ALL_ENEMIES
                    or ABILITY_REGISTRY[ab_id].power >= 18
                )
            ]
            if heavy_candidates and (entering_p2 or self.round_number % 3 == 0):
                heavy_candidates.sort(
                    key=lambda aid: (
                        1 if ABILITY_REGISTRY[aid].scope == TargetScope.ALL_ENEMIES else 0,
                        ABILITY_REGISTRY[aid].power,
                    ),
                    reverse=True,
                )
                self.telegraphed_actions[enemy.id] = heavy_candidates[0]
                return "__telegraph__", living_party[0], False

        # 3. Target selection: Elites/Bosses finish low-HP allies; others pick weighted
        low_hp = [c for c in living_party if c.current_hp < max(1, c.effective_stats.max_hp * 0.30)]
        if enemy.tier in (EnemyTier.ELITE, EnemyTier.BOSS) and low_hp and self.rng.random() < 0.70:
            target = min(low_hp, key=lambda c: c.current_hp)
        else:
            target = self.rng.choice(living_party)

        # 4. Ability selection: Elites heal/buff when <50% HP; avoid redundant status inflictions
        if enemy.tier == EnemyTier.ELITE and enemy.current_hp <= enemy.stats.max_hp * 0.5:
            support_abs = [
                ab_id
                for ab_id in usable
                if ABILITY_REGISTRY[ab_id].element == AbilityElement.HEAL
                or ABILITY_REGISTRY[ab_id].scope in (TargetScope.SELF, TargetScope.ALL_ALLIES)
            ]
            if support_abs and self.rng.random() < 0.65:
                return self.rng.choice(support_abs), target, False

        non_basic = [ab_id for ab_id in usable if ab_id != "basic_attack"]
        if non_basic:
            target_statuses = {s.status for s in target.statuses}
            fresh = [
                ab_id
                for ab_id in non_basic
                if (st := resolve_status_type(ABILITY_REGISTRY[ab_id].status_inflict)) is None
                or st not in target_statuses
            ]
            pool = fresh or non_basic
            if self.rng.random() < 0.68:
                return self.rng.choice(pool), target, False

        return ("basic_attack" if "basic_attack" in usable else usable[0]), target, False

    def step_next_action(self) -> ActionResult | None:
        """Resolve the next pending action in the round queue."""
        if self.phase != CombatPhase.ACTION_EXECUTION:
            return None

        while self.action_queue:
            action = self.action_queue.pop(0)
            res = self._execute_action(action)
            if res:
                self.last_action_result = res
                self.combat_log.append(res.message)
                self._check_battle_end()
                return res

        # Round completed
        self._end_of_round_cleanup()
        return None

    def _execute_action(self, action: CombatAction) -> ActionResult | None:
        actor: Character | Enemy | None = None
        if action.is_player:
            actor = next((c for c in self.party.active_members if c.id == action.actor_id), None)
        else:
            actor = next((e for e in self.enemies if e.id == action.actor_id), None)

        if not actor or not actor.is_alive:
            return None  # Actor was KO'd before turn

        source_name = actor.name

        # 0. Stun Check
        if self._has_status(actor, StatusType.STUN):
            if not action.is_player and actor.id in self.telegraphed_actions:
                self.telegraphed_actions.pop(actor.id, None)
                return ActionResult(
                    source_name=source_name,
                    action_name="Stunned",
                    target_names=[],
                    damage_dealt=[],
                    healing_dealt=[],
                    is_crit=False,
                    status_applied=None,
                    message=f"{source_name} is stunned — its charged attack was interrupted!",
                )
            return ActionResult(
                source_name=source_name,
                action_name="Stunned",
                target_names=[],
                damage_dealt=[],
                healing_dealt=[],
                is_crit=False,
                status_applied=None,
                message=f"{source_name} is stunned and cannot move!",
            )

        # 0b. Telegraphed Charge Turn
        if action.ability_id == "__telegraph__":
            charged_id = self.telegraphed_actions.get(actor.id, "")
            charged_ab = ABILITY_REGISTRY.get(charged_id)
            ab_name = charged_ab.name if charged_ab else "a devastating strike"
            return ActionResult(
                source_name=source_name,
                action_name="Charging",
                target_names=[],
                damage_dealt=[],
                healing_dealt=[],
                is_crit=False,
                status_applied=None,
                message=f"! {source_name} is charging {ab_name}! Brace yourselves!",
            )

        # 1. Defend Action
        if action.action_type == ActionType.DEFEND:
            self.defending_actors.add(actor.id)
            self.event_bus.emit_audio(AudioCue.DEFEND)
            return ActionResult(
                source_name=source_name,
                action_name="Defend",
                target_names=[source_name],
                damage_dealt=[],
                healing_dealt=[],
                is_crit=False,
                status_applied=None,
                message=f"{source_name} takes a defensive stance!",
            )

        # 2. Flee Action
        if action.action_type == ActionType.FLEE:
            has_boss = any(e.tier in (EnemyTier.BOSS, EnemyTier.ELITE) for e in self.living_enemies)
            if has_boss:
                return ActionResult(
                    source_name=source_name,
                    action_name="Flee",
                    target_names=[],
                    damage_dealt=[],
                    healing_dealt=[],
                    is_crit=False,
                    status_applied=None,
                    message="Cannot flee from an elite or boss encounter!",
                )
            if self.rng.random() < 0.65:
                self.phase = CombatPhase.ESCAPED
                self._clear_party_statuses()
                self.event_bus.emit_audio(AudioCue.DOOR)
                return ActionResult(
                    source_name=source_name,
                    action_name="Flee",
                    target_names=[],
                    damage_dealt=[],
                    healing_dealt=[],
                    is_crit=False,
                    status_applied=None,
                    message="The party successfully escaped!",
                )
            else:
                return ActionResult(
                    source_name=source_name,
                    action_name="Flee",
                    target_names=[],
                    damage_dealt=[],
                    healing_dealt=[],
                    is_crit=False,
                    status_applied=None,
                    message="Failed to escape!",
                )

        # 3. Item Action
        if action.action_type == ActionType.ITEM and action.item_id:
            item_def = ITEM_REGISTRY.get(action.item_id)
            if item_def and item_def.target_all_allies:
                targets = list(self.living_party)
            elif item_def and item_def.revive:
                ko_allies = [c for c in self.party.active_members if not c.is_alive]
                chosen = next((c for c in ko_allies if c.id == action.target_id), ko_allies[0] if ko_allies else None)
                targets = [chosen] if chosen else []
            else:
                chosen = next(
                    (c for c in self.living_party if c.id == action.target_id),
                    self.living_party[0] if self.living_party else None,
                )
                targets = [chosen] if chosen else []

            if not targets or not self.party.remove_item(action.item_id, 1):
                return None

            item_name = item_def.name if item_def else action.item_id.replace("_", " ").title()
            effects: list[str] = []
            heals: list[int] = []
            applied_status: str | None = None

            for t in targets:
                t_heal = 0
                if item_def and item_def.revive and not t.is_alive:
                    ratio = getattr(item_def, "revive_hp_ratio", 0.40)
                    revive_hp = max(1, int(t.effective_stats.max_hp * ratio))
                    t.current_hp = revive_hp
                    t_heal = revive_hp
                    if f"revived with {revive_hp} HP" not in effects:
                        effects.append(f"revived with {revive_hp} HP")
                elif item_def and item_def.heal_hp > 0:
                    t_heal = t.heal(item_def.heal_hp)
                    if not item_def.target_all_allies or not effects:
                        effects.append(f"+{t_heal} HP")
                elif not item_def:
                    heal_val = 60 if action.item_id == "healing_poultice" else 30
                    t_heal = t.heal(heal_val)
                    effects.append(f"+{t_heal} HP")

                if t_heal > 0:
                    heals.append(t_heal)

                if item_def and item_def.heal_mp > 0:
                    actual_mp = t.restore_mp(item_def.heal_mp)
                    if not item_def.target_all_allies or f"+{actual_mp} MP" not in effects:
                        effects.append(f"+{actual_mp} MP")

                if item_def and item_def.cleanse_status:
                    before = len(t.statuses)
                    t.statuses = [s for s in t.statuses if s.status not in NEGATIVE_STATUSES]
                    removed = before - len(t.statuses)
                    if removed > 0 and "cleansed statuses" not in effects:
                        effects.append("cleansed statuses")

                if item_def and item_def.apply_status:
                    st_type = resolve_status_type(item_def.apply_status)
                    if st_type is not None:
                        self._apply_status(
                            t,
                            st_type,
                            duration=item_def.apply_status_duration,
                            magnitude=item_def.apply_status_magnitude,
                        )
                        applied_status = st_type.name
                        st_label = st_type.name.replace("_", " ").title()
                        if st_label not in effects:
                            effects.append(st_label)

            self.event_bus.emit_audio(AudioCue.HEAL)
            effect_str = ", ".join(effects) if effects else "used"
            target_desc = "the party" if (item_def and item_def.target_all_allies) else targets[0].name
            return ActionResult(
                source_name=source_name,
                action_name=item_name,
                target_names=[t.name for t in targets],
                damage_dealt=[],
                healing_dealt=heals,
                is_crit=False,
                status_applied=applied_status,
                message=f"{source_name} used {item_name} on {target_desc} ({effect_str})!",
            )

        # 4. Attack or Ability
        ability_id = action.ability_id or "basic_attack"
        ability = ABILITY_REGISTRY.get(ability_id, ABILITY_REGISTRY["basic_attack"])

        # Check MP for player
        if action.is_player and isinstance(actor, Character):
            if actor.current_mp < ability.mp_cost:
                ability = ABILITY_REGISTRY["basic_attack"]
            else:
                actor.current_mp -= ability.mp_cost

        # Determine Targets
        targets = self._resolve_targets(action, ability)
        if not targets:
            return None

        damages: list[int] = []
        heals: list[int] = []
        target_names: list[str] = [t.name for t in targets]
        has_crit = False
        weakness_hit = False
        resistance_hit = False
        applied_status: str | None = None
        missed_all = False

        actor_stats = actor.effective_stats if isinstance(actor, Character) else actor.stats
        raw_stat = float(actor_stats.attack)
        raw_mag = float(actor_stats.magic_attack)
        crit_rate = actor_stats.crit_chance + ability.crit_bonus

        if self._has_status(actor, StatusType.ATTACK_UP):
            raw_stat *= 1.35
            raw_mag *= 1.35
        if self._has_status(actor, StatusType.CRIT_UP):
            crit_rate = min(1.0, crit_rate + 0.20)
        if self._has_status(actor, StatusType.WEAKEN):
            raw_stat *= 0.70
            raw_mag *= 0.70

        status_specs: list[tuple[StatusType, float]] = []
        primary_st = resolve_status_type(ability.status_inflict)
        if primary_st is not None:
            status_specs.append((primary_st, ability.status_chance))
        for raw_extra, extra_chance in ability.extra_statuses:
            extra_st = resolve_status_type(raw_extra)
            if extra_st is not None:
                status_specs.append((extra_st, extra_chance))

        is_blinded = self._has_status(actor, StatusType.BLIND)

        is_support = ability.element == AbilityElement.HEAL or ability.scope in (
            TargetScope.SINGLE_ALLY,
            TargetScope.ALL_ALLIES,
            TargetScope.SELF,
        )

        for target in targets:
            if is_support:
                actual = 0
                if ability.cleanse_status:
                    target.statuses = [s for s in target.statuses if s.status not in NEGATIVE_STATUSES]
                if ability.element == AbilityElement.HEAL and ability.power > 0 and isinstance(target, Character):
                    heal_amt = int(ability.power + raw_mag * 0.8)
                    actual = target.heal(heal_amt)
                heals.append(actual)

                for st_type, st_chance in status_specs:
                    if self.rng.random() < st_chance:
                        if st_type == StatusType.REGEN:
                            mag = max(8, int(raw_mag * 0.4))
                        elif st_type == StatusType.SHIELD:
                            mag = max(18, int(raw_mag * 1.4))
                        else:
                            mag = 0
                        self._apply_status(target, st_type, duration=3, magnitude=mag)
                        applied_status = st_type.name
            else:
                if is_blinded and ability.id != "aimed_shot" and self.rng.random() < 0.45:
                    damages.append(0)
                    continue

                t_stats = target.effective_stats if isinstance(target, Character) else target.stats
                is_physical = ability.element == AbilityElement.PHYSICAL
                target_def = float(t_stats.defense if is_physical else t_stats.magic_defense)
                if target.id in self.defending_actors:
                    target_def *= 1.6
                if is_physical and self._has_status(target, StatusType.DEFENSE_UP):
                    target_def *= 1.4
                elif not is_physical and self._has_status(target, StatusType.DEFENSE_UP):
                    target_def *= 1.25
                if not is_physical and self._has_status(target, StatusType.MAGIC_DEFENSE_UP):
                    target_def *= 1.45
                if self._has_status(target, StatusType.VULNERABLE):
                    target_def *= 0.65

                elem_mult = self._get_element_multiplier(ability.element.name, target)
                if isinstance(target, Enemy):
                    enemy_key = target.sprite_id or target.id
                    if elem_mult > 1.0:
                        weakness_hit = True
                        self.party.record_enemy_affinity(enemy_key, ability.element.name, is_weakness=True)
                    elif elem_mult < 1.0:
                        resistance_hit = True
                        self.party.record_enemy_affinity(enemy_key, ability.element.name, is_weakness=False)
                is_crit = self.rng.random() < min(1.0, crit_rate)
                if is_crit:
                    has_crit = True

                raw_dmg = int(ability.power + (raw_stat if is_physical else raw_mag) * 0.9)
                if action.is_telegraphed:
                    raw_dmg = int(raw_dmg * 1.35)
                if ability.bonus_vs_status > 0.0 and any(
                    s.status in NEGATIVE_STATUSES for s in target.statuses
                ):
                    raw_dmg = int(raw_dmg * (1.0 + ability.bonus_vs_status))
                dmg = calculate_damage(
                    raw_dmg=raw_dmg,
                    defense=int(target_def),
                    elemental_multiplier=elem_mult,
                    is_crit=is_crit,
                    rng=self.rng,
                )
                if action.is_telegraphed and target.id in self.defending_actors:
                    dmg = max(1, int(dmg * 0.65))

                # Absorb damage with SHIELD status if active
                shield_st = next((s for s in target.statuses if s.status == StatusType.SHIELD), None)
                if shield_st and shield_st.magnitude > 0 and dmg > 0:
                    absorbed = min(dmg, shield_st.magnitude)
                    shield_st.magnitude -= absorbed
                    dmg -= absorbed
                    if shield_st.magnitude <= 0:
                        target.statuses = [s for s in target.statuses if s is not shield_st]

                actual_dmg = target.take_damage(dmg)
                damages.append(actual_dmg)

                # Reflect 25% damage back when target has THORNS active
                if actual_dmg > 0 and actor.is_alive and self._has_status(target, StatusType.THORNS):
                    thorns_dmg = max(1, int(actual_dmg * 0.25))
                    actor.take_damage(thorns_dmg)

                # Check status application(s)
                for st_type, st_chance in status_specs:
                    if self.rng.random() < st_chance:
                        dur = 2 if st_type == StatusType.STUN else 3
                        self._apply_status(target, st_type, duration=dur, magnitude=max(4, dmg // 3))
                        applied_status = st_type.name

        if not is_support and damages and all(d == 0 for d in damages) and is_blinded:
            missed_all = True

        # Audio cue
        if any(h > 0 for h in heals):
            self.event_bus.emit_audio(AudioCue.HEAL)
        elif has_crit:
            self.event_bus.emit_audio(AudioCue.CRIT)
        else:
            self.event_bus.emit_audio(AudioCue.HIT)

        # Format message
        status_suffix = f" ({applied_status.replace('_', ' ').title()}!)" if applied_status else ""
        if is_support:
            total_heal = sum(heals)
            if total_heal > 0:
                msg = f"{source_name} casts {ability.name} healing {', '.join(target_names)} for {total_heal} HP!{status_suffix}"
            else:
                msg = f"{source_name} uses {ability.name} on {', '.join(target_names)}!{status_suffix}"
        elif missed_all:
            msg = f"{source_name} is blinded and {ability.name} missed {', '.join(target_names)}!"
        else:
            crit_str = " (Critical Hit!)" if has_crit else ""
            aff_str = " (Weakness!)" if weakness_hit else (" (Resisted)" if resistance_hit else "")
            msg = f"{source_name} uses {ability.name} on {', '.join(target_names)} dealing {sum(damages)} damage{crit_str}{aff_str}!{status_suffix}"

        return ActionResult(
            source_name=source_name,
            action_name=ability.name,
            target_names=target_names,
            damage_dealt=damages,
            healing_dealt=heals,
            is_crit=has_crit,
            status_applied=applied_status,
            message=msg,
            ability_id=ability.id,
            target_ids=[target.id for target in targets],
            weakness_hit=weakness_hit,
            resistance_hit=resistance_hit,
            is_telegraphed=action.is_telegraphed,
        )

    def _resolve_targets(self, action: CombatAction, ability) -> list[Character | Enemy]:
        living_party = self.living_party
        living_enemies = self.living_enemies

        if action.is_player:
            if ability.scope == TargetScope.SELF:
                actor = next((c for c in living_party if c.id == action.actor_id), None)
                return [actor] if actor else []
            elif ability.scope == TargetScope.SINGLE_ENEMY:
                target = next((e for e in living_enemies if e.id == action.target_id), living_enemies[0] if living_enemies else None)
                return [target] if target else []
            elif ability.scope == TargetScope.ALL_ENEMIES:
                return list(living_enemies)
            elif ability.scope == TargetScope.SINGLE_ALLY:
                target = next((c for c in living_party if c.id == action.target_id), living_party[0] if living_party else None)
                return [target] if target else []
            elif ability.scope == TargetScope.ALL_ALLIES:
                return list(living_party)
        else:
            # Enemy targeting player or self
            if ability.scope == TargetScope.SELF:
                actor = next((e for e in living_enemies if e.id == action.actor_id), None)
                return [actor] if actor else []
            elif ability.scope == TargetScope.SINGLE_ENEMY:
                target = next((c for c in living_party if c.id == action.target_id), living_party[0] if living_party else None)
                return [target] if target else []
            elif ability.scope == TargetScope.ALL_ENEMIES:
                return list(living_party)
            elif ability.scope == TargetScope.SINGLE_ALLY:
                actor = next((e for e in living_enemies if e.id == action.actor_id), None)
                return [actor] if actor else []
            elif ability.scope == TargetScope.ALL_ALLIES:
                return list(living_enemies)

        return []

    def _get_element_multiplier(self, element_name: str, target: Character | Enemy) -> float:
        if isinstance(target, Enemy):
            if element_name in target.weaknesses:
                return 1.6
            if element_name in target.resistances:
                return 0.5
        return 1.0

    def _has_status(self, actor: Character | Enemy, status_type: StatusType) -> bool:
        return any(s.status == status_type for s in actor.statuses)

    def _effective_speed(self, actor: Character | Enemy) -> float:
        base_spd = float(actor.effective_stats.speed if isinstance(actor, Character) else actor.stats.speed)
        if self._has_status(actor, StatusType.SPEED_UP):
            base_spd *= 1.40
        return base_spd

    def get_turn_order_preview(self) -> list[TurnOrderEntry]:
        """Return ordered turn entries for the current round (preview or remaining queue)."""
        if self.phase == CombatPhase.ACTION_EXECUTION:
            entries: list[TurnOrderEntry] = []
            for act in self.action_queue:
                if act.is_player:
                    actor = next((c for c in self.living_party if c.id == act.actor_id), None)
                else:
                    actor = next((e for e in self.living_enemies if e.id == act.actor_id), None)
                if actor is None:
                    continue
                entries.append(
                    TurnOrderEntry(
                        actor_id=actor.id,
                        name=actor.name,
                        is_player=act.is_player,
                        speed=self._effective_speed(actor),
                        is_defending=act.action_type == ActionType.DEFEND,
                    )
                )
            return entries

        defending_ids = {
            a.actor_id
            for a in self.pending_player_actions
            if a.is_player and a.action_type == ActionType.DEFEND
        }
        sortable: list[tuple[float, bool, TurnOrderEntry]] = []
        for c in self.living_party:
            spd = self._effective_speed(c)
            is_def = c.id in defending_ids
            sortable.append(
                (
                    spd + (100.0 if is_def else 0.0),
                    True,
                    TurnOrderEntry(
                        actor_id=c.id,
                        name=c.name,
                        is_player=True,
                        speed=spd,
                        is_defending=is_def,
                    ),
                )
            )
        for e in self.living_enemies:
            spd = self._effective_speed(e)
            sortable.append(
                (
                    spd,
                    False,
                    TurnOrderEntry(
                        actor_id=e.id,
                        name=e.name,
                        is_player=False,
                        speed=spd,
                        is_defending=False,
                    ),
                )
            )
        sortable.sort(key=lambda item: (item[0], item[1]), reverse=True)
        return [item[2] for item in sortable]

    def _apply_status(
        self,
        target: Character | Enemy,
        status_type: StatusType,
        duration: int,
        magnitude: int = 0,
    ) -> None:
        for existing in target.statuses:
            if existing.status == status_type:
                existing.duration = max(existing.duration, duration)
                existing.magnitude = max(existing.magnitude, magnitude)
                break
        else:
            target.statuses.append(ActiveStatus(status=status_type, duration=duration, magnitude=magnitude))
        self.event_bus.emit(
            StatusAppliedEvent(
                target_id=target.id,
                status_id=status_type.name.lower(),
                status_name=status_type.name.replace("_", " ").title(),
                duration=duration,
            )
        )

    def _clear_party_statuses(self) -> None:
        for member in self.party.active_members:
            member.statuses.clear()

    def _end_of_round_cleanup(self) -> None:
        """Apply DoT/HoT ticks, status duration countdowns, and reset for next round."""
        # Tick Party Statuses
        for char in self.living_party:
            for st in list(char.statuses):
                if st.status in (StatusType.POISON, StatusType.BLEED, StatusType.BURN):
                    default_dmg = 7 if st.status == StatusType.BURN else 6
                    dmg = max(1, st.magnitude or default_dmg)
                    char.take_damage(dmg)
                    self.combat_log.append(f"{char.name} suffers {dmg} {st.status.name.lower()} damage!")
                elif st.status == StatusType.REGEN:
                    heal_amt = max(1, st.magnitude or 12)
                    actual = char.heal(heal_amt)
                    if actual > 0:
                        self.combat_log.append(f"{char.name} regenerates {actual} HP!")
                st.duration -= 1
                if st.duration <= 0:
                    char.statuses.remove(st)

        # Tick Enemy Statuses
        for enemy in self.living_enemies:
            for st in list(enemy.statuses):
                if st.status in (StatusType.POISON, StatusType.BLEED, StatusType.BURN):
                    default_dmg = 9 if st.status == StatusType.BURN else 8
                    dmg = max(1, st.magnitude or default_dmg)
                    enemy.take_damage(dmg)
                    self.combat_log.append(f"{enemy.name} suffers {dmg} {st.status.name.lower()} damage!")
                elif st.status == StatusType.REGEN:
                    heal_amt = max(1, st.magnitude or 12)
                    old_hp = enemy.current_hp
                    enemy.current_hp = min(enemy.stats.max_hp, enemy.current_hp + heal_amt)
                    actual = enemy.current_hp - old_hp
                    if actual > 0:
                        self.combat_log.append(f"{enemy.name} regenerates {actual} HP!")
                st.duration -= 1
                if st.duration <= 0:
                    enemy.statuses.remove(st)

        self._check_battle_end()

        # If battle is still ongoing, prepare next round
        if self.phase == CombatPhase.ACTION_EXECUTION:
            self.round_number += 1
            self.current_party_idx = 0
            self.pending_player_actions.clear()
            self.phase = CombatPhase.COMMAND_INPUT

    def _check_battle_end(self) -> None:
        if not self.living_enemies:
            self.phase = CombatPhase.VICTORY
            self._clear_party_statuses()
            self.event_bus.emit_audio(AudioCue.VICTORY)
            self._award_victory_rewards()
        elif self.party.is_party_defeated:
            self.phase = CombatPhase.DEFEAT
            self.event_bus.emit_audio(AudioCue.DEFEAT)

    def _award_victory_rewards(self) -> None:
        total_exp = sum(e.exp_reward for e in self.enemies)
        total_gold = sum(e.gold_reward for e in self.enemies)
        self.party.gold += total_gold

        survivors = self.living_party
        exp_per_member = total_exp // max(1, len(survivors))
        level_ups: dict[str, list[int]] = {}

        for member in survivors:
            leveled = member.gain_exp(exp_per_member)
            if leveled:
                level_ups[member.name] = leveled

        # Loot drops
        dropped_items: list[str] = []
        for enemy in self.enemies:
            for item_id, chance in enemy.loot_drops:
                if self.rng.random() < chance:
                    self.party.add_item(item_id, 1)
                    dropped_items.append(item_id)

        self.victory_rewards = {
            "total_exp": total_exp,
            "exp_per_member": exp_per_member,
            "total_gold": total_gold,
            "level_ups": level_ups,
            "dropped_items": dropped_items,
        }
