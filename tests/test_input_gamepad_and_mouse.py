"""Tests for GamepadManager, ExplorationView HUD redesign, and Mouse/Gamepad controls."""

from __future__ import annotations

import os
from unittest.mock import MagicMock

import pygame
import pygame_gui

from src.core.fsm import GameMode
from src.core.session import GameSession
from src.frontends.pygame_ce.input_handler import GamepadManager
from src.frontends.pygame_ce.ui_manager import GameUIManager
from src.frontends.pygame_ce.views.dialogue_view import DialogueView
from src.frontends.pygame_ce.views.exploration_view import ExplorationView


def test_gamepad_manager_translates_buttons_hat_and_stick():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    pygame.init()
    gm = GamepadManager(enabled=True)

    # Buttons
    assert gm.translate_event(pygame.event.Event(pygame.JOYBUTTONDOWN, button=0))[0].key == pygame.K_RETURN
    assert gm.translate_event(pygame.event.Event(pygame.JOYBUTTONDOWN, button=1))[0].key == pygame.K_ESCAPE
    assert gm.translate_event(pygame.event.Event(pygame.JOYBUTTONDOWN, button=2))[0].key == pygame.K_SPACE
    assert gm.translate_event(pygame.event.Event(pygame.JOYBUTTONDOWN, button=3))[0].key == pygame.K_t
    assert gm.translate_event(pygame.event.Event(pygame.JOYBUTTONDOWN, button=4))[0].key == pygame.K_q
    assert gm.translate_event(pygame.event.Event(pygame.JOYBUTTONDOWN, button=5))[0].key == pygame.K_e
    assert gm.translate_event(pygame.event.Event(pygame.JOYBUTTONDOWN, button=6))[0].key == pygame.K_TAB
    assert gm.translate_event(pygame.event.Event(pygame.JOYBUTTONDOWN, button=7))[0].key == pygame.K_ESCAPE

    # D-Pad hat
    hat_up = gm.translate_event(pygame.event.Event(pygame.JOYHATMOTION, value=(0, 1)))
    assert hat_up[0].key == pygame.K_UP
    hat_diag = gm.translate_event(pygame.event.Event(pygame.JOYHATMOTION, value=(-1, -1)))
    assert [e.key for e in hat_diag] == [pygame.K_LEFT, pygame.K_DOWN]

    # Left stick edge-triggering + hysteresis
    assert gm.translate_event(pygame.event.Event(pygame.JOYAXISMOTION, axis=0, value=0.8))[0].key == pygame.K_RIGHT
    # Repeated high value does not re-trigger
    assert gm.translate_event(pygame.event.Event(pygame.JOYAXISMOTION, axis=0, value=0.9)) == []
    # Release below AXIS_RELEASE resets, allowing re-trigger
    assert gm.translate_event(pygame.event.Event(pygame.JOYAXISMOTION, axis=0, value=0.1)) == []
    assert gm.translate_event(pygame.event.Event(pygame.JOYAXISMOTION, axis=0, value=-0.8))[0].key == pygame.K_LEFT


def test_gamepad_manager_movement_vector_with_mock_joystick():
    gm = GamepadManager(enabled=True)
    mock_joy = MagicMock()
    mock_joy.get_numaxes.return_value = 6
    mock_joy.get_numhats.return_value = 1
    mock_joy.get_numbuttons.return_value = 8
    mock_joy.get_axis.side_effect = lambda a: {0: 0.75, 1: -0.10, 5: 0.8}.get(a, 0.0)
    mock_joy.get_hat.return_value = (0, 0)
    mock_joy.get_button.return_value = 0
    gm._joysticks = {0: mock_joy}

    mx, my, dashing = gm.get_movement_vector()
    assert mx == 0.75
    assert my == 0.0  # -0.10 is within deadzone
    assert dashing is True  # RT axis 5 > 0.3


def test_exploration_hud_redesign_and_mouse_controls():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    pygame.init()
    screen = pygame.Surface((1280, 720))
    ui_mgr = GameUIManager((1280, 720))
    session = GameSession()
    session.map_id = "oakhaven_village_main"
    session.player_x = 17
    session.player_y = 16
    session.navigation.discovered_maps.add("oakhaven_village_main")

    ev = ExplorationView(session=session, ui_manager=ui_mgr)
    ev.on_enter()
    try:
        # No redundant leader panel
        assert not hasattr(ev, "_leader_panel")
        assert ev._btn_travel is not None
        assert ev._btn_map is not None
        assert ev._btn_menu is not None

        # Draw minimap sets _minimap_rect
        ev.draw_screen_overlay(screen)
        assert ev._minimap_rect is not None

        # Clicking minimap opens Fast Travel
        ev.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=ev._minimap_rect.center))
        assert ev.fast_travel_open is True
        ev._close_fast_travel()

        # Bottom-bar Map button toggles minimap
        ev.handle_event(pygame.event.Event(pygame_gui.UI_BUTTON_PRESSED, ui_element=ev._btn_map))
        assert ev.show_minimap is False

        # Left-click in world sets _mouse_target and moves player
        start_x, start_y = ev.player_x, ev.player_y
        ev.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(800, 360)))
        assert ev._mouse_target is not None
        ev.update(0.05)
        assert (ev.player_x, ev.player_y) != (start_x, start_y)

        # Right-click opens Menu
        ev.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=3, pos=(640, 360)))
        assert session.current_mode == GameMode.MENU
    finally:
        ev.on_exit()


