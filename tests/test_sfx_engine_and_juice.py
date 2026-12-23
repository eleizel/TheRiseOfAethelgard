"""Tests for SfxEngine EventBus integration and CombatView kinetic Juice."""

from __future__ import annotations

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from src.core.events import AudioCue, DamageDealtEvent, EventBus
from src.core.persistence import MemoryStorageBackend
from src.core.session import GameSession
from src.core.settings import UserSettingsManager
from src.data.enemies import create_enemy
from src.frontends.pygame_ce.sfx_engine import SfxEngine
from src.frontends.pygame_ce.views.combat_view import CombatView
from src.systems.combat.round_combat import RoundCombat


def test_sfx_engine_reacts_to_events_and_respects_mute() -> None:
    bus = EventBus()
    settings = UserSettingsManager(backend=MemoryStorageBackend())
    sfx = SfxEngine(bus, settings, enabled=True)

    bus.emit_audio(AudioCue.CLICK)
    bus.emit(DamageDealtEvent(source_id="rowan", target_id="e1", amount=25, is_crit=True, element="holy"))
    assert sfx.played_cues == ["click", "crit"]

    settings.settings.sfx_muted = True
    bus.emit_audio(AudioCue.SELECT)
    assert sfx.played_cues == ["click", "crit"]


def test_combat_juice_hitstop_and_screen_shake_respects_setting() -> None:
    settings = UserSettingsManager(backend=MemoryStorageBackend())
    session = GameSession(seed=55, settings_manager=settings)
    session.initialize_new_game()
    enemies = [create_enemy("bramble_hound", "e1")]
    session.combat = RoundCombat(session.party, enemies, event_bus=session.event_bus, seed=55)

    cv = CombatView(session)
    cv.trigger_hit_juice(is_crit=True)
    assert cv.hitstop_timer > 0.0
    assert cv.shake_timer > 0.0

    # Hitstop pauses combat time_sec advance until expired
    t_before = cv.time_sec
    cv.update(0.02)
    assert cv.time_sec == t_before

    # Disable screen shake -> shake_timer stays 0
    settings.settings.screen_shake_enabled = False
    cv.shake_timer = 0.0
    cv.trigger_hit_juice(is_crit=True)
    assert cv.shake_timer == 0.0


def test_combat_view_applies_shake_offset_and_draws_boss_intro_card() -> None:
    import pygame

    pygame.init()
    session = GameSession(seed=56)
    session.initialize_new_game()
    boss = create_enemy("council_captain_varrick", "b1")
    session.combat = RoundCombat(session.party, [boss], event_bus=session.event_bus, seed=56)

    cv = CombatView(session)
    cv.on_enter()
    assert cv.get_shake_offset() == (0, 0)
    cv.trigger_hit_juice(is_crit=True)
    assert cv.get_shake_offset() != (0, 0)

    cv.shake_timer = 0.0
    surf_with_card = pygame.Surface((1280, 720))
    cv.boss_intro_timer = 2.0
    cv.draw_screen_overlay(surf_with_card)

    surf_no_card = pygame.Surface((1280, 720))
    cv.boss_intro_timer = 0.0
    cv.draw_screen_overlay(surf_no_card)

    diffs = 0
    for x in range(440, 840, 20):
        for y in range(118, 180, 10):
            if surf_with_card.get_at((x, y)) != surf_no_card.get_at((x, y)):
                diffs += 1
    assert diffs > 0
