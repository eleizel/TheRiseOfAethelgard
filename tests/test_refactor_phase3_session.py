from __future__ import annotations

from src.core.persistence import FileStorageBackend
from src.core.save_manager import SaveManager
from src.core.session import GameSession
from src.systems.exploration.navigation_state import WorldNavigationState
from src.systems.progression.progression_service import ProgressionService


def test_world_navigation_state_lifecycle():
    nav = WorldNavigationState()
    assert nav.map_id == "oakhaven_village"
    assert "oakhaven_village" in nav.discovered_maps

    nav.set_location("amberfell_town", 12, 8, pixel_x=384.0, pixel_y=256.0, sync=True)
    assert nav.map_id == "amberfell_town"
    assert nav.player_pixel_x == 384.0
    assert nav.needs_exploration_sync is True
    assert "amberfell_town" in nav.discovered_maps

    nav.queue_transition("lyceum_courtyard", 640.0, 630.0)
    assert nav.consume_transition() == ("lyceum_courtyard", 640.0, 630.0)
    assert nav.consume_transition() is None

    nav.reset_for_new_game()
    assert nav.map_id == "oakhaven_village"
    assert nav.pending_act_intro_id == "act1"
    assert nav.discovered_maps == {"oakhaven_village"}


def test_progression_service_unlock_and_rest():
    prog = ProgressionService()
    party, trees = prog.create_starting_party_and_trees()
    assert party.gold == 250
    assert prog.has_character(party, "rowan")
    assert not prog.has_character(party, "lyra")

    lyra = prog.unlock_character(party, trees, "lyra", skill_points_bonus=1)
    assert lyra is not None
    assert "lyra" in trees
    assert prog.has_character(party, "lyra")
    assert prog.unlock_character(party, trees, "lyra") is None

    lyra.current_hp = 1
    assert prog.rest_at_inn(party, cost=50) is True
    assert party.gold == 200
    assert lyra.current_hp == lyra.effective_stats.max_hp


def test_session_persistence_discovered_maps_and_legacy_fallback(tmp_path):
    backend = FileStorageBackend(base_dir=tmp_path)
    save_mgr = SaveManager(backend=backend)
    session = GameSession(save_manager=save_mgr, seed=99)
    session.initialize_new_game()
    session.map_id = "amberfell_town"
    session.map_id = "broken_light_priory"
    assert session.save_game(slot_id=1) is True

    restored = GameSession(save_manager=save_mgr, seed=1)
    assert restored.load_game(slot_id=1) is True
    assert restored.map_id == "broken_light_priory"
    assert {"oakhaven_village", "amberfell_town", "broken_light_priory"}.issubset(
        restored.navigation.discovered_maps
    )

    # Legacy memento without discovered_maps falls back to {memento.map_id}
    memento = restored.create_memento(slot_id=2)
    memento.party.pop("discovered_maps", None)
    legacy_session = GameSession(save_manager=save_mgr, seed=2)
    legacy_session.restore_from_memento(memento)
    assert legacy_session.navigation.discovered_maps == {"broken_light_priory"}
