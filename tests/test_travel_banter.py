"""Tests for Travel Banter skits and Astral Weaving bond-sealing dialogues."""

from __future__ import annotations

from src.core.persistence import MemoryStorageBackend
from src.core.save_manager import SaveManager
from src.core.session import GameSession
from src.data.story.banter_data import build_bond_seal_dialogue
from src.systems.dialogue.banter_manager import BanterManager


def test_travel_banter_filtering_seen_and_persistence() -> None:
    backend = MemoryStorageBackend()
    sm = SaveManager(backend=backend)
    session = GameSession(save_manager=sm, seed=1)
    session.initialize_new_game()
    session.map_id = "oakhaven_village_main"

    avail = BanterManager.get_available_banters(session)
    assert any(b.id == "banter_oakhaven_vow" for b in avail)
    assert all(b.id != "banter_amberfell_hunt" for b in avail)

    BanterManager.mark_seen(session, "banter_oakhaven_vow")
    assert all(b.id != "banter_oakhaven_vow" for b in BanterManager.get_available_banters(session))

    assert session.save_game(slot_id=1) is True
    s2 = GameSession(save_manager=sm, seed=2)
    assert s2.load_game(slot_id=1) is True
    assert "banter_oakhaven_vow" in BanterManager.get_seen_ids(s2)


def test_bond_seal_dialogues_handcrafted_and_dynamic() -> None:
    hc = build_bond_seal_dialogue("rowan", "Rowan", "rachel", "Rachel")
    assert hc.id == "astral_bond_rachel_rowan"
    assert len(hc.nodes) >= 2

    dyn = build_bond_seal_dialogue("rowan", "Rowan", "caelen", "Caelen")
    assert dyn.id == "astral_bond_caelen_rowan"
    assert len(dyn.nodes) == 3
