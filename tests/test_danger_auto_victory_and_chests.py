"""Tests for Encounter Danger Indicator, Auto-Victory rules, and persistent chests."""

from __future__ import annotations

from src.core.persistence import MemoryStorageBackend
from src.core.save_manager import SaveManager
from src.core.session import GameSession
from src.data.enemies import create_enemy
from src.systems.exploration.encounter_system import (
    EncounterSystem,
    can_auto_win_encounter,
    open_chest_trigger,
    resolve_auto_victory,
)
from src.systems.exploration.map_data import TriggerZone


def test_danger_ratio_and_auto_victory_rules() -> None:
    es = EncounterSystem(seed=1)
    assert es.get_danger_ratio("oakhaven_village_main") == 0.0
    es.step_counter = 225.0
    assert 0.0 < es.get_danger_ratio("briarwood_verge") <= 1.0

    session = GameSession(seed=7)
    session.initialize_new_game()
    for m in session.party.active_members:
        m.level = 12

    weak_local = [create_enemy("thornvein_creeper", "e1", level=2)]
    assert can_auto_win_encounter(session.party, weak_local, auto_victory_enabled=True) is True
    assert can_auto_win_encounter(session.party, weak_local, auto_victory_enabled=False) is False

    # Injected ASTRAL_VOID NEVER triggers Auto-Victory
    injected = [create_enemy("stareater_wisp", "v1", level=2)]
    injected[0].is_astral_injection = True
    assert can_auto_win_encounter(session.party, injected, auto_victory_enabled=True) is False

    # Elite NEVER triggers Auto-Victory
    elite = [create_enemy("corrupted_treant", "el1", level=2)]
    assert can_auto_win_encounter(session.party, elite, auto_victory_enabled=True) is False

    gold_before = session.party.gold
    rewards = resolve_auto_victory(session, weak_local)
    assert rewards.total_exp > 0
    assert session.party.gold == gold_before + rewards.total_gold


def test_persistent_chest_trigger_round_trip() -> None:
    backend = MemoryStorageBackend()
    sm = SaveManager(backend=backend)
    session = GameSession(save_manager=sm, seed=8)
    session.initialize_new_game()

    chest = TriggerZone(
        id="briarwood_chest_1",
        trigger_type="chest",
        x=100,
        y=100,
        width=32,
        height=32,
        chest_item_id="healing_poultice",
        chest_qty=2,
        chest_gold=75,
    )
    gold_before = session.party.gold
    ok, msg = open_chest_trigger(session, chest)
    assert ok is True and "Opened chest" in msg
    assert session.party.gold == gold_before + 75
    assert open_chest_trigger(session, chest)[0] is False

    assert session.save_game(slot_id=1) is True
    s2 = GameSession(save_manager=sm, seed=1)
    assert s2.load_game(slot_id=1) is True
    assert "briarwood_chest_1" in s2.opened_chests
    assert open_chest_trigger(s2, chest)[0] is False


def test_all_map_chests_valid_and_collision_free() -> None:
    import pathlib

    from src.data.items import ITEM_REGISTRY
    from src.systems.exploration.map_data import load_map

    maps_dir = pathlib.Path("assets/maps")
    chests: list[tuple[str, object]] = []
    seen_ids: set[str] = set()
    for p in sorted(maps_dir.iterdir()):
        if not (p / "map.json").exists():
            continue
        tm = load_map(p.name)
        for trig in tm.triggers:
            if trig.trigger_type == "chest":
                assert trig.id not in seen_ids, f"Duplicate chest id: {trig.id}"
                seen_ids.add(trig.id)
                if trig.chest_item_id:
                    assert trig.chest_item_id in ITEM_REGISTRY, f"Unknown chest item: {trig.chest_item_id}"
                assert not tm.is_rect_colliding(trig.x, trig.y, trig.width, trig.height), (
                    f"Chest {trig.id} in {p.name} collides at ({trig.x}, {trig.y})"
                )
                chests.append((p.name, trig))
    assert len(chests) >= 25


def test_hd2d_renderer_draws_closed_and_opened_chest_differently() -> None:
    import pygame

    from src.frontends.pygame_ce.hd2d_renderer import HD2DRenderer
    from src.systems.exploration.map_data import load_map

    pygame.init()
    tm = load_map("briarwood_verge")
    chest = next(t for t in tm.triggers if t.id == "briarwood_chest_1")
    renderer = HD2DRenderer(view_width=640, view_height=360)
    cam_x = max(0.0, float(chest.x) - 320.0)
    cam_y = max(0.0, float(chest.y) - 180.0)

    surf_closed = pygame.Surface((640, 360))
    renderer.render_map(
        dest_surf=surf_closed,
        tilemap=tm,
        cam_x=cam_x,
        cam_y=cam_y,
        player_x=0.0,
        player_y=0.0,
        player_moving=False,
        player_facing="down",
        opened_chests=frozenset(),
    )
    surf_opened = pygame.Surface((640, 360))
    renderer.render_map(
        dest_surf=surf_opened,
        tilemap=tm,
        cam_x=cam_x,
        cam_y=cam_y,
        player_x=0.0,
        player_y=0.0,
        player_moving=False,
        player_facing="down",
        opened_chests=frozenset({"briarwood_chest_1"}),
    )

    sx = int(chest.x - cam_x)
    sy = int(chest.y - cam_y)
    diffs = 0
    for dx in range(4, 28, 4):
        for dy in range(4, 28, 4):
            if surf_closed.get_at((sx + dx, sy + dy)) != surf_opened.get_at((sx + dx, sy + dy)):
                diffs += 1
    assert diffs > 0
