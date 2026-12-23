"""Tests for SaveMemento v2 schema, v1->v2 migration, and validation."""

from __future__ import annotations

import pytest

from src.core.persistence import (
    CURRENT_SAVE_VERSION,
    MemoryStorageBackend,
    SaveMemento,
    SaveValidationError,
    validate_and_migrate_save_payload,
)
from src.core.save_manager import SaveManager
from src.core.session import GameSession


def test_v1_payload_migrates_to_v2_with_defaults() -> None:
    v1_payload = {
        "save_version": 1,
        "slot_id": 2,
        "map_id": "briarwood_verge",
        "player_x": 5,
        "player_y": 8,
        "party": {"active_members": [{"id": "rowan", "name": "Rowan", "level": 3}]},
    }
    migrated = validate_and_migrate_save_payload(v1_payload)
    assert migrated["save_version"] == CURRENT_SAVE_VERSION == 2
    assert migrated["difficulty"] == "classic"
    assert migrated["ng_plus_cycle"] == 0
    assert migrated["opened_chests"] == []
    assert migrated["equipment_upgrades"] == {}

    memento = SaveMemento.from_dict(v1_payload)
    assert memento.save_version == 2
    assert memento.map_id == "briarwood_verge"


def test_v2_session_round_trip() -> None:
    backend = MemoryStorageBackend()
    sm = SaveManager(backend=backend)
    s1 = GameSession(save_manager=sm, seed=99)
    s1.initialize_new_game()
    s1.difficulty = "tactical"
    s1.ng_plus_cycle = 1
    s1.opened_chests = ["oakhaven_chest_1"]
    s1.equipment_upgrades = {"sunwarden_blade": 2}
    s1.achievements = ["first_victory"]

    assert s1.save_game(slot_id=1) is True

    s2 = GameSession(save_manager=sm, seed=1)
    assert s2.load_game(slot_id=1) is True
    assert s2.difficulty == "tactical"
    assert s2.ng_plus_cycle == 1
    assert s2.opened_chests == ["oakhaven_chest_1"]
    assert s2.equipment_upgrades == {"sunwarden_blade": 2}
    assert s2.achievements == ["first_victory"]


def test_future_save_version_rejected() -> None:
    with pytest.raises(SaveValidationError):
        validate_and_migrate_save_payload(
            {"save_version": 999, "party": {"active_members": []}}
        )
