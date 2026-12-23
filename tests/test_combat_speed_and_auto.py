"""Tests for Combat Speed 1x/2x toggle, Cursor Memory, and Smart Auto-Battle."""

from __future__ import annotations

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from src.core.fsm import GameMode
from src.core.persistence import MemoryStorageBackend
from src.core.session import GameSession
from src.core.settings import UserSettingsManager
from src.data.enemies import create_enemy
from src.frontends.pygame_ce.views.combat_view import CombatView
from src.systems.combat.action import ActionType
from src.systems.combat.combat_service import CombatCommandService, CombatCursorMemory
from src.systems.combat.round_combat import CombatPhase, RoundCombat


def test_combat_speed_toggle_and_auto_battle() -> None:
    settings_mgr = UserSettingsManager(backend=MemoryStorageBackend())
    session = GameSession(seed=15, settings_manager=settings_mgr)
    session.initialize_new_game()
    enemies = [create_enemy("bramble_hound", "e1")]
    session.combat = RoundCombat(session.party, enemies, event_bus=session.event_bus, seed=15)
    session.transition_to(GameMode.COMBAT)

    cv = CombatView(session)
    assert cv.combat_speed_multiplier == 1.0
    assert cv.toggle_combat_speed() == 2.0
    assert settings_mgr.settings.combat_speed == 2.0

    cv.update(0.25)
    assert abs(cv.time_sec - 0.50) < 1e-6

    cv.trigger_auto_battle()
    assert session.combat.phase == CombatPhase.ACTION_EXECUTION


def test_smart_auto_actions_and_cursor_memory() -> None:
    session = GameSession(seed=16)
    session.initialize_new_game()
    enemies = [create_enemy("bramble_hound", "e1")]
    combat = RoundCombat(session.party, enemies, event_bus=session.event_bus, seed=16)

    actions = CombatCommandService.build_auto_actions(combat, mode="smart")
    assert len(actions) == len(combat.living_party)
    assert all(a.action_type in (ActionType.ATTACK, ActionType.ABILITY) for a in actions)

    mem = CombatCursorMemory()
    mem.record_action("rowan", actions[0], main_idx=1)
    assert mem.last_main_index["rowan"] == 1
    assert mem.last_actions["rowan"] == actions[0]
