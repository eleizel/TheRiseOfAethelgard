"""Fase 5 consolidated regression & integration tests for startup, combat, persistence, and navigation."""

from __future__ import annotations

import json
import os
import time

from src.core.contracts import (
    EquipmentStatDeltas,
    SellJunkResult,
    ShopTransactionResult,
    TrackedQuestSummary,
    VictoryRewards,
    ViewProtocol,
)
from src.core.persistence import SaveMemento
from src.core.session import GameSession
from src.data.characters import create_character
from src.data.enemies import create_enemy
from src.data.items import ITEM_REGISTRY, ItemType
from src.entities.actor import StatusType
from src.frontends.pygame_ce.app import PygameApp
from src.frontends.pygame_ce.ui_manager import GameUIManager
from src.frontends.pygame_ce.views.exploration_view import ExplorationView
from src.systems.combat.action import ActionType
from src.systems.combat.combat_service import CombatCommandService
from src.systems.combat.round_combat import CombatPhase, RoundCombat
from src.systems.exploration.fast_travel import FAST_TRAVEL_HUBS, get_unlocked_hubs
from src.systems.menu.menu_controller import CampMenuController
from src.systems.shop.shop_system import buy_item, sell_all_junk


def test_regression_startup_and_view_protocols():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    t0 = time.perf_counter()
    app = PygameApp(headless=True)
    elapsed = time.perf_counter() - t0
    assert elapsed < 10.0

    for view in app.views.values():
        assert isinstance(view, ViewProtocol)

    app.update(0.016)
    app.draw()


def test_regression_full_combat_lifecycle_and_rewards():
    session = GameSession(seed=42)
    session.initialize_new_game()
    rowan = session.party.active_members[0]
    rowan.equipment.armor = "bloomweave_vestments"  # Passive REGEN

    reserve_char = create_character("melissa", level=1)
    session.party.reserve_members.append(reserve_char)
    start_reserve_lvl = reserve_char.level

    enemy = create_enemy("thornvein_creeper", "e1")
    enemy.current_hp = 1
    enemy.exp_reward = 200
    enemy.gold_reward = 75

    combat = RoundCombat(party=session.party, enemies=[enemy], seed=1)
    assert any(s.status == StatusType.REGEN for s in rowan.statuses)

    for member in list(combat.living_party):
        act = CombatCommandService.build_player_action(
            actor_id=member.id,
            action_type=ActionType.ATTACK,
            target_id=enemy.id,
            ability_id="basic_attack",
        )
        combat.queue_player_action(act)

    # Step through execution until VICTORY
    for _ in range(10):
        if combat.phase == CombatPhase.VICTORY:
            break
        combat.step_next_action()

    assert combat.phase == CombatPhase.VICTORY
    assert isinstance(combat.victory_rewards, VictoryRewards)
    assert combat.victory_rewards.total_exp == 200
    assert combat.victory_rewards.reserve_exp > 0
    assert combat.victory_rewards.total_gold == 75
    assert rowan.statuses == []
    assert reserve_char.level > start_reserve_lvl


def test_regression_save_load_roundtrip_full_state(tmp_path):
    session = GameSession(seed=42)
    session.initialize_new_game()
    session.party.gold = 1234
    session.party.add_item("healing_poultice", 4)
    session.play_time_seconds = 98.5
    session.navigation.discovered_maps.add("amberfell_town")

    rowan = session.party.active_members[0]
    rowan.equipment.weapon = "sunfire_blade"
    tree = session.skill_trees[rowan.id]
    unlockable = next(nid for nid in tree.nodes if tree.can_unlock(nid, rowan.skill_points)[0])
    res = CampMenuController(session).unlock_skill_node(rowan, unlockable)
    assert res.success is True

    save_path = tmp_path / "slot1.json"
    save_path.write_text(json.dumps(session.persistence.build_memento(session).to_dict()), encoding="utf-8")

    loaded_memento = SaveMemento.from_dict(json.loads(save_path.read_text(encoding="utf-8")))
    assert loaded_memento is not None
    restored = GameSession(seed=1)
    restored.persistence.apply_memento(restored, loaded_memento)

    assert restored.party.gold == 1234
    assert restored.party.inventory.get("healing_poultice") == 8
    assert restored.party.active_members[0].equipment.weapon == "sunfire_blade"
    assert unlockable in restored.skill_trees[rowan.id].unlocked_nodes
    assert "amberfell_town" in restored.navigation.discovered_maps
    assert restored.play_time_seconds == 98.5


def test_regression_navigation_and_fast_travel_flow():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    ui_mgr = GameUIManager((1280, 720))
    session = GameSession(seed=42)
    session.initialize_new_game()

    ev = ExplorationView(session=session, ui_manager=ui_mgr)
    ev.on_enter()
    try:
        for hub in (FAST_TRAVEL_HUBS[0], FAST_TRAVEL_HUBS[1], FAST_TRAVEL_HUBS[-1]):
            ev.switch_map(hub.map_id, hub.spawn_x, hub.spawn_y)
            assert not ev.current_map.is_rect_colliding(ev.player_x, ev.player_y, 24, 24)
            assert hub.map_id in session.navigation.discovered_maps

        unlocked = get_unlocked_hubs(session.navigation.discovered_maps)
        assert len(unlocked) >= 3
    finally:
        ev.on_exit()


def test_regression_decoupled_services_integrated_flow():
    session = GameSession(seed=42)
    session.initialize_new_game()
    session.party.gold = 2000

    melissa = create_character("melissa", level=1)
    session.party.reserve_members.append(melissa)

    buy_res = buy_item(session.party, "sunwarden_blade", 1)
    assert isinstance(buy_res, ShopTransactionResult)
    assert buy_res.success is True

    ctrl = CampMenuController(session)
    assert melissa in ctrl.get_manageable_members()

    deltas = ctrl.compute_equipment_stat_deltas(melissa, 0, "sunwarden_blade")
    assert isinstance(deltas, EquipmentStatDeltas)
    assert deltas.attack > 0

    eq_res = ctrl.equip_slot_item(melissa, 0, "sunwarden_blade")
    assert eq_res.success is True

    mat_id = next(k for k, v in ITEM_REGISTRY.items() if v.item_type == ItemType.MATERIAL and v.sellable)
    session.party.add_item(mat_id, 2)
    junk_res = sell_all_junk(session.party)
    assert isinstance(junk_res, SellJunkResult)
    assert junk_res.units_sold >= 2

    tracked = session.quest_manager.get_tracked_quest()
    assert isinstance(tracked, TrackedQuestSummary)
    assert tracked.title
