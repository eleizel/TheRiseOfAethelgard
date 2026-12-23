"""Pure-domain combat command validation and target-selection service."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

from src.data.abilities import ABILITY_REGISTRY, AbilityElement, TargetScope
from src.data.items import ITEM_REGISTRY, ItemType
from src.entities.enemy import Enemy
from src.entities.party import Party
from src.systems.combat.action import ActionType, CombatAction
from src.systems.combat.round_combat import RoundCombat

if TYPE_CHECKING:
    from src.entities.character import Character
    from src.entities.enemy import Enemy
    from src.entities.party import Party


class CombatCommandService:
    """Encapsulates combat command eligibility, target pools, and action creation."""

    @staticmethod
    def get_combat_consumables(party: Party) -> list[str]:
        result: list[str] = []
        for item_id, qty in party.inventory.items():
            if qty <= 0:
                continue
            it_def = ITEM_REGISTRY.get(item_id)
            if it_def is None or it_def.item_type == ItemType.CONSUMABLE:
                result.append(item_id)
        return result

    @staticmethod
    def can_use_ability(actor: Character, ability_id: str) -> bool:
        from src.systems.progression.astral_weaving import resolve_ability_for_character

        ab_def, _, _ = resolve_ability_for_character(actor, ability_id)
        return ab_def is not None and actor.current_mp >= ab_def.mp_cost

    @staticmethod
    def get_valid_targets(
        combat: RoundCombat,
        action_type: ActionType | None,
        ability_id: str | None,
        actor: Character | None = None,
    ) -> list[Enemy | Character]:
        from src.systems.progression.astral_weaving import resolve_ability_for_character

        ab = (
            resolve_ability_for_character(actor, ability_id or "basic_attack")[0]
            if actor is not None
            else ABILITY_REGISTRY.get(ability_id or "basic_attack")
        )
        is_ally = action_type == ActionType.ITEM or (
            ab is not None
            and ab.scope in (TargetScope.SINGLE_ALLY, TargetScope.ALL_ALLIES, TargetScope.SELF)
        )
        return list(combat.living_party if is_ally else combat.living_enemies)

    @staticmethod
    def is_fixed_scope(
        action_type: ActionType | None,
        ability_id: str | None,
        actor: Character | None = None,
    ) -> bool:
        from src.systems.progression.astral_weaving import resolve_ability_for_character

        if action_type == ActionType.ITEM:
            return False
        ab = (
            resolve_ability_for_character(actor, ability_id or "basic_attack")[0]
            if actor is not None
            else ABILITY_REGISTRY.get(ability_id or "basic_attack")
        )
        return ab is not None and ab.scope in (
            TargetScope.ALL_ENEMIES,
            TargetScope.ALL_ALLIES,
            TargetScope.SELF,
        )

    @staticmethod
    def build_player_action(
        actor_id: str,
        action_type: ActionType | None,
        target_id: str | None = None,
        ability_id: str | None = None,
        item_id: str | None = None,
    ) -> CombatAction:
        return CombatAction(
            actor_id=actor_id,
            is_player=True,
            action_type=action_type or ActionType.ATTACK,
            target_id=target_id,
            ability_id=ability_id,
            item_id=item_id,
        )

    @staticmethod
    def build_auto_actions(
        combat: RoundCombat,
        mode: str = "smart",
        last_actions: dict[str, CombatAction] | None = None,
    ) -> list[CombatAction]:
        """Build valid CombatActions for all remaining living party members."""
        actions: list[CombatAction] = []
        living = combat.living_party
        start_idx = combat.current_party_idx
        enemies = combat.living_enemies
        if not enemies:
            return actions

        lowest_enemy = min(enemies, key=lambda e: e.current_hp)
        wounded_allies = [m for m in living if m.current_hp < m.effective_stats.max_hp * 0.35]

        for idx in range(start_idx, len(living)):
            actor = living[idx]
            if mode == "repeat" and last_actions and actor.id in last_actions:
                prev = last_actions[actor.id]
                if prev.action_type == ActionType.ABILITY and prev.ability_id:
                    if CombatCommandService.can_use_ability(actor, prev.ability_id):
                        target_id = prev.target_id
                        if not any(t.id == target_id for t in living + enemies):
                            target_id = lowest_enemy.id
                        actions.append(
                            CombatAction(
                                actor_id=actor.id,
                                is_player=True,
                                action_type=ActionType.ABILITY,
                                target_id=target_id,
                                ability_id=prev.ability_id,
                            )
                        )
                        continue
                elif prev.action_type in (ActionType.ATTACK, ActionType.DEFEND):
                    actions.append(
                        CombatAction(
                            actor_id=actor.id,
                            is_player=True,
                            action_type=prev.action_type,
                            target_id=lowest_enemy.id if prev.action_type == ActionType.ATTACK else None,
                            ability_id=prev.ability_id,
                        )
                    )
                    continue

            # Smart mode: heal critically wounded ally if possible
            chosen: CombatAction | None = None
            if wounded_allies:
                heal_target = min(wounded_allies, key=lambda m: m.current_hp)
                for ab_id in actor.learned_abilities:
                    ab = ABILITY_REGISTRY.get(ab_id)
                    if ab and ab.element == AbilityElement.HEAL and actor.current_mp >= ab.mp_cost:
                        chosen = CombatAction(
                            actor_id=actor.id,
                            is_player=True,
                            action_type=ActionType.ABILITY,
                            target_id=heal_target.id,
                            ability_id=ab_id,
                        )
                        break

            # Otherwise exploit discovered weakness if affordable
            if chosen is None:
                for enemy in enemies:
                    known_weak = combat.party.discovered_weaknesses.get(enemy.sprite_id or enemy.id, [])
                    if not known_weak:
                        continue
                    for ab_id in actor.learned_abilities:
                        ab = ABILITY_REGISTRY.get(ab_id)
                        if (
                            ab
                            and ab.element != AbilityElement.HEAL
                            and ab.power > 0
                            and ab.element.name in known_weak
                            and actor.current_mp >= ab.mp_cost
                        ):
                            chosen = CombatAction(
                                actor_id=actor.id,
                                is_player=True,
                                action_type=ActionType.ABILITY,
                                target_id=enemy.id,
                                ability_id=ab_id,
                            )
                            break
                    if chosen is not None:
                        break

            if chosen is None:
                chosen = CombatAction(
                    actor_id=actor.id,
                    is_player=True,
                    action_type=ActionType.ATTACK,
                    target_id=lowest_enemy.id,
                    ability_id="basic_attack",
                )
            actions.append(chosen)
        return actions


@dataclass
class CombatCursorMemory:
    """Remembers last selected command/skill/item per character across rounds."""

    last_main_index: dict[str, int] = field(default_factory=dict)
    last_skill_index: dict[str, int] = field(default_factory=dict)
    last_item_index: dict[str, int] = field(default_factory=dict)
    last_actions: dict[str, CombatAction] = field(default_factory=dict)

    def record_action(self, char_id: str, action: CombatAction, main_idx: int = 0) -> None:
        self.last_main_index[char_id] = main_idx
        self.last_actions[char_id] = action


@dataclass
class CombatRetrySnapshot:
    """Pre-combat snapshot enabling instant Retry and Re-equip & Retry."""

    party_dict: dict[str, Any]
    enemy_dicts: list[dict[str, Any]]
    map_id: str
    seed: int
    difficulty: str = "classic"


class CombatRetryService:
    """Captures and restores pre-combat snapshots cleanly."""

    @staticmethod
    def capture_snapshot(session: Any, enemies: list[Enemy], difficulty: str = "classic") -> CombatRetrySnapshot:
        return CombatRetrySnapshot(
            party_dict=deepcopy(session.party.to_dict()),
            enemy_dicts=[deepcopy(e.to_dict()) for e in enemies],
            map_id=session.map_id,
            seed=session.seed,
            difficulty=difficulty,
        )

    @staticmethod
    def restore_and_build_combat(
        session: Any,
        snapshot: CombatRetrySnapshot,
        keep_current_equipment: bool = False,
    ) -> RoundCombat:
        saved_party = Party.from_dict(deepcopy(snapshot.party_dict))
        if not keep_current_equipment:
            session.party = saved_party
        else:
            # Restore HP/MP/statuses/inventory while keeping any newly equipped gear/skill-tree changes
            saved_by_id = {
                m.id: m for m in saved_party.active_members + saved_party.reserve_members
            }
            for member in session.party.active_members + session.party.reserve_members:
                prev = saved_by_id.get(member.id)
                if prev is not None:
                    eff = member.effective_stats
                    member.current_hp = min(eff.max_hp, max(1, prev.current_hp))
                    member.current_mp = min(eff.max_mp, prev.current_mp)
                    member.statuses = list(prev.statuses)
            session.party.inventory = dict(saved_party.inventory)

        enemies = [Enemy.from_dict(deepcopy(ed)) for ed in snapshot.enemy_dicts]
        combat = RoundCombat(
            party=session.party,
            enemies=enemies,
            event_bus=session.event_bus,
            seed=snapshot.seed,
            difficulty=getattr(session, "difficulty", snapshot.difficulty),
        )
        session.combat = combat
        return combat
