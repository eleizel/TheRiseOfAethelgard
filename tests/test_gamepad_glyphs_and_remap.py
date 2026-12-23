"""Tests for dynamic gamepad glyphs, device detection, remapping, and repeat."""

from __future__ import annotations

import os
from unittest.mock import MagicMock

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

from src.frontends.pygame_ce.input_handler import (
    GamepadManager,
    InputDeviceType,
    detect_device_family,
    wrap_index,
)


def test_device_family_detection_and_dynamic_prompts() -> None:
    assert detect_device_family("DualSense Wireless Controller") == InputDeviceType.PLAYSTATION
    assert detect_device_family("Nintendo Switch Pro Controller") == InputDeviceType.SWITCH
    assert detect_device_family("Xbox Series X Controller") == InputDeviceType.XBOX

    gm = GamepadManager(enabled=True)
    assert gm.active_device == InputDeviceType.KEYBOARD
    assert gm.get_prompt("confirm") == "[ENTER]"

    mock_ps = MagicMock()
    mock_ps.get_name.return_value = "DualSense Wireless Controller"
    gm._joysticks = {0: mock_ps}
    gm.translate_event(pygame.event.Event(pygame.JOYBUTTONDOWN, button=0))
    assert gm.active_device == InputDeviceType.PLAYSTATION
    assert gm.get_prompt("confirm") == "(Cross)"

    gm.translate_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a))
    assert gm.active_device == InputDeviceType.KEYBOARD
    assert gm.get_prompt("confirm") == "[ENTER]"


def test_remap_wrap_index_and_directional_repeat() -> None:
    assert wrap_index(0, -1, 5) == 4
    assert wrap_index(4, 1, 5) == 0

    gm = GamepadManager(enabled=True)
    gm.remap_button(0, pygame.K_SPACE)
    ev = gm.translate_event(pygame.event.Event(pygame.JOYBUTTONDOWN, button=0))
    assert ev[0].key == pygame.K_SPACE

    gm.translate_event(pygame.event.Event(pygame.JOYHATMOTION, value=(0, 1)))
    assert gm.update_repeat(0.20) == []
    rep = gm.update_repeat(0.20)
    assert len(rep) == 1 and rep[0].key == pygame.K_UP


def test_app_loads_bindings_views_show_dynamic_glyphs_and_settings_remaps() -> None:
    from src.core.fsm import GameMode
    from src.core.persistence import MemoryStorageBackend
    from src.core.session import GameSession
    from src.core.settings import UserSettingsManager
    from src.data.enemies import create_enemy
    from src.frontends.pygame_ce.app import PygameApp
    from src.frontends.pygame_ce.music_engine import DynamicMusicEngine
    from src.systems.combat.round_combat import RoundCombat

    settings_mgr = UserSettingsManager(backend=MemoryStorageBackend())
    settings_mgr.settings.input_bindings = {"button_0": pygame.K_SPACE}
    session = GameSession(seed=77, settings_manager=settings_mgr)
    session.initialize_new_game()
    app = PygameApp(session=session, music_engine=DynamicMusicEngine(), headless=True)

    assert app.gamepad._button_map[0] == pygame.K_SPACE
    app.gamepad.active_device = InputDeviceType.PLAYSTATION

    # CombatView tooltip uses PlayStation glyphs
    session.combat = RoundCombat(session.party, [create_enemy("bramble_hound", "e1")], seed=77)
    cv = app.views[GameMode.COMBAT]
    tip = cv._format_bottom_tooltip()
    assert "(Cross)" in tip and "(R2)" in tip

    # DialogueView hint uses PlayStation glyph
    dv = app.views[GameMode.DIALOGUE]
    dv.start_dialogue("prologue_intro")
    assert dv._hint_label is not None
    assert "(Cross)" in dv._hint_label.text

    # ExplorationView controls label uses PlayStation glyphs when gamepad active
    ev = app.views[GameMode.EXPLORATION]
    ev.on_enter()
    assert ev._controls_label is not None
    assert "(Square)" in ev._controls_label.text

    # SettingsView remap_confirm & reset_bindings
    sv = app.views[GameMode.SETTINGS]
    sv.on_enter()
    remap_idx = next(i for i, (k, _) in enumerate(sv._rows()) if k == "remap_confirm")
    sv.selected_index = remap_idx
    sv._adjust_row("remap_confirm", 1)
    assert settings_mgr.settings.input_bindings["button_0"] == pygame.K_RETURN
    assert app.gamepad._button_map[0] == pygame.K_RETURN

    sv._adjust_row("reset_bindings", 1)
    assert settings_mgr.settings.input_bindings == {}
    assert app.gamepad._button_map[0] == pygame.K_RETURN
