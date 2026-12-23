"""Tests for Mejora 3: Special equipment effects, Reserve EXP sharing, and Reserve management."""

from __future__ import annotations

import os

from src.core.session import GameSession
from src.data.characters import create_character
from src.data.enemies import create_enemy
from src.data.items import ITEM_REGISTRY
from src.entities.actor import StatusType
from src.entities.item_models import format_item_special_effects
from src.frontends.pygame_ce.ui_manager import GameUIManager
from src.frontends.pygame_ce.views.menu_view import MenuView
from src.systems.combat.action import ActionType, CombatAction
from src.systems.combat.combat_service import CombatCommandService
from src.systems.combat.round_combat import CombatPhase, RoundCombat


def test_equipment_passive_statuses_applied_at_combat_start():
    session = GameSession(seed=42)
    session.initialize_new_game()
    rowan = session.party.active_members[0]
    rowan.equipment.armor = "bloomweave_vestments"
    rowan.equipment.accessory = "swift_pendant"

    combat = RoundCombat(party=session.party, enemies=[create_enemy("thornvein_creeper", "e1")], seed=1)
    statuses = {s.status for s in rowan.statuses}
    assert StatusType.REGEN in statuses
    assert StatusType.SPEED_UP in statuses
    assert combat.phase == CombatPhase.COMMAND_INPUT


def test_equipment_status_immunities_block_matching_statuses():
    session = GameSession(seed=42)
    session.initialize_new_game()
    rowan = session.party.active_members[0]
    rowan.equipment.armor = "sunwarden_plate"  # Immune: STUN, BLEED
    rowan.equipment.accessory = "silver_ring"  # Immune: POISON

    combat = RoundCombat(party=session.party, enemies=[create_enemy("thornvein_creeper", "e1")], seed=1)
    combat._apply_status(rowan, StatusType.POISON, duration=3, magnitude=5)
    combat._apply_status(rowan, StatusType.STUN, duration=2, magnitude=0)
    combat._apply_status(rowan, StatusType.BLEED, duration=3, magnitude=5)
    statuses = {s.status for s in rowan.statuses}
    assert StatusType.POISON not in statuses
    assert StatusType.STUN not in statuses
    assert StatusType.BLEED not in statuses


def test_equipment_on_hit_and_on_hit_received_statuses():
    session = GameSession(seed=42)
    session.initialize_new_game()
    rowan = session.party.active_members[0]
    rowan.equipment.weapon = "sunfire_blade"  # 30% BURN on hit
    rowan.equipment.armor = "witchfire_shawl"  # 30% BURN on hit received

    enemy = create_enemy("thornvein_creeper", "e1")
    enemy.stats.max_hp = 9999
    enemy.current_hp = 9999

    # Force rng.random() -> 0.0 so 30% procs always trigger
    combat = RoundCombat(party=session.party, enemies=[enemy], seed=1)
    combat.rng.random = lambda: 0.0  # type: ignore[method-assign]

    atk_action = CombatCommandService.build_player_action(
        actor_id=rowan.id,
        action_type=ActionType.ATTACK,
        target_id=enemy.id,
        ability_id="basic_attack",
    )
    combat._execute_action(atk_action)
    assert any(s.status == StatusType.BURN for s in enemy.statuses)

    # Enemy attacks Rowan -> witchfire_shawl burns enemy
    enemy.statuses.clear()
    enemy.stats.attack = 50
    enemy_action = CombatAction(
        actor_id=enemy.id,
        is_player=False,
        action_type=ActionType.ATTACK,
        target_id=rowan.id,
        ability_id="basic_attack",
    )
    combat._execute_action(enemy_action)
    assert any(s.status == StatusType.BURN for s in enemy.statuses)


def test_reserve_exp_sharing_in_round_combat():
    session = GameSession(seed=42)
    session.initialize_new_game()
    reserve_char = create_character("melissa", level=1)
    session.party.reserve_members.append(reserve_char)
    assert reserve_char in session.party.reserve_members
    start_level = reserve_char.level

    enemy = create_enemy("thornvein_creeper", "e1")
    enemy.exp_reward = 200
    combat = RoundCombat(party=session.party, enemies=[enemy], seed=1)
    combat._award_victory_rewards()

    exp_per_active = combat.victory_rewards["exp_per_member"]
    expected_reserve = int(round(exp_per_active * RoundCombat.RESERVE_EXP_SHARE_RATIO))
    assert combat.victory_rewards["reserve_exp"] == expected_reserve
    assert reserve_char.level > start_level


def test_menu_view_manages_reserve_members_and_displays_special_effects():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    session = GameSession(seed=42)
    session.initialize_new_game()
    melissa = create_character("melissa", level=1)
    session.party.reserve_members.append(melissa)
    assert melissa in session.party.reserve_members

    ui_mgr = GameUIManager((1280, 720))
    mv = MenuView(session=session, ui_manager=ui_mgr)
    members = mv.controller.get_manageable_members()
    assert melissa in members

    # Special effects formatting
    effects = format_item_special_effects(ITEM_REGISTRY["sunfire_blade"])
    assert any("Burn" in e for e in effects)
    html_out = mv._format_equipment_picker_preview_html(melissa, 0, "sunfire_blade")
    assert "On Hit: 30% Burn" in html_out
