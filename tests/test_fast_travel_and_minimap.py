"""Tests for Fast Travel hubs, minimap marker classification, and ExplorationView integration."""

from __future__ import annotations

import os

import pygame
import pytest

from src.core.session import GameSession
from src.frontends.pygame_ce.ui_manager import GameUIManager
from src.frontends.pygame_ce.views.exploration_view import ExplorationView
from src.systems.exploration.fast_travel import (
    FAST_TRAVEL_HUBS,
    classify_minimap_marker,
    get_unlocked_hubs,
    is_hub_unlocked,
)
from src.systems.exploration.map_data import load_map


def test_all_fast_travel_hubs_have_valid_collision_free_spawns():
    assert len(FAST_TRAVEL_HUBS) == 6
    for hub in FAST_TRAVEL_HUBS:
        tilemap = load_map(hub.map_id)
        assert not tilemap.is_rect_colliding(hub.spawn_x, hub.spawn_y, 24, 24), (
            f"Spawn for {hub.map_id} at ({hub.spawn_x}, {hub.spawn_y}) collides"
        )


def test_get_unlocked_hubs_filters_by_discovered_maps():
    discovered = {"oakhaven_village_main", "amberfell_town", "random_dungeon"}
    unlocked = get_unlocked_hubs(discovered)
    assert [h.map_id for h in unlocked] == ["oakhaven_village_main", "amberfell_town"]
    assert is_hub_unlocked(FAST_TRAVEL_HUBS[0], discovered)
    assert not is_hub_unlocked(FAST_TRAVEL_HUBS[-1], discovered)


@pytest.mark.parametrize(
    ("trigger_type", "dialogue_id", "expected"),
    [
        ("portal", None, "portal"),
        ("map_transition", None, "portal"),
        ("npc_dialogue", "oakhaven_shop_keeper", "shop"),
        ("npc_dialogue", "capital_armory_blacksmith", "shop"),
        ("npc_dialogue", "capital_innkeeper", "inn"),
        ("npc_dialogue", "elder_rowan_intro", "npc"),
        ("cutscene", None, "event"),
    ],
)
def test_classify_minimap_marker(trigger_type, dialogue_id, expected):
    assert classify_minimap_marker(trigger_type, dialogue_id) == expected


def test_exploration_view_fast_travel_and_minimap():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    pygame.init()
    screen = pygame.Surface((1280, 720))
    ui_mgr = GameUIManager((1280, 720))
    session = GameSession()
    session.map_id = "oakhaven_village_main"
    session.navigation.discovered_maps.add("oakhaven_village_main")
    session.navigation.discovered_maps.add("amberfell_town")

    view = ExplorationView(session, ui_manager=ui_mgr)
    view.on_enter()
    try:
        assert view.show_minimap is True
        view.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_TAB))
        assert view.show_minimap is False
        view.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_TAB))
        assert view.show_minimap is True

        # Draw minimap on screen without errors
        view.draw_screen_overlay(screen)

        # Open Fast Travel modal
        view.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_t))
        assert view.fast_travel_open is True
        assert view.fast_travel_index == 0

        # Navigate down to Amberfell Town and confirm
        view.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN))
        assert view.fast_travel_index == 1
        view.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
        assert view.fast_travel_open is False
        assert session.map_id == "amberfell_town"

        # Open and close with ESC
        view.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_t))
        assert view.fast_travel_open is True
        view.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
        assert view.fast_travel_open is False
    finally:
        view.on_exit()
