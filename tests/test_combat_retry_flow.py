"""Tests for instant Combat Defeat Retry, Re-equip & Retry, and Load Last Save."""

from __future__ import annotations

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from src.core.fsm import GameMode
from src.core.persistence import MemoryStorageBackend
from src.core.save_manager import SaveManager
from src.core.session import GameSession
from src.data.enemies import create_enemy
from src.frontends.pygame_ce.app import PygameApp
from src.frontends.pygame_ce.music_engine import DynamicMusicEngine
from src.systems.combat.round_combat import CombatPhase


def test_combat_retry_restores_consumables_and_hp() -> None:
    session = GameSession(seed=77)
    session.initialize_new_game()
    session.party.add_item("healing_poultice", 2)
    poultices_before = session.party.inventory["healing_poultice"]

    enemies = [create_enemy("bramble_hound", "e1")]
    session.capture_combat_snapshot(enemies)
    session.transition_to(GameMode.COMBAT)

    # Spend item and wipe party
    session.party.remove_item("healing_poultice", 2)
    for m in session.party.active_members:
        m.current_hp = 0

    assert session.retry_combat(keep_current_equipment=False) is True
    assert session.party.inventory["healing_poultice"] == poultices_before
    assert all(m.is_alive for m in session.party.active_members)
    assert session.combat is not None
    assert session.combat.phase == CombatPhase.COMMAND_INPUT


def test_reequip_and_retry_preserves_new_gear_and_returns_to_combat() -> None:
    backend = MemoryStorageBackend()
    session = GameSession(save_manager=SaveManager(backend=backend), seed=88)
    session.initialize_new_game()
    session.party.add_item("sunwarden_blade", 1)

    enemies = [create_enemy("bramble_hound", "e1")]
    session.capture_combat_snapshot(enemies)
    app = PygameApp(session=session, music_engine=DynamicMusicEngine(), headless=True)

    from src.systems.combat.round_combat import RoundCombat

    session.combat = RoundCombat(session.party, enemies, event_bus=session.event_bus, seed=88)
    session.transition_to(GameMode.COMBAT)
    app.update(0.016)

    cv = app.views[GameMode.COMBAT]
    cv.defeat_index = 1  # Re-equip & Retry
    cv._execute_defeat_choice()
    assert session.current_mode == GameMode.MENU
    assert session.pending_combat_retry_return is True

    # Equip sunwarden_blade on Rowan, then close Menu -> returns to COMBAT with new blade
    rowan = session.party.active_members[0]
    rowan.equipment.weapon = "sunwarden_blade"
    app.views[GameMode.MENU]._close_menu()
    assert session.current_mode == GameMode.COMBAT
    assert session.party.active_members[0].equipment.weapon == "sunwarden_blade"
    assert session.pending_combat_retry_return is False
