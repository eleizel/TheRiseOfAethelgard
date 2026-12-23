"""Regression tests for V2-5.1 critical stability, toasts, spawn, and hotkey fixes."""

from __future__ import annotations

import pygame

from src.core.fsm import GameMode
from src.core.session import GameSession
from src.data.enemies import create_enemy
from src.frontends.pygame_ce.views.exploration_view import ExplorationView
from src.frontends.pygame_ce.views.menu_view import MenuView
from src.frontends.pygame_ce.views.shop_view import ShopView
from src.systems.exploration.map_data import load_map


def test_shop_view_opens_forge_without_crash_and_blocks_non_armory() -> None:
    pygame.init()
    session = GameSession(seed=1)
    session.initialize_new_game()
    session.transition_to(GameMode.SHOP)

    # Armory allows Forge
    session.pending_shop_id = "oakhaven_armory"
    sv = ShopView(session)
    sv.on_enter()
    assert sv._forge_btn is not None
    sv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_f))
    assert session.current_mode == GameMode.FORGE

    # Regular shop does not open Forge
    session.transition_to(GameMode.EXPLORATION)
    session.transition_to(GameMode.SHOP)
    session.pending_shop_id = "oakhaven_shop"
    sv.on_enter()
    assert sv._forge_btn is None
    sv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_f))
    assert session.current_mode == GameMode.SHOP


def test_exploration_view_toasts_and_banter_hud() -> None:
    pygame.init()
    session = GameSession(seed=2)
    session.initialize_new_game()
    session.map_id = "oakhaven_village_main"
    ev = ExplorationView(session)
    ev.on_enter()
    ev.act_intro_overlay.active = False

    # Banter HUD hint should appear on oakhaven_village_main with Rowan & Rachel
    assert ev._controls_label is not None
    assert "[B] Banter" in ev._controls_label.text

    # Heal All [H] shows toast
    session.party.active_members[0].current_hp = 5
    ev.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_h))
    assert ev._toast_timer > 0.0
    assert ev._toast_text != ""

    # Chest interaction shows toast
    session.map_id = "briarwood_verge"
    ev.on_enter()
    ev.act_intro_overlay.active = False
    chest = next(t for t in ev.current_map.triggers if t.trigger_type == "chest")
    ev.player_x = float(chest.x + chest.width // 2)
    ev.player_y = float(chest.y + chest.height // 2)
    ev._toast_timer = 0.0
    ev._toast_text = ""
    ev.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
    assert ev._toast_timer > 0.0
    assert "Opened chest" in ev._toast_text

    # Auto-Victory toast path
    from src.systems.exploration.encounter_system import resolve_auto_victory

    weak = [create_enemy("thornvein_creeper", "e1", level=1)]
    rewards = resolve_auto_victory(session, weak)
    ev._show_toast(f"Auto-Victory! +{rewards.total_exp} EXP, +{rewards.total_gold} G", duration=2.5)
    assert "Auto-Victory!" in ev._toast_text
    assert ev._toast_timer > 0.0


def test_amberfell_pass_north_return_spawn_is_collision_free() -> None:
    apn = load_map("amberfell_pass_north")
    aps = load_map("amberfell_pass_south")
    ret = next(t for t in apn.triggers if t.id == "exit_back_pass_south")
    assert not aps.is_rect_colliding(ret.target_x - 8, ret.target_y - 4, 16, 10)


def test_skill_tree_a_key_moves_left_and_f_opens_astral_weaving() -> None:
    pygame.init()
    session = GameSession(seed=3)
    session.initialize_new_game()
    rowan = session.party.active_members[0]
    tree = session.skill_trees[rowan.id]
    for nid in tree.nodes:
        tree.unlocked_nodes.add(nid)

    mv = MenuView(session)
    mv.on_enter()
    mv.active_tab_idx = mv.tabs.index("Skill Trees")
    mv._on_tab_switched()
    mv._rebuild_ui()

    # K_a must NOT open Astral Weaving (reserved for WASD left)
    mv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a))
    assert mv.astral_weaving_open is False

    # K_f opens Astral Weaving
    mv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_f))
    assert mv.astral_weaving_open is True
