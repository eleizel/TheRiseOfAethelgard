"""Regression tests for ESC key flow between ExplorationView, ActIntroOverlay, and MenuView."""

from __future__ import annotations

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from src.core.fsm import GameMode
from src.frontends.pygame_ce.app import PygameApp
from src.frontends.pygame_ce.music_engine import DynamicMusicEngine


def test_esc_opens_and_closes_menu_repeatedly_from_exploration() -> None:
    app = PygameApp(music_engine=DynamicMusicEngine(), headless=True)
    app.session.initialize_new_game()
    app.update(0.016)
    app.draw()

    exp_view = app.views[GameMode.EXPLORATION]
    # While Act Intro parchment is active, ESC closes the parchment rather than opening Menu
    assert exp_view.act_intro_overlay.active is True
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
    app.handle_events()
    assert app.session.current_mode == GameMode.EXPLORATION
    for _ in range(30):
        app.update(0.016)
    assert exp_view.act_intro_overlay.active is False

    # Now ESC in Exploration opens Menu, ESC in Menu returns to Exploration, and repeats cleanly
    for _ in range(2):
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
        app.handle_events()
        app.update(0.016)
        app.draw()
        assert app.session.current_mode == GameMode.MENU
        assert app.active_mode == GameMode.MENU
        assert app.views[GameMode.MENU]._root_panel is not None

        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
        app.handle_events()
        app.update(0.016)
        app.draw()
        assert app.session.current_mode == GameMode.EXPLORATION
        assert app.active_mode == GameMode.EXPLORATION


def test_esc_in_menu_cancels_submodes_before_closing_menu() -> None:
    app = PygameApp(music_engine=DynamicMusicEngine(), headless=True)
    app.session.initialize_new_game()
    app.session.unlock_character("lyra")
    app.update(0.016)
    app.views[GameMode.EXPLORATION].act_intro_overlay.active = False

    # Open Menu via ESC
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
    app.handle_events()
    app.update(0.016)
    menu_view = app.views[GameMode.MENU]
    assert app.active_mode == GameMode.MENU

    # 1. Roster reordering sub-mode: first ESC cancels reordering, second ESC closes Menu
    menu_view.roster_reordering = True
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
    app.handle_events()
    app.update(0.016)
    assert menu_view.roster_reordering is False
    assert app.active_mode == GameMode.MENU

    # 2. Inventory picker sub-mode: ESC cancels picker, stays in Menu
    menu_view.inventory_target_picker = True
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
    app.handle_events()
    app.update(0.016)
    assert menu_view.inventory_target_picker is False
    assert app.active_mode == GameMode.MENU

    # 3. Equipment picker sub-mode: ESC cancels picker, stays in Menu
    menu_view.equipment_picking = True
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
    app.handle_events()
    app.update(0.016)
    assert menu_view.equipment_picking is False
    assert app.active_mode == GameMode.MENU

    # 4. Now ESC closes Menu back to Exploration
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
    app.handle_events()
    app.update(0.016)
    assert app.active_mode == GameMode.EXPLORATION
