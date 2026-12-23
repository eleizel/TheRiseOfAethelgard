"""Tests for Fase 4: Normalized domain protocols and typed service contracts."""

from __future__ import annotations

from src.core.contracts import (
    CombatantProtocol,
    EquipmentStatDeltas,
    SellJunkResult,
    SerializableProtocol,
    ShopTransactionResult,
    TrackedQuestSummary,
    VictoryRewards,
)
from src.core.session import GameSession
from src.data.enemies import create_enemy
from src.systems.combat.round_combat import RoundCombat
from src.systems.menu.menu_controller import CampMenuController
from src.systems.shop.shop_system import buy_item, sell_all_junk, sell_item


def test_combatant_and_serializable_protocols():
    session = GameSession(seed=42)
    session.initialize_new_game()
    rowan = session.party.active_members[0]
    enemy = create_enemy("thornvein_creeper", "e1")

    assert isinstance(rowan, CombatantProtocol)
    assert isinstance(enemy, CombatantProtocol)
    assert isinstance(rowan, SerializableProtocol)
    assert isinstance(enemy, SerializableProtocol)
    assert isinstance(session.party, SerializableProtocol)


def test_victory_rewards_contract_and_dict_compatibility():
    session = GameSession(seed=42)
    session.initialize_new_game()
    enemy = create_enemy("thornvein_creeper", "e1")
    enemy.exp_reward = 100
    enemy.gold_reward = 50

    combat = RoundCombat(party=session.party, enemies=[enemy], seed=1)
    assert isinstance(combat.victory_rewards, VictoryRewards)
    combat._award_victory_rewards()

    rewards = combat.victory_rewards
    assert isinstance(rewards, VictoryRewards)
    assert rewards.total_exp == 100
    assert rewards.total_gold == 50
    assert rewards["total_exp"] == 100
    assert rewards.get("reserve_exp", 0) == 0
    assert "dropped_items" in rewards
    assert rewards.to_dict()["total_gold"] == 50


def test_equipment_stat_deltas_contract():
    session = GameSession(seed=42)
    session.initialize_new_game()
    rowan = session.party.active_members[0]
    ctrl = CampMenuController(session)

    deltas = ctrl.compute_equipment_stat_deltas(rowan, 0, "sunwarden_blade")
    assert isinstance(deltas, EquipmentStatDeltas)
    assert deltas.attack == 10
    assert deltas["attack"] == 10
    assert deltas.get("defense") == 3


def test_tracked_quest_summary_contract_and_unpacking():
    session = GameSession(seed=42)
    session.initialize_new_game()
    tracked = session.quest_manager.get_tracked_quest()
    assert tracked is not None
    assert isinstance(tracked, TrackedQuestSummary)
    assert tracked.title
    assert isinstance(tracked.step_label, str)

    defn, prog, step = tracked
    assert defn is tracked.definition
    assert prog is tracked.progress
    assert step is tracked.step


def test_shop_transaction_and_sell_junk_contracts():
    session = GameSession(seed=42)
    session.initialize_new_game()
    session.party.gold = 500

    res = buy_item(session.party, "healing_poultice", 2)
    assert isinstance(res, ShopTransactionResult)
    assert res.success is True
    assert res.quantity == 2
    assert res.gold_delta < 0
    ok, msg = res
    assert ok is True and "Bought" in msg

    s_res = sell_item(session.party, "healing_poultice", 1)
    assert isinstance(s_res, ShopTransactionResult)
    assert s_res.success is True
    assert s_res.gold_delta > 0

    from src.data.items import ITEM_REGISTRY, ItemType

    mat_id = next(k for k, v in ITEM_REGISTRY.items() if v.item_type == ItemType.MATERIAL and v.sellable)
    session.party.add_item(mat_id, 3)
    j_res = sell_all_junk(session.party)
    assert isinstance(j_res, SellJunkResult)
    assert j_res.units_sold >= 3
    assert j_res.gold_earned > 0
    units, gold = j_res
    assert units == j_res.units_sold and gold == j_res.gold_earned