def test_dialogue_view_left_click_reveals_and_advances():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    pygame.init()
    ui_mgr = GameUIManager((1280, 720))
    session = GameSession()
    dv = DialogueView(session=session, ui_manager=ui_mgr)
    dv._show_single_node_message("test_msg", "Hello world!")
    assert dv.displayed_chars == 0

    # First click reveals full text
    dv.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 500)))
    assert dv.displayed_chars == len("Hello world!")

    # Second click advances/closes single-node message
    dv.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 500)))
    assert dv.current_node is None


def test_title_view_mouse_and_wheel():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    pygame.init()
    from src.frontends.pygame_ce.views.title_view import TitleView

    ui_mgr = GameUIManager((1280, 720))
    session = GameSession()
    tv = TitleView(session=session, ui_manager=ui_mgr)
    tv.on_enter()
    try:
        # Mousewheel cycles main menu
        tv.handle_event(pygame.event.Event(pygame.MOUSEWHEEL, y=-1))
        assert tv.selected_index == 1
        # Click "Continue" button opens load modal
        tv.handle_event(pygame.event.Event(pygame_gui.UI_BUTTON_PRESSED, ui_element=tv._buttons[1]))
        assert tv.load_slot_open is True
        # Right-click closes load modal
        tv.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=3, pos=(640, 360)))
        assert tv.load_slot_open is False
    finally:
        tv.on_exit()


def test_combat_view_mouse_buttons_and_target():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    pygame.init()
    from src.data.enemies import create_enemy
    from src.frontends.pygame_ce.views.combat_view import CombatView
    from src.systems.combat.round_combat import CombatPhase, RoundCombat

    ui_mgr = GameUIManager((1280, 720))
    session = GameSession(seed=42)
    session.initialize_new_game()
    combat = RoundCombat(party=session.party, enemies=[create_enemy("thornvein_creeper", "e1")])
    session.combat = combat

    cv = CombatView(session=session, ui_manager=ui_mgr)
    cv.on_enter()
    try:
        assert cv._main_buttons
        # Click Attack -> enters TARGET
        cv.handle_event(pygame.event.Event(pygame_gui.UI_BUTTON_PRESSED, ui_element=cv._main_buttons[0]))
        assert cv.menu_mode == "TARGET"
        # Right-click -> returns to MAIN
        cv.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=3, pos=(640, 360)))
        assert cv.menu_mode == "MAIN"
        # Click Attack -> Confirm Target
        cv.handle_event(pygame.event.Event(pygame_gui.UI_BUTTON_PRESSED, ui_element=cv._main_buttons[0]))
        cv._rebuild_ui()
        assert cv._target_confirm_btn is not None
        cv.handle_event(pygame.event.Event(pygame_gui.UI_BUTTON_PRESSED, ui_element=cv._target_confirm_btn))
        assert cv.menu_mode == "MAIN"
        # Victory left-click transitions to EXPLORATION
        combat.phase = CombatPhase.VICTORY
        cv.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 360)))
        assert session.current_mode == GameMode.EXPLORATION
    finally:
        cv.on_exit()


def test_shop_view_mouse_and_wheel():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    pygame.init()
    from src.frontends.pygame_ce.views.shop_view import ShopView

    ui_mgr = GameUIManager((1280, 720))
    session = GameSession(seed=42)
    session.initialize_new_game()
    session.transition_to(GameMode.SHOP)
    sv = ShopView(session=session, ui_manager=ui_mgr)
    sv.on_enter()
    try:
        assert sv._buy_tab_btn is not None and sv._sell_tab_btn is not None
        # Switch to SELL via button
        sv.handle_event(pygame.event.Event(pygame_gui.UI_BUTTON_PRESSED, ui_element=sv._sell_tab_btn))
        assert sv.mode == "SELL"
        # Switch back to BUY via button
        sv.handle_event(pygame.event.Event(pygame_gui.UI_BUTTON_PRESSED, ui_element=sv._buy_tab_btn))
        assert sv.mode == "BUY"
        # Mousewheel scrolls selection
        sv.handle_event(pygame.event.Event(pygame.MOUSEWHEEL, y=-1))
        assert sv.buy_index == 1
        # Plus button increments quantity
        sv.handle_event(pygame.event.Event(pygame_gui.UI_BUTTON_PRESSED, ui_element=sv._qty_plus_btn))
        assert sv.quantity == 2
        # Right-click exits shop
        sv.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=3, pos=(640, 360)))
        assert session.current_mode == GameMode.EXPLORATION
    finally:
        sv.on_exit()


