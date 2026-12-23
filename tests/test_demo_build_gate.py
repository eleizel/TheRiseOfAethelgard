"""Tests for V2-4.3: Act I Demo Vertical Slice gate and SaveMemento v2 transfer."""

from __future__ import annotations

from src.core.config import (
    DEMO_ALLOWED_MAPS,
    build_demo_cliffhanger_dialogue,
    check_demo_map_gate,
    is_demo_build,
)
from src.core.save_manager import SaveManager
from src.core.session import GameSession


def test_demo_gate_allows_all_10_act1_maps() -> None:
    assert len(DEMO_ALLOWED_MAPS) == 10
    for map_id in DEMO_ALLOWED_MAPS:
        allowed, msg = check_demo_map_gate(map_id, demo_mode=True)
        assert allowed is True
        assert msg is None


def test_demo_gate_blocks_act2_and_returns_cliffhanger() -> None:
    for blocked_map in ("amberfell_town", "lyceum_courtyard", "aethelgard_coronation_hall"):
        allowed, msg = check_demo_map_gate(blocked_map, demo_mode=True)
        assert allowed is False
        assert msg and len(msg) > 20

        full_allowed, full_msg = check_demo_map_gate(blocked_map, demo_mode=False)
        assert full_allowed is True
        assert full_msg is None


def test_is_demo_build_env_var(monkeypatch) -> None:
    monkeypatch.delenv("AETHELGARD_DEMO", raising=False)
    assert is_demo_build() is False
    monkeypatch.setenv("AETHELGARD_DEMO", "1")
    assert is_demo_build() is True


def test_build_demo_cliffhanger_dialogue() -> None:
    tree = build_demo_cliffhanger_dialogue("amberfell_town")
    assert tree.id == "demo_act1_cliffhanger"
    assert tree.start_node_id == "n1"
    assert "n1" in tree.nodes and "n2" in tree.nodes


def test_demo_autosave_slot0_transfers_to_full_game(monkeypatch) -> None:
    save_mgr = SaveManager()

    monkeypatch.setenv("AETHELGARD_DEMO", "1")
    demo_session = GameSession(save_manager=save_mgr, seed=99)
    demo_session.initialize_new_game()
    demo_session.map_id = "amberfell_pass_north"
    demo_session.party.gold = 777
    demo_session.party.quest_flags["varrick_defeated"] = True
    assert demo_session.save_game(slot_id=0) is True

    monkeypatch.setenv("AETHELGARD_DEMO", "0")
    full_session = GameSession(save_manager=save_mgr, seed=99)
    assert full_session.load_game(slot_id=0) is True
    assert full_session.map_id == "amberfell_pass_north"
    assert full_session.party.gold == 777
    assert full_session.party.quest_flags.get("varrick_defeated") is True
