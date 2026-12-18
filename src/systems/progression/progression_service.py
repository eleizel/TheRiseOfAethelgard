"""Pure-domain progression service for party initialization, unlocking, and inn rest."""

from __future__ import annotations

from src.data.characters import create_character
from src.data.skill_trees import CHARACTER_TREES, create_character_skill_tree
from src.data.story.act_intros import ACT_INTRO_ORDER, ACT_INTROS
from src.entities.character import Character
from src.entities.party import Party
from src.systems.progression.skill_tree import CharacterSkillTree
from src.systems.quests import QuestManager


class ProgressionService:
    """Encapsulates party creation, companion unlocking, inn recovery, and act intro checks."""

    def create_starting_party_and_trees(self) -> tuple[Party, dict[str, CharacterSkillTree]]:
        party = Party(gold=250)
        skill_trees: dict[str, CharacterSkillTree] = {}
        for char_id in ("rowan", "rachel"):
            char = create_character(char_id, level=1)
            char.skill_points = 2  # Starting talent points to test skill trees immediately
            party.add_character(char)
            skill_trees[char_id] = create_character_skill_tree(char_id)

        party.add_item("healing_poultice", 4)
        party.add_item("mana_draught", 3)
        party.add_item("panacea_herbs", 2)
        party.add_item("sunwarden_blade", 1)
        party.add_item("shadow_fang", 1)
        party.add_item("silver_ring", 2)
        return party, skill_trees

    def has_character(self, party: Party, char_id: str) -> bool:
        return any(m.id == char_id for m in party.active_members + party.reserve_members)

    def unlock_character(
        self,
        party: Party,
        skill_trees: dict[str, CharacterSkillTree],
        char_id: str,
        skill_points_bonus: int = 0,
    ) -> Character | None:
        if self.has_character(party, char_id):
            return None
        rowan = next(
            (m for m in party.active_members + party.reserve_members if m.id == "rowan"),
            None,
        )
        target_level = rowan.level if rowan is not None else 1
        char = create_character(char_id, level=target_level)
        if skill_points_bonus > 0:
            char.skill_points += skill_points_bonus
        party.add_character(char)
        skill_trees[char_id] = create_character_skill_tree(char_id)
        return char

    def rest_at_inn(self, party: Party, cost: int = 50) -> bool:
        if party.gold < cost:
            return False
        party.gold -= cost
        for member in party.active_members + party.reserve_members:
            eff = member.effective_stats
            member.current_hp = eff.max_hp
            member.current_mp = eff.max_mp
            member.clear_negative_statuses()
        return True

    def ensure_party_skill_trees(
        self,
        party: Party,
        skill_trees: dict[str, CharacterSkillTree],
    ) -> None:
        for member in party.active_members + party.reserve_members:
            if member.id not in skill_trees:
                skill_trees[member.id] = create_character_skill_tree(member.id)

    def restore_skill_trees(
        self,
        raw_trees: dict,
        party: Party,
    ) -> dict[str, CharacterSkillTree]:
        skill_trees: dict[str, CharacterSkillTree] = {}
        for cid, t_data in raw_trees.items():
            nodes = CHARACTER_TREES.get(cid, {})
            skill_trees[cid] = CharacterSkillTree.from_dict(t_data, nodes)
        self.ensure_party_skill_trees(party, skill_trees)
        return skill_trees

    def resolve_pending_act_intro(
        self,
        quest_manager: QuestManager,
        party: Party,
    ) -> str | None:
        completed = set(quest_manager.completed_quests)
        for intro_id in reversed(ACT_INTRO_ORDER):
            intro = ACT_INTROS[intro_id]
            if intro.trigger_quest_id and intro.trigger_quest_id in completed:
                if not party.quest_flags.get(intro.seen_flag):
                    return intro.id
                break
        return None
