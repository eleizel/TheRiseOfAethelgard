"""Tests for New Game+ (Astral Mastery) inheritance, SP refund, bond reset, and scaling."""

from __future__ import annotations

from src.core.new_game_plus import (
    can_start_new_game_plus,
    find_completed_save_slot,
    initialize_new_game_plus,
)
from src.core.persistence import MemoryStorageBackend
from src.core.save_manager import SaveManager
from src.core.session import GameSession
from src.data.enemies import create_enemy
from src.systems.codex.codex_service import CodexService
from src.systems.progression.astral_weaving import FUSION_SP_COST, AstralWeavingService


def test_new_game_plus_inheritance_and_scaling() -> None:
    backend = MemoryStorageBackend()
    sm = SaveManager(backend=backend)
    s1 = GameSession(save_manager=sm, seed=40)
    s1.initialize_new_game()
    s1.unlock_character("lyra")
    s1.party.gold = 900
    s1.party.equipment_upgrades["sunwarden_blade"] = 2
    CodexService.record_enemies_defeated(s1, ["stareater_wisp"])

    # Complete trees & seal bond + forge 1 fusion on Rowan
    for cid in ("rowan", "rachel"):
        tree = s1.skill_trees[cid]
        ch = next(m for m in s1.party.active_members if m.id == cid)
        for nid in tree.nodes:
            tree.unlocked_nodes.add(nid)
            ab = tree.nodes[nid].unlocked_ability_id
            if ab and ab not in ch.learned_abilities:
                ch.learned_abilities.append(ab)
    assert AstralWeavingService.seal_bond(s1, "rowan", "rachel").success is True
    rowan = s1.party.active_members[0]
    rowan.skill_points = FUSION_SP_COST
    assert AstralWeavingService.forge_fusion(s1, "rowan", "radiant_slash", "orchid_mist").success is True
    rowan.astral_resonance = 72

    s1.party.quest_flags["campaign_complete"] = True
    assert s1.save_game(slot_id=1) is True

    assert find_completed_save_slot(sm) == 1
    memento = sm.load_game(1)
    assert can_start_new_game_plus(memento) is True

    s2 = GameSession(save_manager=sm, seed=41)
    assert initialize_new_game_plus(s2, memento) is True
    assert s2.ng_plus_cycle == 1
    assert s2.party.gold == 900
    assert s2.party.equipment_upgrades["sunwarden_blade"] == 2
    assert CodexService.get_completion_summary(s2)[0] == 1
    assert s2.party.astral_bonds == {}

    ng_rowan = s2.party.active_members[0]
    assert ng_rowan.astral_resonance == 0
    assert ng_rowan.fused_abilities == {}
    assert ng_rowan.skill_points == FUSION_SP_COST

    # Rejoining Lyra restores her inherited character & base skill tree
    rejoined_lyra = s2.unlock_character("lyra")
    assert rejoined_lyra is not None
    assert "lyra" in s2.skill_trees

    # Astral Mastery +25% enemy scaling
    e_norm = create_enemy("bramble_hound", "n1", level=5, ng_plus_cycle=0)
    e_ngp = create_enemy("bramble_hound", "n2", level=5, ng_plus_cycle=1)
    assert e_ngp.stats.max_hp > e_norm.stats.max_hp


def test_title_view_shows_new_game_plus_when_completed_save_exists() -> None:
    import pygame

    from src.frontends.pygame_ce.views.title_view import TitleView

    pygame.init()
    backend = MemoryStorageBackend()
    sm = SaveManager(backend=backend)
    s1 = GameSession(save_manager=sm, seed=42)
    s1.initialize_new_game()

    tv = TitleView(s1)
    tv.on_enter()
    assert "New Game+" not in tv.options

    s1.party.quest_flags["campaign_complete"] = True
    assert s1.save_game(slot_id=1) is True

    s2 = GameSession(save_manager=sm, seed=43)
    tv2 = TitleView(s2)
    tv2.on_enter()
    assert "New Game+" in tv2.options
    tv2.selected_index = tv2.options.index("New Game+")
    tv2._choose_option()
    assert s2.ng_plus_cycle == 1
