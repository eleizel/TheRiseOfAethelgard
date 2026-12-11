"""Pure-domain combat command validation and target-selection service."""

from __future__ import annotations

from typing import TYPE_CHECKING

from src.data.abilities import ABILITY_REGISTRY, TargetScope
from src.data.items import ITEM_REGISTRY, ItemType
from src.systems.combat.round_combat import ActionType, CombatAction, RoundCombat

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
        ab_def = ABILITY_REGISTRY.get(ability_id)
        return ab_def is not None and actor.current_mp >= ab_def.mp_cost

    @staticmethod
    def get_valid_targets(
        combat: RoundCombat,
        action_type: ActionType | None,
        ability_id: str | None,
    ) -> list[Enemy | Character]:
        ab = ABILITY_REGISTRY.get(ability_id or "basic_attack")
        is_ally = action_type == ActionType.ITEM or (
            ab is not None
            and ab.scope in (TargetScope.SINGLE_ALLY, TargetScope.ALL_ALLIES, TargetScope.SELF)
        )
        return list(combat.living_party if is_ally else combat.living_enemies)

    @staticmethod
    def is_fixed_scope(action_type: ActionType | None, ability_id: str | None) -> bool:
        if action_type == ActionType.ITEM:
            return False
        ab = ABILITY_REGISTRY.get(ability_id or "basic_attack")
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
