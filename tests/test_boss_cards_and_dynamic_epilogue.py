"""Tests for Expressive Portraits, Boss Intro Title Cards, and Dynamic Epilogue."""

from __future__ import annotations

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from src.core.session import GameSession
from src.data.enemies import create_enemy
from src.frontends.pygame_ce.combat_animator import EnemySpriteManager
from src.frontends.pygame_ce.views.combat_view import CombatView
from src.systems.combat.round_combat import RoundCombat
from src.systems.dialogue.epilogue_service import build_epilogue_cards, build_epilogue_dialogue_tree


def test_portrait_mood_falls_back_to_base_portrait() -> None:
    mgr = EnemySpriteManager()
    neutral = mgr.get_portrait("rowan", size=64, mood="neutral")
    angry_fallback = mgr.get_portrait("rowan", size=64, mood="angry")
    assert neutral is not None
    assert angry_fallback is not None


def test_boss_intro_card_triggers_for_boss_only() -> None:
    session = GameSession(seed=20)
    session.initialize_new_game()

    minion = create_enemy("bramble_hound", "m1")
    session.combat = RoundCombat(session.party, [minion], event_bus=session.event_bus, seed=20)
    cv = CombatView(session)
    cv.on_enter()
    assert cv.boss_intro_card is None

    boss = create_enemy("council_captain_varrick", "b1")
    session.combat = RoundCombat(session.party, [boss], event_bus=session.event_bus, seed=20)
    cv.on_enter()
    assert cv.boss_intro_card is not None
    assert "VARRICK" in cv.boss_intro_card[0]
    assert cv.boss_intro_timer > 0.0


def test_dynamic_epilogue_reflects_flags_companions_and_bonds() -> None:
    session = GameSession(seed=21)
    session.initialize_new_game()
    session.unlock_character("caelen")
    session.party.quest_flags["aldric_confessed"] = True
    session.party.quest_flags["echo_first_star_defeated"] = True
    session.party.astral_bonds["rowan"] = "rachel"
    session.party.astral_bonds["rachel"] = "rowan"

    cards = build_epilogue_cards(session)
    categories = [c.category for c in cards]
    assert "crown" in categories
    assert "flag" in categories
    assert "companion" in categories
    assert "bond" in categories

    tree = build_epilogue_dialogue_tree(session)
    assert len(tree.nodes) == len(cards)


def test_coronation_ceremony_chains_into_dynamic_epilogue() -> None:
    import pygame

    from src.core.fsm import GameMode
    from src.frontends.pygame_ce.views.dialogue_view import DialogueView

    pygame.init()
    session = GameSession(seed=22)
    session.initialize_new_game()
    session.party.astral_bonds["rowan"] = "rachel"
    session.party.astral_bonds["rachel"] = "rowan"
    session.transition_to(GameMode.DIALOGUE)

    dv = DialogueView(session)
    dv.start_dialogue("coronation_epilogue_ceremony")
    assert dv.current_tree is not None and dv.current_tree.id == "coronation_epilogue_ceremony"

    # Advance through cec_1..cec_4
    for _ in range(10):
        if dv.current_tree is None or dv.current_tree.id == "dynamic_epilogue":
            break
        dv.displayed_chars = len(dv.current_node.text) if dv.current_node else 0
        dv._advance_node()

    assert dv.current_tree is not None
    assert dv.current_tree.id == "dynamic_epilogue"
    assert session.current_mode == GameMode.DIALOGUE

    for _ in range(20):
        if dv.current_tree is None:
            break
        dv.displayed_chars = len(dv.current_node.text) if dv.current_node else 0
        dv._advance_node()

    assert session.party.quest_flags.get("campaign_complete") is True
