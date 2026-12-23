"""Pure-domain New Game+ (Astral Mastery) initializer and save scanner."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from src.core.fsm import GameMode
from src.core.persistence import SaveMemento
from src.core.save_manager import SaveManager
from src.entities.party import Party
from src.systems.progression.astral_weaving import FUSION_SP_COST
from src.systems.quests import QuestManager

if TYPE_CHECKING:
    from src.core.session import GameSession

ASTRAL_MASTERY_MULT = 1.25


def can_start_new_game_plus(memento: SaveMemento | None) -> bool:
    """Return True if memento represents a completed campaign."""
    if memento is None:
        return False
    flags = memento.party.get("quest_flags", {})
    return bool(flags.get("campaign_complete") or flags.get("act5_complete"))


def find_completed_save_slot(save_manager: SaveManager) -> int | None:
    """Return first save slot containing a completed campaign, or None."""
    for slot in (1, 2, 3, 0):
        raw = save_manager.backend.load(save_manager._slot_key(slot))
        if raw is None:
            continue
        try:
            memento = save_manager.load_game(slot)
            if can_start_new_game_plus(memento):
                return slot
        except Exception:
            continue
    return None


def initialize_new_game_plus(session: GameSession, completed_memento: SaveMemento) -> bool:
    """Start NG+ preserving Codex, gear/upgrades/runes, gold, and base trees; resets 1-to-1 bonds & Resonance."""
    if not can_start_new_game_plus(completed_memento):
        return False

    old_party = Party.from_dict(completed_memento.party)
    raw_trees = completed_memento.party.get("skill_trees", {})
    old_trees = session.progression.restore_skill_trees(raw_trees, old_party)

    # Refund fusion SP, clear fusions, reset Astral Resonance, heal to full
    all_chars = old_party.active_members + old_party.reserve_members
    for ch in all_chars:
        refund = FUSION_SP_COST * len(ch.fused_abilities)
        ch.skill_points += refund
        ch.fused_abilities.clear()
        ch.astral_resonance = 0
        ch.clear_negative_statuses()
        eff = ch.effective_stats
        ch.current_hp = eff.max_hp
        ch.current_mp = eff.max_mp

    new_party = Party(
        gold=old_party.gold,
        inventory=dict(old_party.inventory),
        equipment_upgrades=dict(old_party.equipment_upgrades),
    )
    new_trees = {}
    inherited_companions: dict[str, dict[str, Any]] = {}

    for ch in all_chars:
        if ch.id in ("rowan", "rachel"):
            new_party.add_character(ch)
            if ch.id in old_trees:
                new_trees[ch.id] = old_trees[ch.id]
        else:
            inherited_companions[ch.id] = {
                "character": ch.to_dict(),
                "skill_tree": old_trees[ch.id].to_dict() if ch.id in old_trees else None,
            }

    session.party = new_party
    session.skill_trees = new_trees
    session.progression.ensure_party_skill_trees(session.party, session.skill_trees)
    session.party.sync_equipment_upgrades()

    session.codex_data = dict(completed_memento.codex)
    session.codex_data["ng_plus_inherited_companions"] = inherited_companions
    session.astral_bonds = []
    session.opened_chests = []
    session.equipment_upgrades = dict(new_party.equipment_upgrades)
    session.achievements = list(completed_memento.achievements)
    session.ng_plus_cycle = int(completed_memento.ng_plus_cycle) + 1

    session.navigation.reset_for_new_game()
    session.play_time_seconds = 0.0
    session.quest_manager = QuestManager(event_bus=session.event_bus, party=session.party)
    session.quest_manager.initialize_auto_quests()
    from src.systems.achievements import AchievementManager

    AchievementManager.evaluate_session(session)
    session.transition_to(GameMode.EXPLORATION)
    return True
