"""Tests for Heal All Party and Skill Tree Respec."""

from __future__ import annotations

from src.core.session import GameSession
from src.systems.menu.menu_controller import CampMenuController


def test_heal_all_party_uses_magic_then_consumables() -> None:
    session = GameSession(seed=31)
    session.initialize_new_game()
    session.unlock_character("lyra")
    for m in session.party.active_members:
        m.current_hp = m.effective_stats.max_hp
    ctrl = CampMenuController(session)

    # Full health -> no-op
    res_full = ctrl.heal_all_party()
    assert res_full.success is False

    # Injure Rowan, Lyra has MP to heal via herbal_salve
    rowan = session.party.active_members[0]
    rowan.current_hp = max(1, rowan.current_hp - 40)
    res_magic = ctrl.heal_all_party()
    assert res_magic.success is True
    assert rowan.current_hp == rowan.effective_stats.max_hp

    # Drain all MP and injure again -> falls back to healing_poultice
    for m in session.party.active_members:
        m.current_mp = 0
    rowan.current_hp = max(1, rowan.current_hp - 20)
    session.party.add_item("healing_poultice", 1)
    res_item = ctrl.heal_all_party()
    assert res_item.success is True
    assert rowan.current_hp > 1


def test_respec_character_tree_refunds_sp_and_respects_guards() -> None:
    session = GameSession(seed=32)
    session.initialize_new_game()
    session.map_id = "oakhaven_village_main"  # Safe zone
    ctrl = CampMenuController(session)

    rowan = session.party.active_members[0]
    base_hp_before = rowan.base_stats.max_hp
    rowan.skill_points = 2
    assert ctrl.unlock_skill_node(rowan, "rowan_hp_1").success is True
    assert ctrl.unlock_skill_node(rowan, "rowan_t1_slash").success is True
    assert rowan.skill_points == 0
    assert rowan.base_stats.max_hp == base_hp_before + 25
    assert "radiant_slash" in rowan.learned_abilities

    # Blocked outside safe zone
    session.map_id = "briarwood_verge"
    blocked = ctrl.respec_character_tree(rowan)
    assert blocked.success is False

    # Blocked if Astral-bonded
    session.map_id = "oakhaven_village_main"
    session.astral_bonds = [["rowan", "rachel"]]
    bonded = ctrl.respec_character_tree(rowan)
    assert bonded.success is False

    # Succeeds in safe zone when not bonded
    session.astral_bonds = []
    ok = ctrl.respec_character_tree(rowan)
    assert ok.success is True
    assert rowan.skill_points == 2
    assert rowan.base_stats.max_hp == base_hp_before
    assert "radiant_slash" not in rowan.learned_abilities
