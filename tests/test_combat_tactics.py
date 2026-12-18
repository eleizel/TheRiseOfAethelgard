from __future__ import annotations

from src.core.session import GameSession
from src.data.enemies import create_enemy
from src.entities.party import Party
from src.systems.combat.action import ActionType, CombatAction
from src.systems.combat.round_combat import RoundCombat, TurnOrderEntry


def test_party_discovers_and_persists_enemy_weaknesses_and_resistances():
    session = GameSession(seed=42)
    session.initialize_new_game()
    party = session.party
    enemy = create_enemy("thornvein_creeper", "e1")  # weaknesses=["FIRE"], resistances=["EARTH"]
    assert party.discovered_weaknesses == {}
    assert party.discovered_resistances == {}

    combat = RoundCombat(party=party, enemies=[enemy], event_bus=session.event_bus, seed=42)
    rowan = party.active_members[0]

    # Hit with FIRE (weakness)
    res_fire = combat._execute_action(
        CombatAction(
            actor_id=rowan.id,
            is_player=True,
            action_type=ActionType.ABILITY,
            target_id=enemy.id,
            ability_id="pyro_flask",
        )
    )
    assert res_fire is not None
    assert res_fire.weakness_hit is True
    assert res_fire.resistance_hit is False
    assert "FIRE" in party.discovered_weaknesses.get("thornvein_creeper", [])

    # Hit with EARTH (resistance)
    res_earth = combat._execute_action(
        CombatAction(
            actor_id=rowan.id,
            is_player=True,
            action_type=ActionType.ABILITY,
            target_id=enemy.id,
            ability_id="briar_thorn",
        )
    )
    assert res_earth is not None
    assert res_earth.resistance_hit is True
    assert "EARTH" in party.discovered_resistances.get("thornvein_creeper", [])

    # Persistence roundtrip
    raw = party.to_dict()
    restored = Party.from_dict(raw)
    assert restored.discovered_weaknesses == party.discovered_weaknesses
    assert restored.discovered_resistances == party.discovered_resistances

    # Legacy save without keys defaults to {}
    raw.pop("discovered_weaknesses", None)
    raw.pop("discovered_resistances", None)
    legacy = Party.from_dict(raw)
    assert legacy.discovered_weaknesses == {}
    assert legacy.discovered_resistances == {}


def test_turn_order_preview_respects_speed_haste_and_defend_priority():
    from src.entities.actor import ActiveStatus, StatusType

    session = GameSession(seed=42)
    session.initialize_new_game()
    party = session.party
    enemy = create_enemy("thornvein_creeper", "e1")
    combat = RoundCombat(party=party, enemies=[enemy], event_bus=session.event_bus, seed=42)

    preview = combat.get_turn_order_preview()
    assert len(preview) == 3
    assert all(isinstance(e, TurnOrderEntry) for e in preview)
    assert [e.speed for e in preview] == sorted([e.speed for e in preview], reverse=True)

    # Equip Swift Pendant (+5 SPD) and apply SPEED_UP to Rowan so he outspeeds Rachel (15 eff SPD)
    rowan, rachel = party.active_members[0], party.active_members[1]
    rowan.equipment.accessory = "swift_pendant"
    rowan.statuses.append(ActiveStatus(status=StatusType.SPEED_UP, duration=2))
    preview_haste = combat.get_turn_order_preview()
    assert preview_haste[0].actor_id == rowan.id

    # Queue DEFEND for Rachel -> jumps to index 0 with is_defending=True
    combat.pending_player_actions.append(
        CombatAction(actor_id=rachel.id, is_player=True, action_type=ActionType.DEFEND)
    )
    preview_def = combat.get_turn_order_preview()
    assert preview_def[0].actor_id == rachel.id
    assert preview_def[0].is_defending is True

    # In ACTION_EXECUTION, preview mirrors remaining action_queue
    combat.start_round_execution()
    exec_preview = combat.get_turn_order_preview()
    assert [e.actor_id for e in exec_preview] == [a.actor_id for a in combat.action_queue]


