"""Tests for difficulty presets in RoundCombat and SettingsView navigation."""

from __future__ import annotations

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from src.core.fsm import GameMode
from src.core.persistence import MemoryStorageBackend
from src.core.session import GameSession
from src.core.settings import UserSettingsManager
from src.data.enemies import create_enemy
from src.frontends.pygame_ce.app import PygameApp
from src.frontends.pygame_ce.music_engine import DynamicMusicEngine
from src.systems.combat.difficulty import DifficultyLevel
from src.systems.combat.round_combat import RoundCombat


def test_difficulty_presets_scale_enemy_hp_and_rewards() -> None:
    session = GameSession(seed=10)
    session.initialize_new_game()

    e_story = create_enemy("bramble_hound", "e1")
    base_hp = e_story.stats.max_hp
    c_story = RoundCombat(session.party, [e_story], seed=10, difficulty=DifficultyLevel.STORY)
    assert c_story.enemies[0].stats.max_hp < base_hp

    e_tactical = create_enemy("bramble_hound", "e2")
    c_tactical = RoundCombat(session.party, [e_tactical], seed=10, difficulty=DifficultyLevel.TACTICAL)
    assert c_tactical.enemies[0].stats.max_hp > base_hp

    e_classic = create_enemy("bramble_hound", "e3")
    c_classic = RoundCombat(session.party, [e_classic], seed=10, difficulty=DifficultyLevel.CLASSIC)
    assert c_classic.enemies[0].stats.max_hp == base_hp


def test_settings_view_opens_edits_persists_and_returns() -> None:
    backend = MemoryStorageBackend()
    settings_mgr = UserSettingsManager(backend=backend)
    session = GameSession(seed=1, settings_manager=settings_mgr)
    app = PygameApp(session=session, music_engine=DynamicMusicEngine(), headless=True)

    title_view = app.views[GameMode.TITLE]
    title_view.selected_index = title_view.options.index("Settings")
    title_view._choose_option()
    app.update(0.016)

    assert session.current_mode == GameMode.SETTINGS
    sv = app.views[GameMode.SETTINGS]
    # Move to language row (index 4) and toggle to ES
    sv.selected_index = 4
    sv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT))
    assert settings_mgr.settings.language == "es"

    # Move to difficulty row (index 5) and cycle to tactical
    sv.selected_index = 5
    sv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT))
    assert settings_mgr.settings.difficulty == "tactical"
    assert session.difficulty == "tactical"

    # ESC returns to Title
    sv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
    assert session.current_mode == GameMode.TITLE


def test_voice_volume_dialogue_text_speed_skip_seen_and_mood() -> None:
    from unittest.mock import patch

    from src.frontends.pygame_ce.views.dialogue_view import DialogueView
    from src.frontends.pygame_ce.views.settings_view import SettingsView

    backend = MemoryStorageBackend()
    settings_mgr = UserSettingsManager(backend=backend)
    settings_mgr.settings.master_volume = 0.5
    settings_mgr.settings.voice_volume = 0.8
    assert abs(settings_mgr.effective_voice_volume() - 0.4) < 1e-6
    settings_mgr.settings.sfx_muted = True
    assert settings_mgr.effective_voice_volume() == 0.0
    settings_mgr.settings.sfx_muted = False

    session = GameSession(seed=11, settings_manager=settings_mgr)
    session.initialize_new_game()
    sv = SettingsView(session)
    assert any(k == "skip_seen" for k, _ in sv._rows())

    dv = DialogueView(session)
    settings_mgr.settings.text_speed = "fast"
    dv.start_dialogue("prologue_intro")
    assert dv.typewriter_speed == 95.0

    settings_mgr.settings.text_speed = "instant"
    dv.start_dialogue("prologue_intro")
    assert dv.current_node is not None
    assert dv.displayed_chars == len(dv.current_node.text)

    settings_mgr.settings.text_speed = "normal"
    settings_mgr.settings.skip_seen_dialogue = True
    dv.start_dialogue("prologue_intro")
    assert dv.current_node is not None
    assert dv.displayed_chars == len(dv.current_node.text)

    with patch.object(dv.sprite_manager, "get_portrait", return_value=None) as mock_prt:
        dv.current_node.portrait_mood = "smile"
        dv._build_portrait_surface("rowan", size=64, mood=dv.current_node.portrait_mood)
        mock_prt.assert_called_once_with("rowan", size=64, mood="smile")