def test_party_and_menu_view_mouse_and_wheel():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    pygame.init()
    from src.frontends.pygame_ce.views.menu_view import MenuView
    from src.frontends.pygame_ce.views.party_view import PartyView

    ui_mgr = GameUIManager((1280, 720))
    session = GameSession(seed=42)
    session.initialize_new_game()

    # PartyView: click card -> submenu -> right-click closes submenu -> right-click exits
    session.transition_to(GameMode.PARTY)
    pv = PartyView(session=session, ui_manager=ui_mgr)
    pv.on_enter()
    pv.update(0.016)
    try:
        assert len(pv._active_cards) >= 2
        card_rect = pv._active_cards[1][0].get_abs_rect()
        pv.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=card_rect.center))
        assert pv.sub_menu_open is True
        pv.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=3, pos=(640, 360)))
        assert pv.sub_menu_open is False
        pv.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=3, pos=(640, 360)))
        assert session.current_mode == GameMode.EXPLORATION
    finally:
        pv.on_exit()

    # MenuView: tab click, equipment slot click, right-click cancels modal then exits
    session.transition_to(GameMode.MENU)
    mv = MenuView(session=session, ui_manager=ui_mgr)
    mv.on_enter()
    try:
        # Click Equipment tab (index 2)
        mv.handle_event(pygame.event.Event(pygame_gui.UI_BUTTON_PRESSED, ui_element=mv._tab_buttons[2]))
        assert mv.tabs[mv.active_tab_idx] == "Equipment"
        assert mv._equip_cards
        mv.handle_event(
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=mv._equip_cards[0][0].get_abs_rect().center)
        )
        assert mv.equipment_picking is True
        # Right-click closes picker, second right-click exits MenuView
        mv.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=3, pos=(640, 360)))
        assert mv.equipment_picking is False
        mv.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=3, pos=(640, 360)))
        assert session.current_mode == GameMode.EXPLORATION
    finally:
        mv.on_exit()


def test_real_pygame_app_mouse_hover_and_left_click(monkeypatch):
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    from src.frontends.pygame_ce.app import PygameApp

    app = PygameApp(headless=True)
    tv = app.views[GameMode.TITLE]
    cont_btn = tv._buttons[1]
    pos = cont_btn.get_abs_rect().center

    # Real mouse hover -> selects button 1
    monkeypatch.setattr(pygame.mouse, "get_pos", lambda: pos)
    pygame.event.post(pygame.event.Event(pygame.MOUSEMOTION, pos=pos, rel=(0, 0), buttons=(0, 0, 0)))
    app.handle_events()
    app.update(0.016)
    app.handle_events()
    assert cont_btn.hovered is True
    assert tv.selected_index == 1

    # Real MOUSEBUTTONDOWN + MOUSEBUTTONUP -> left click opens Load modal
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos))
    app.handle_events()
    app.update(0.016)
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=pos))
    app.handle_events()
    app.update(0.016)
    app.handle_events()
    assert tv.load_slot_open is True

    # Switch to ExplorationView and click bottom-bar Menu [ESC] button
    app.session.initialize_new_game()
    app.session.pending_act_intro_id = None
    app.session.transition_to(GameMode.EXPLORATION)
    app.update(0.016)
    ev = app.views[GameMode.EXPLORATION]
    assert ev._btn_menu is not None
    mpos = ev._btn_menu.get_abs_rect().center
    pygame.mouse.set_pos(mpos)
    pygame.event.post(pygame.event.Event(pygame.MOUSEMOTION, pos=mpos, rel=(0, 0), buttons=(0, 0, 0)))
    app.handle_events()
    app.update(0.016)
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=mpos))
    app.handle_events()
    app.update(0.016)
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=mpos))
    app.handle_events()
    app.update(0.016)
    app.handle_events()
    assert app.session.current_mode == GameMode.MENU


def test_combat_confirm_target_single_click_returns_to_main_for_next_ally():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    from src.data.enemies import create_enemy
    from src.frontends.pygame_ce.app import PygameApp
    from src.systems.combat.round_combat import RoundCombat

    app = PygameApp(headless=True)
    app.session.initialize_new_game()
    combat = RoundCombat(party=app.session.party, enemies=[create_enemy("thornvein_creeper", "e1")])
    app.session.combat = combat
    app.session.transition_to(GameMode.COMBAT)
    app.update(0.016)

    cv = app.views[GameMode.COMBAT]
    first_char = combat.active_input_character
    assert first_char is not None

    # Click Attack via real mouse events
    atk_pos = cv._main_buttons[0].get_abs_rect().center
    pygame.mouse.set_pos(atk_pos)
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=atk_pos))
    app.handle_events()
    app.update(0.016)
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=atk_pos))
    app.handle_events()
    app.update(0.016)
    app.handle_events()
    app.update(0.016)
    assert cv.menu_mode == "TARGET"

    # Click Confirm Target via real mouse events -> must return to MAIN for 2nd ally
    assert cv._target_confirm_btn is not None
    conf_pos = cv._target_confirm_btn.get_abs_rect().center
    pygame.mouse.set_pos(conf_pos)
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=conf_pos))
    app.handle_events()
    app.update(0.016)
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=conf_pos))
    app.handle_events()
    app.update(0.016)
    app.handle_events()

    assert cv.menu_mode == "MAIN"
    assert combat.active_input_character is not None
    assert combat.active_input_character.id != first_char.id
