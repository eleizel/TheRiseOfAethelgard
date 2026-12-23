"""Classic 4-member round-based combat engine with turn initiative and formulas."""

from __future__ import annotations

import random
from dataclasses import dataclass
from enum import Enum, auto
from typing import Any

from src.core.contracts import CombatantProtocol, VictoryRewards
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
from src.entities.enemy import Enemy, EnemyTier, EnemyTribe
from src.entities.party import Party
from src.systems.combat.action import ActionType, CombatAction
from src.systems.combat.difficulty import (
    DifficultyLevel,
    get_difficulty_modifiers,
    resolve_difficulty,
)
from src.systems.combat.elemental_chemistry import evaluate_chemistry
from src.systems.progression.astral_weaving import (
    ASTRAL_RESONANCE_DRAIN,
    ASTRAL_RESONANCE_GAIN,
    ASTRAL_RESONANCE_MAX,
    ASTRAL_VOID_MAX_STACKED_MULT,
    ASTRAL_VOID_RESONANT_MULT,
    is_astrally_resonant,
    resolve_ability_for_character,
)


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

    RESERVE_EXP_SHARE_RATIO: float = 0.60
    MAX_SWAPS_PER_ROUND: int = 1
    _TAUNT_ABILITIES: frozenset[str] = frozenset(
        {"shield_slam", "rally_guard", "aegis_bash", "sunwarden_bastion", "blood_rage"}
    )

    def __init__(
        self,
        party: Party,
        enemies: list[Enemy],
        event_bus: EventBus | None = None,
        seed: int | None = None,
        difficulty: str | DifficultyLevel = DifficultyLevel.CLASSIC,
    ) -> None:
        self.party = party
        self.enemies = enemies
        self.event_bus = event_bus or EventBus()
        self.rng = random.Random(seed)
        self.difficulty = resolve_difficulty(difficulty)
        self.difficulty_modifiers = get_difficulty_modifiers(self.difficulty)
        if self.difficulty_modifiers.enemy_hp_mult != 1.0:
            for enemy in self.enemies:
                scaled_hp = max(1, int(round(enemy.stats.max_hp * self.difficulty_modifiers.enemy_hp_mult)))
                enemy.stats.max_hp = scaled_hp
                enemy.current_hp = scaled_hp

        self.phase = CombatPhase.COMMAND_INPUT
        self.round_number = 1
        self.current_party_idx = 0
        self.pending_player_actions: list[CombatAction] = []
        self.action_queue: list[CombatAction] = []
        self.defending_actors: set[str] = set()
        self.telegraphed_actions: dict[str, str] = {}
        self.boss_phase2_triggered: set[str] = set()
        self.swaps_used_this_round: int = 0
        self.threat_table: dict[str, float] = {}
        self._init_threat_table()

        self.victory_rewards: VictoryRewards = VictoryRewards()
        self.last_action_result: ActionResult | None = None
        self.combat_log: list[str] = [f"Battle began against {', '.join(e.name for e in self.enemies)}!"]
        self._apply_equipment_passives()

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

        # 3. Target selection: Elites/Bosses finish low-HP allies; others bias toward highest threat
        low_hp = [c for c in living_party if c.current_hp < max(1, c.effective_stats.max_hp * 0.30)]
        if enemy.tier in (EnemyTier.ELITE, EnemyTier.BOSS) and low_hp and self.rng.random() < 0.70:
            target = min(low_hp, key=lambda c: c.current_hp)
        elif self.threat_table and self.rng.random() < 0.70:
            target = max(living_party, key=lambda c: self.threat_table.get(c.id, 0.0))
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

        # 4. Attack or Ability (supports Astral Weaving fused toggle)
        ability_id = action.ability_id or "basic_attack"
        is_fused_cast = False
        has_fusion_on_slot = False
        if action.is_player and isinstance(actor, Character):
            resolved_ab, is_fused_cast, has_fusion_on_slot = resolve_ability_for_character(actor, ability_id)
            ability = resolved_ab or ABILITY_REGISTRY["basic_attack"]
        else:
            ability = ABILITY_REGISTRY.get(ability_id, ABILITY_REGISTRY["basic_attack"])

        # Check MP for player
        if action.is_player and isinstance(actor, Character):
            if actor.current_mp < ability.mp_cost:
                ability = ABILITY_REGISTRY["basic_attack"]
                is_fused_cast = False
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
                # Astral Resonance: 1.5x dealt & received vs ASTRAL_VOID (cap 2.0x stacked with weakness)
                if (
                    isinstance(actor, Character)
                    and is_astrally_resonant(actor)
                    and isinstance(target, Enemy)
                    and target.tribe == EnemyTribe.ASTRAL_VOID
                ):
                    if elem_mult <= 1.0:
                        elem_mult = ASTRAL_VOID_RESONANT_MULT
                    else:
                        elem_mult = min(ASTRAL_VOID_MAX_STACKED_MULT, elem_mult * ASTRAL_VOID_RESONANT_MULT)
                    weakness_hit = True
                elif (
                    isinstance(actor, Enemy)
                    and actor.tribe == EnemyTribe.ASTRAL_VOID
                    and isinstance(target, Character)
                    and is_astrally_resonant(target)
                ):
                    elem_mult = min(
                        ASTRAL_VOID_MAX_STACKED_MULT,
                        max(ASTRAL_VOID_RESONANT_MULT, elem_mult * ASTRAL_VOID_RESONANT_MULT),
                    )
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
                if dmg > 0:
                    dmg_mult = (
                        self.difficulty_modifiers.player_damage_mult
                        if action.is_player
                        else self.difficulty_modifiers.enemy_damage_mult
                    )
                    if dmg_mult != 1.0:
                        dmg = max(1, int(round(dmg * dmg_mult)))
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

                # Equipment on-hit status procs (attacker -> target)
                if actual_dmg > 0 and target.is_alive and isinstance(actor, Character):
                    for eq_item in self._get_equipped_items(actor):
                        for st_name, st_chance in eq_item.on_hit_status:
                            st_type = resolve_status_type(st_name)
                            if st_type is not None and self.rng.random() < st_chance:
                                dur = 2 if st_type == StatusType.STUN else 3
                                self._apply_status(target, st_type, duration=dur, magnitude=max(4, actual_dmg // 3))
                                applied_status = st_type.name

                # Equipment on-hit-received status procs (target -> attacker)
                if actual_dmg > 0 and actor.is_alive and isinstance(target, Character):
                    for eq_item in self._get_equipped_items(target):
                        for st_name, st_chance in eq_item.on_hit_received_status:
                            st_type = resolve_status_type(st_name)
                            if st_type is not None and self.rng.random() < st_chance:
                                dur = 2 if st_type == StatusType.STUN else 3
                                self._apply_status(actor, st_type, duration=dur, magnitude=max(4, actual_dmg // 3))

                # Check status application(s)
                last_applied_st_type: StatusType | None = None
                for st_type, st_chance in status_specs:
                    if self.rng.random() < st_chance:
                        dur = 2 if st_type == StatusType.STUN else 3
                        self._apply_status(target, st_type, duration=dur, magnitude=max(4, dmg // 3))
                        applied_status = st_type.name
                        last_applied_st_type = st_type

                # Elemental Chemistry reactions (V2-05)
                if actual_dmg > 0 and target.is_alive:
                    reaction = evaluate_chemistry(
                        ability.element,
                        target.statuses,
                        actual_dmg,
                        applied_status=last_applied_st_type,
                    )
                    if reaction is not None:
                        if reaction.consume_status is not None:
                            target.statuses = [
                                s for s in target.statuses if s.status != reaction.consume_status
                            ]
                        if reaction.extend_statuses:
                            for st_obj in target.statuses:
                                if st_obj.status in reaction.extend_statuses:
                                    st_obj.duration += 2
                        if reaction.bonus_damage > 0:
                            extra = target.take_damage(reaction.bonus_damage)
                            damages[-1] += extra
                        if reaction.inflict_status is not None:
                            self._apply_status(
                                target,
                                reaction.inflict_status,
                                duration=reaction.inflict_duration,
                                magnitude=max(3, actual_dmg // 4),
                            )
                            applied_status = reaction.inflict_status.name
                        self.combat_log.append(reaction.message)

        # Cross-role fused self-effects (Attack + Support)
        if not is_support and action.is_player and isinstance(actor, Character) and actor.is_alive:
            if ability.self_heal_power > 0:
                healed = actor.heal(int(ability.self_heal_power + raw_mag * 0.4))
                if healed > 0:
                    heals.append(healed)
            if ability.self_status_inflict:
                self_st = resolve_status_type(ability.self_status_inflict)
                if self_st is not None and self.rng.random() < max(0.0, ability.self_status_chance):
                    self._apply_status(actor, self_st, duration=3, magnitude=max(6, int(raw_mag * 0.3)))

        # Update persistent Astral Resonance (+8 on fused cast, -4 on normal cast of fused slot)
        if action.is_player and isinstance(actor, Character):
            if is_fused_cast:
                actor.astral_resonance = min(ASTRAL_RESONANCE_MAX, actor.astral_resonance + ASTRAL_RESONANCE_GAIN)
            elif has_fusion_on_slot and ability.id != "basic_attack":
                actor.astral_resonance = max(0, actor.astral_resonance - ASTRAL_RESONANCE_DRAIN)

            # Threat/Aggro tracking (V2-07)
            if ability.id in self._TAUNT_ABILITIES or (ability.base_ability_id in self._TAUNT_ABILITIES):
                self.threat_table[actor.id] = self.threat_table.get(actor.id, 0.0) + 35.0
            if damages:
                self.threat_table[actor.id] = self.threat_table.get(actor.id, 0.0) + sum(damages) * 0.5
            if heals:
                self.threat_table[actor.id] = self.threat_table.get(actor.id, 0.0) + sum(heals) * 0.35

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

    def _init_threat_table(self) -> None:
        self.threat_table.clear()
        for member in self.party.active_members:
            bonus = 15.0 if member.class_id in ("vanguard", "berserker") else 0.0
            self.threat_table[member.id] = bonus

    def can_swap_member(self, active_idx: int, reserve_idx: int) -> tuple[bool, str]:
        """Validate Tag-Swap during COMMAND_INPUT (max 1/round, living members only, slot 0 locked)."""
        if self.phase != CombatPhase.COMMAND_INPUT:
            return False, "Can only swap during command input."
        if self.swaps_used_this_round >= self.MAX_SWAPS_PER_ROUND:
            return False, "Already swapped this round."
        if not (1 <= active_idx < len(self.party.active_members)):
            return False, "Invalid active slot (Slot 1 is locked)."
        if not (0 <= reserve_idx < len(self.party.reserve_members)):
            return False, "Invalid reserve slot."
        outgoing = self.party.active_members[active_idx]
        incoming = self.party.reserve_members[reserve_idx]
        if not outgoing.is_alive or not incoming.is_alive:
            return False, "Only living party members can Tag-Swap."
        return True, "Ready to swap."

    def swap_active_member(self, active_idx: int, reserve_idx: int) -> tuple[bool, str]:
        """Swap active party member with reserve so incoming member acts this round."""
        ok, msg = self.can_swap_member(active_idx, reserve_idx)
        if not ok:
            return False, msg
        outgoing = self.party.active_members[active_idx]
        incoming = self.party.reserve_members[reserve_idx]
        if not self.party.swap_active_with_reserve(active_idx, reserve_idx):
            return False, "Swap failed."
        self.swaps_used_this_round += 1
        # Drop any queued action by outgoing member so incoming member takes their turn
        self.pending_player_actions = [
            a for a in self.pending_player_actions if a.actor_id != outgoing.id
        ]
        self.current_party_idx = min(self.current_party_idx, len(self.pending_player_actions))
        self.threat_table.setdefault(
            incoming.id, 15.0 if incoming.class_id in ("vanguard", "berserker") else 0.0
        )
        # Apply equipment passives to newly deployed companion
        for eq_item in self._get_equipped_items(incoming):
            for st_name in eq_item.passive_statuses:
                st_type = resolve_status_type(st_name)
                if st_type is not None:
                    self._apply_status(incoming, st_type, duration=99, magnitude=max(5, incoming.effective_stats.max_hp // 12))
        log_msg = f"Tag-Swap: {outgoing.name} out, {incoming.name} joins the fray!"
        self.combat_log.append(log_msg)
        return True, log_msg

    def get_enemy_intents(self) -> dict[str, dict[str, str]]:
        """Return lightweight intent and likely target summary for each living enemy."""
        living_party = self.living_party
        top_target = (
            max(living_party, key=lambda c: self.threat_table.get(c.id, 0.0)).name
            if living_party
            else ""
        )
        intents: dict[str, dict[str, str]] = {}
        for enemy in self.living_enemies:
            if enemy.id in self.telegraphed_actions:
                intent = "CHARGE"
            elif enemy.tier == EnemyTier.ELITE and enemy.current_hp <= enemy.stats.max_hp * 0.5:
                intent = "SUPPORT"
            elif any(
                ab_id != "basic_attack"
                and ab_id in ABILITY_REGISTRY
                and ABILITY_REGISTRY[ab_id].element != AbilityElement.PHYSICAL
                for ab_id in enemy.abilities
            ):
                intent = "MAGIC"
            else:
                intent = "ATTACK"
            intents[enemy.id] = {"intent": intent, "target_name": top_target}
        return intents

    def _get_equipped_items(self, actor: CombatantProtocol) -> list[Any]:
        if not isinstance(actor, Character):
            return []
        items: list[Any] = []
        for item_id in (
            actor.equipment.weapon,
            actor.equipment.armor,
            actor.equipment.accessory,
            actor.equipment.weapon_rune,
            actor.equipment.armor_rune,
        ):
            if item_id and item_id in ITEM_REGISTRY:
                items.append(ITEM_REGISTRY[item_id])
        return items

    def _is_immune_to_status(self, target: CombatantProtocol, status_type: StatusType) -> bool:
        for eq_item in self._get_equipped_items(target):
            if status_type.name in eq_item.status_immunities:
                return True
        return False

    def _apply_equipment_passives(self) -> None:
        for member in self.party.active_members:
            if not member.is_alive:
                continue
            for eq_item in self._get_equipped_items(member):
                for st_name in eq_item.passive_statuses:
                    st_type = resolve_status_type(st_name)
                    if st_type is not None:
                        mag = (
                            max(5, member.effective_stats.max_hp // 12)
                            if st_type in (StatusType.REGEN, StatusType.SHIELD)
                            else 0
                        )
                        self._apply_status(member, st_type, duration=99, magnitude=mag)

    def _apply_status(
        self,
        target: CombatantProtocol,
        status_type: StatusType,
        duration: int,
        magnitude: int = 0,
    ) -> None:
        if self._is_immune_to_status(target, status_type):
            return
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
            self.swaps_used_this_round = 0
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
        total_exp = int(round(sum(e.exp_reward for e in self.enemies) * self.difficulty_modifiers.exp_mult))
        total_gold = int(round(sum(e.gold_reward for e in self.enemies) * self.difficulty_modifiers.gold_mult))
        self.party.gold += total_gold

        survivors = self.living_party
        exp_per_member = total_exp // max(1, len(survivors))
        level_ups: dict[str, list[int]] = {}

        for member in survivors:
            leveled = member.gain_exp(exp_per_member)
            if leveled:
                level_ups[member.name] = leveled

        reserve_exp = (
            int(round(exp_per_member * self.RESERVE_EXP_SHARE_RATIO))
            if self.party.reserve_members
            else 0
        )
        reserve_level_ups: dict[str, list[int]] = {}
        if reserve_exp > 0:
            for r_member in self.party.reserve_members:
                r_leveled = r_member.gain_exp(reserve_exp)
                if r_leveled:
                    reserve_level_ups[r_member.name] = r_leveled

        # Loot drops
        dropped_items: list[str] = []
        for enemy in self.enemies:
            for item_id, chance in enemy.loot_drops:
                if self.rng.random() < chance:
                    self.party.add_item(item_id, 1)
                    dropped_items.append(item_id)

        self.victory_rewards = VictoryRewards(
            total_exp=total_exp,
            exp_per_member=exp_per_member,
            reserve_exp=reserve_exp,
            reserve_level_ups=reserve_level_ups,
            total_gold=total_gold,
            level_ups=level_ups,
            dropped_items=dropped_items,
        )