def test_boss_phase2_triggers_once_below_half_hp():
    from src.entities.actor import StatusType

    session = GameSession(seed=42)
    session.initialize_new_game()
    boss = create_enemy("root_goliath", "boss_1")
    boss.current_hp = boss.stats.max_hp // 2  # <= 50%

    combat = RoundCombat(party=session.party, enemies=[boss], event_bus=session.event_bus, seed=42)
    combat.start_round_execution()

    assert boss.id in combat.boss_phase2_triggered
    assert any(s.status == StatusType.ATTACK_UP for s in boss.statuses)
    phase2_logs = [m for m in combat.combat_log if "Phase 2" in m]
    assert len(phase2_logs) == 1

    # Second round should NOT re-trigger Phase 2
    combat.round_number += 1
    combat.start_round_execution()
    assert len([m for m in combat.combat_log if "Phase 2" in m]) == 1


def test_boss_telegraphs_heavy_attack_and_defend_mitigates_and_stun_interrupts():
    from src.entities.actor import ActiveStatus, StatusType

    session = GameSession(seed=42)
    session.initialize_new_game()
    boss = create_enemy("root_goliath", "boss_1")
    combat = RoundCombat(party=session.party, enemies=[boss], event_bus=session.event_bus, seed=42)

    # Round 3 -> boss telegraphs heavy ability instead of firing immediately
    combat.round_number = 3
    combat.start_round_execution()
    assert boss.id in combat.telegraphed_actions
    telegraphed_ab = combat.telegraphed_actions[boss.id]
    res_charge = combat.step_next_action()
    assert res_charge is not None
    assert res_charge.action_name == "Charging"

    # Round 4 -> boss fires telegraphed ability with is_telegraphed=True
    rowan = session.party.active_members[0]
    rowan.current_hp = rowan.effective_stats.max_hp
    combat.round_number = 4
    combat.pending_player_actions = [
        CombatAction(actor_id=rowan.id, is_player=True, action_type=ActionType.DEFEND),
    ]
    combat.start_round_execution()
    assert boss.id not in combat.telegraphed_actions
    # Execute Rowan's DEFEND then Boss's telegraphed strike
    r1 = combat.step_next_action()
    assert r1 is not None and r1.action_name == "Defend"
    r2 = combat.step_next_action()
    assert r2 is not None
    assert r2.is_telegraphed is True
    assert r2.ability_id == telegraphed_ab

    # Stun interrupts telegraphed attack
    combat.telegraphed_actions[boss.id] = "spore_burst"
    boss.statuses.append(ActiveStatus(status=StatusType.STUN, duration=1))
    stun_res = combat._execute_action(
        CombatAction(
            actor_id=boss.id,
            is_player=False,
            action_type=ActionType.ABILITY,
            target_id=rowan.id,
            ability_id="spore_burst",
            is_telegraphed=True,
        )
    )
    assert stun_res is not None
    assert "interrupted" in stun_res.message.lower()
    assert boss.id not in combat.telegraphed_actions


def test_combat_view_renders_turn_order_weaknesses_telegraph_and_tooltips():
    import os

    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    import pygame

    from src.frontends.pygame_ce.ui_manager import GameUIManager
    from src.frontends.pygame_ce.views.combat_view import CombatView

    session = GameSession(seed=42)
    session.initialize_new_game()
    session.party.record_enemy_affinity("root_goliath", "FIRE", is_weakness=True)
    boss = create_enemy("root_goliath", "boss_1")  # weaknesses=["FIRE", "HOLY"]
    combat = RoundCombat(party=session.party, enemies=[boss], event_bus=session.event_bus, seed=42)
    combat.telegraphed_actions[boss.id] = "root_slam"
    session.combat = combat

    ui_mgr = GameUIManager((1280, 720))
    cv = CombatView(session=session, ui_manager=ui_mgr)
    cv.on_enter()

    canvas = pygame.Surface((640, 360))
    screen = pygame.Surface((1280, 720))

    for mode in ("MAIN", "SKILLS", "ITEMS", "TARGET"):
        cv.menu_mode = mode
        cv._rebuild_ui()
        cv.draw(canvas)
        cv.draw_screen_overlay(screen)

    cv.menu_mode = "SKILLS"
    skill_tip = cv._format_bottom_tooltip()
    assert "MP:" in skill_tip and "Pwr:" in skill_tip

    cv.menu_mode = "ITEMS"
    item_tip = cv._format_bottom_tooltip()
    assert "HP" in item_tip or "MP" in item_tip or "x" in item_tip
