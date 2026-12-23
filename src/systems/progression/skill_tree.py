"""Skill tree domain models, prerequisite validation, and progression unlocking."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any

from src.entities.actor import Stats
from src.entities.character import Character


class NodeType(Enum):
    ABILITY = auto()
    STAT_BOOST = auto()


@dataclass(frozen=True)
class SkillNode:
    """Individual talent node within an archetype skill tree."""
    id: str
    name: str
    description: str
    cost_sp: int = 1
    node_type: NodeType = NodeType.ABILITY
    unlocked_ability_id: str | None = None
    stat_boost: Stats | None = None
    prerequisites: list[str] = field(default_factory=list)
    tier: int = 1


@dataclass
class CharacterSkillTree:
    """Skill tree state for an individual character."""
    character_id: str
    nodes: dict[str, SkillNode] = field(default_factory=dict)
    unlocked_nodes: set[str] = field(default_factory=set)

    def can_unlock(self, node_id: str, available_sp: int) -> tuple[bool, str]:
        """Check whether node can be unlocked given SP and prerequisites."""
        if node_id not in self.nodes:
            return False, "Node does not exist"

        if node_id in self.unlocked_nodes:
            return False, "Node already unlocked"

        node = self.nodes[node_id]

        for prereq_id in node.prerequisites:
            if prereq_id not in self.unlocked_nodes:
                prereq_node = self.nodes.get(prereq_id)
                prereq_name = prereq_node.name if prereq_node else prereq_id
                return False, f"Requires prerequisite: {prereq_name}"

        if available_sp < node.cost_sp:
            return False, f"Not enough SP (requires {node.cost_sp}, have {available_sp})"

        return True, "Ready to unlock"

    def unlock_node(self, character: Character, node_id: str) -> bool:
        """Unlock node, deduct character SP, grant ability or stat boost."""
        can, _ = self.can_unlock(node_id, character.skill_points)
        if not can:
            return False

        node = self.nodes[node_id]
        character.skill_points -= node.cost_sp
        self.unlocked_nodes.add(node_id)

        if node.node_type == NodeType.ABILITY and node.unlocked_ability_id:
            if node.unlocked_ability_id not in character.learned_abilities:
                character.learned_abilities.append(node.unlocked_ability_id)

        elif node.node_type == NodeType.STAT_BOOST and node.stat_boost:
            character.base_stats = character.base_stats.add(node.stat_boost)
            character.heal(node.stat_boost.max_hp)
            character.restore_mp(node.stat_boost.max_mp)

        return True

    def reset_base_tree(
        self, character: Character, is_astral_bonded: bool = False
    ) -> tuple[bool, str]:
        """Refund all SP spent in base tree, reverting stat boosts and unlocked abilities."""
        if is_astral_bonded:
            return False, "Cannot respec after sealing an Astral Weaving bond."
        if not self.unlocked_nodes:
            return False, "No unlocked nodes to reset."

        from src.data.classes import CLASS_REGISTRY

        class_def = CLASS_REGISTRY.get(character.class_id)
        starting_abilities = set(class_def.starting_abilities) if class_def else set()

        refunded_sp = 0
        for node_id in list(self.unlocked_nodes):
            node = self.nodes.get(node_id)
            if node is None:
                continue
            refunded_sp += node.cost_sp
            if node.node_type == NodeType.ABILITY and node.unlocked_ability_id:
                if node.unlocked_ability_id not in starting_abilities:
                    character.learned_abilities = [
                        ab for ab in character.learned_abilities if ab != node.unlocked_ability_id
                    ]
            elif node.node_type == NodeType.STAT_BOOST and node.stat_boost:
                sb = node.stat_boost
                character.base_stats = Stats(
                    max_hp=max(1, character.base_stats.max_hp - sb.max_hp),
                    max_mp=max(0, character.base_stats.max_mp - sb.max_mp),
                    attack=max(0, character.base_stats.attack - sb.attack),
                    defense=max(0, character.base_stats.defense - sb.defense),
                    magic_attack=max(0, character.base_stats.magic_attack - sb.magic_attack),
                    magic_defense=max(0, character.base_stats.magic_defense - sb.magic_defense),
                    speed=max(0, character.base_stats.speed - sb.speed),
                    crit_chance=max(0.0, round(character.base_stats.crit_chance - sb.crit_chance, 4)),
                )

        self.unlocked_nodes.clear()
        character.skill_points += refunded_sp
        eff = character.effective_stats
        character.current_hp = min(character.current_hp, eff.max_hp)
        character.current_mp = min(character.current_mp, eff.max_mp)
        return True, f"Refunded {refunded_sp} SP for {character.name}."

    def to_dict(self) -> dict[str, Any]:
        return {
            "character_id": self.character_id,
            "unlocked_nodes": list(self.unlocked_nodes),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any], catalog_nodes: dict[str, SkillNode]) -> CharacterSkillTree:
        return cls(
            character_id=data["character_id"],
            nodes=catalog_nodes,
            unlocked_nodes=set(data.get("unlocked_nodes", [])),
        )
