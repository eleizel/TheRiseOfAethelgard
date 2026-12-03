"""Tests for Act introduction chronicles, parchment overlay, music ducking, and campaign hooks."""

from __future__ import annotations

import os
from pathlib import Path

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame

from src.core.events import QuestCompletedEvent
from src.core.fsm import GameMode
from src.core.session import GameSession
from src.data.story.act_intros import (
    ACT_INTRO_ORDER,
    ACT_INTROS,
    get_unseen_act_intro_for_quest,
)
from src.frontends.pygame_ce.app import PygameApp
from src.frontends.pygame_ce.music_engine import DynamicMusicEngine
from src.frontends.pygame_ce.views.act_intro_overlay import ActIntroOverlay
from src.frontends.pygame_ce.views.exploration_view import ExplorationView


def test_act_intro_registry_and_quest_mapping() -> None:
    assert ACT_INTRO_ORDER == ("act1", "act2", "act3", "act4", "act5", "epilogue")
    assert set(ACT_INTROS.keys()) == set(ACT_INTRO_ORDER)

    expected_quests = {
        "the_seal_in_the_ashes": "act2",
        "the_second_wellspring": "act3",
        "highwatch_spire": "act4",
        "trial_of_the_regent": "act5",
        "the_terraformed_throne": "epilogue",
    }
    flags: dict[str, bool] = {}

    for quest_id, expected_id in expected_quests.items():
        intro = get_unseen_act_intro_for_quest(quest_id, flags)
        assert intro is not None
        assert intro.id == expected_id
        flags[intro.seen_flag] = True
        assert get_unseen_act_intro_for_quest(quest_id, flags) is None

    assert get_unseen_act_intro_for_quest("nonexistent_quest", {}) is None


def test_act_intro_overlay_typewriter_skip_close_and_dropcap_render() -> None:
    pygame.init()
    pygame.font.init()

    music = DynamicMusicEngine()
    initial_vol = music.settings_manager.get_music_volume()
    overlay = ActIntroOverlay(music_engine=music)

    overlay.start(ACT_INTROS["act1"])
    assert overlay.active is True
    assert overlay.is_complete() is False
    assert music._ducking_factor == overlay.DUCKING_FACTOR
    assert music.settings_manager.get_music_volume() == initial_vol

    # Advance past fade-in and part of typing
    for _ in range(35):
        overlay.update(0.05)

    assert overlay.active is True
    assert overlay._revealed_chars > 1
    assert overlay.is_complete() is False

    screen = pygame.Surface((1280, 720))
    overlay.draw(screen)

    # First press skips to complete text
    space_event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)
    assert overlay.handle_event(space_event) is True
    assert overlay.is_complete() is True
    assert overlay.active is True
    overlay.draw(screen)

    # Second press begins fade-out and closes cleanly
    assert overlay.handle_event(space_event) is True
    for _ in range(20):
        overlay.update(0.05)
    assert overlay.active is False
    assert music._ducking_factor == 1.0

    # ESC closes directly from typing
    overlay.start(ACT_INTROS["epilogue"])
    esc_event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)
    assert overlay.handle_event(esc_event) is True
    for _ in range(20):
        overlay.update(0.05)
    assert overlay.active is False
    assert music._ducking_factor == 1.0


def test_exploration_triggers_act1_and_subsequent_acts_on_quest_completion() -> None:
    pygame.init()
    pygame.font.init()

    session = GameSession(seed=77)
    session.initialize_new_game()
    assert session.pending_act_intro_id == "act1"

    app = PygameApp(session=session, music_engine=DynamicMusicEngine(), headless=True)
    app.update(0.016)
    app.draw()

    exp_view: ExplorationView = app.views[GameMode.EXPLORATION]
    assert exp_view.act_intro_overlay.active is True
    assert exp_view.act_intro_overlay.intro is not None
    assert exp_view.act_intro_overlay.intro.id == "act1"
    assert session.party.quest_flags.get("act1_intro_seen") is True

    # Close Act I intro
    exp_view.act_intro_overlay.force_close()
    for _ in range(20):
        app.update(0.05)
    assert exp_view.act_intro_overlay.active is False

    # Completing Act I's final quest queues Act II intro
    session.event_bus.emit(
        QuestCompletedEvent(quest_id="the_seal_in_the_ashes", quest_title="The Seal in the Ashes")
    )
    assert session.pending_act_intro_id == "act2"

    app.update(0.016)
    assert exp_view.act_intro_overlay.active is True
    assert exp_view.act_intro_overlay.intro is not None
    assert exp_view.act_intro_overlay.intro.id == "act2"
    assert session.party.quest_flags.get("act2_intro_seen") is True

    # Saving and restoring does NOT re-trigger seen intros
    memento = session.create_memento(slot_id=1)
    restored = GameSession(seed=77)
    restored.restore_from_memento(memento)
    assert restored.pending_act_intro_id is None
    assert restored.party.quest_flags.get("act1_intro_seen") is True
    assert restored.party.quest_flags.get("act2_intro_seen") is True


def test_act_voiceover_files_exist_and_sync_overlay_pace() -> None:
    pygame.init()
    pygame.font.init()

    vo_dir = Path(__file__).resolve().parents[1] / "assets" / "voiceovers" / "act_intros"
    for intro_id in ACT_INTRO_ORDER:
        ogg = vo_dir / f"{intro_id}.ogg"
        assert ogg.exists(), f"Missing voiceover file: {ogg}"
        assert ogg.stat().st_size > 10_000, f"Voiceover file too small: {ogg}"

    class _DummyChannel:
        def __init__(self) -> None:
            self.busy = True
            self.stopped = False
            self.faded_ms: int | None = None

        def get_busy(self) -> bool:
            return self.busy

        def fadeout(self, ms: int) -> None:
            self.faded_ms = ms
            self.busy = False

        def stop(self) -> None:
            self.stopped = True
            self.busy = False

    class _DummySound:
        def __init__(self, duration: float) -> None:
            self.duration = duration
            self.channel = _DummyChannel()

        def set_volume(self, vol: float) -> None:
            self.volume = vol

        def play(self) -> _DummyChannel:
            return self.channel

        def get_length(self) -> float:
            return self.duration

    overlay = ActIntroOverlay(music_engine=DynamicMusicEngine())
    dummy_snd = _DummySound(duration=40.0)
    overlay._voiceover_cache["act1"] = dummy_snd  # type: ignore[assignment]

    overlay.start(ACT_INTROS["act1"])
    assert overlay._voiceover_channel is dummy_snd.channel
    # Calibrated typing speed should differ from static default for a 40s voiceover
    assert overlay._active_chars_per_sec < overlay.CHARS_PER_SECOND
    assert overlay._active_chars_per_sec >= 10.0

    # 1st press skips text but keeps narration playing
    overlay.skip_or_close()
    assert overlay.is_complete() is True
    assert dummy_snd.channel.busy is True

    # 2nd press starts fade_out and fades out voiceover
    overlay.skip_or_close()
    assert dummy_snd.channel.faded_ms == int(overlay.FADE_OUT_DURATION * 1000)
    assert dummy_snd.channel.busy is False

