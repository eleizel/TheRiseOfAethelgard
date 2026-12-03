from __future__ import annotations

from src.core.fsm import GameMode
from src.core.session import GameSession
from src.data.enemies import ENEMY_TEMPLATES
from src.data.items import ITEM_REGISTRY
from src.entities.actor import StatusType
from src.frontends.pygame_ce.views.dialogue_view import DialogueView
from src.systems.combat.action import ActionType, CombatAction
from src.systems.combat.round_combat import RoundCombat
from src.systems.exploration.encounter_system import EncounterSystem
from src.systems.exploration.map_data import load_map
from src.systems.shop.shop_system import (
    SHOP_REGISTRY,
    buy_item,
    calculate_junk_summary,
    get_sell_price,
    get_shop_stock,
    party_armory_tier,
    sell_all_junk,
    sell_item,
)


def test_armory_six_tier_scaling_and_stock():
    assert party_armory_tier(1.0) == 1
    assert party_armory_tier(5.0) == 1
    assert party_armory_tier(6.0) == 2
    assert party_armory_tier(15.0) == 3
    assert party_armory_tier(20.0) == 4
    assert party_armory_tier(25.0) == 5
    assert party_armory_tier(30.0) == 6

    for lvl, expected_tiers in [(3.0, {1}), (8.0, {1, 2}), (13.0, {2, 3}), (28.0, {5, 6})]:
        stock = get_shop_stock("oakhaven_armory", lvl)
        assert stock
        assert {it.tier for it in stock} == expected_tiers


def test_buy_sell_and_sell_all_junk_economy():
    session = GameSession(seed=42)
    session.initialize_new_game()
    party = session.party
    party.gold = 500
    party.add_item("beast_fang", 3)        # 18 G * 3 = 54 G (100% material)
    party.add_item("ancient_bark", 2)      # 32 G * 2 = 64 G (100% material)
    party.add_item("royal_succession_decree", 1)  # sellable=False

    ok, _ = buy_item(party, "healing_poultice", 2)
    assert ok is True
    assert party.gold == 470

    # Key item cannot be sold
    ok_key, _ = sell_item(party, "royal_succession_decree", 1)
    assert ok_key is False
    assert party.has_item("royal_succession_decree", 1)

    # Equipment/consumables sell at 50%
    sword_def = ITEM_REGISTRY["iron_broadsword"]
    assert get_sell_price(sword_def) == sword_def.value // 2

    units, gold = calculate_junk_summary(party)
    assert units == 5
    assert gold == 118

    sold_units, sold_gold = sell_all_junk(party)
    assert sold_units == 5
    assert sold_gold == 118
    assert party.gold == 588
    assert not party.has_item("beast_fang")
    assert not party.has_item("ancient_bark")
    assert party.has_item("royal_succession_decree", 1)


def test_consumables_party_heal_revive_and_buffs_in_combat():
    session = GameSession(seed=7)
    session.initialize_new_game()
    party = session.party
    party.add_item("field_mending_kit", 1)
    party.add_item("phoenix_incense", 1)
    party.add_item("warriors_tonic", 1)

    rowan, rachel = party.active_members[0], party.active_members[1]
    rowan.current_hp = 20
    rachel.current_hp = 0  # KO'd

    from src.data.enemies import create_enemy

    enemy = create_enemy("thornvein_creeper", "e1")
    combat = RoundCombat(party=party, enemies=[enemy], event_bus=session.event_bus, seed=7)

    # Revive Rachel with 100% HP
    res1 = combat._execute_action(
        CombatAction(
            actor_id=rowan.id,
            is_player=True,
            action_type=ActionType.ITEM,
            target_id=rachel.id,
            item_id="phoenix_incense",
        )
    )
    assert res1 is not None
    assert rachel.current_hp == rachel.effective_stats.max_hp

    # Party-wide heal
    res2 = combat._execute_action(
        CombatAction(
            actor_id=rowan.id,
            is_player=True,
            action_type=ActionType.ITEM,
            target_id=rowan.id,
            item_id="field_mending_kit",
        )
    )
    assert res2 is not None
    assert rowan.current_hp > 20

    # Buff tonic
    res3 = combat._execute_action(
        CombatAction(
            actor_id=rowan.id,
            is_player=True,
            action_type=ActionType.ITEM,
            target_id=rowan.id,
            item_id="warriors_tonic",
        )
    )
    assert res3 is not None
    assert any(s.status == StatusType.ATTACK_UP for s in rowan.statuses)


def test_all_enemy_loot_drops_registered_and_shop_interiors_valid():
    for eid, tpl in ENEMY_TEMPLATES.items():
        for item_id, _chance in tpl.get("loot_drops", []):
            assert item_id in ITEM_REGISTRY, f"{eid} drops unregistered item {item_id}"

    new_interiors = [
        "armory_interior_amberfell",
        "shop_interior_amberfell",
        "armory_interior_priory",
        "shop_interior_priory",
        "armory_interior_capital",
        "shop_interior_capital",
    ]
    for m_id in new_interiors:
        assert m_id in EncounterSystem.SAFE_ZONES
        zmap = load_map(m_id)
        assert zmap.pixel_width == 640 and zmap.pixel_height == 360
        assert any(t.trigger_type == "transition" for t in zmap.triggers)
        assert any(t.trigger_type == "dialogue" for t in zmap.triggers)

    # OPEN_SHOP trigger transitions DialogueState -> GameMode.SHOP
    session = GameSession(seed=1)
    session.initialize_new_game()
    assert session.transition_to(GameMode.DIALOGUE)
    dv = DialogueView(session=session)
    dv._execute_action_trigger("OPEN_SHOP:capital_armory")
    assert session.current_mode == GameMode.SHOP
    assert session.pending_shop_id == "capital_armory"
    assert "capital_armory" in SHOP_REGISTRY
