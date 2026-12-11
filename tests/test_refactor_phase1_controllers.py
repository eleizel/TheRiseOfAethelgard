"""Pure-domain unit tests for Fase 1 decoupled controllers (no pygame/frontend imports)."""

from __future__ import annotations

from src.core.fsm import GameMode
from src.core.session import GameSession
from src.data.items import ITEM_REGISTRY  # loaded before story modules until Fase 2
from src.systems.combat.action import ActionType
from src.systems.combat.combat_service import CombatCommandService
from src.systems.combat.round_combat import RoundCombat
from src.systems.combat.victory_hooks import apply_combat_victory_hooks
from src.systems.dialogue.dialogue_controller import DialogueController
from src.systems.menu.menu_controller import CampMenuController


def test_camp_menu_controller_field_items_gear_and_skills() -> None:
    assert ITEM_REGISTRY
    session = GameSession(seed=11)
    session.initialize_new_game()
    ctrl = CampMenuController(session)

    assert ctrl.get_tab_labels() == [
        "Roster",
        "Inventory",
        "Equipment",
        "Skill Trees",
        "Quests",
        "Save Game",
        "Return",
    ]

    # Material / combat-only tonic rejected in field
    needs_picker, mat_res = ctrl.activate_inventory_item("ancient_bark")
    assert needs_picker is False
    assert mat_res.success is False

    needs_picker, tonic_res = ctrl.activate_inventory_item("warriors_tonic")
    assert needs_picker is False
    assert "combat" in tonic_res.message.lower()

    # Field healing poultice heals damaged character
    rowan = session.party.active_members[0]
    rowan.current_hp = max(1, rowan.current_hp - 30)
    hp_before = rowan.current_hp
    needs_picker, _ = ctrl.activate_inventory_item("healing_poultice")
    assert needs_picker is True
    res = ctrl.apply_inventory_item_to_target("healing_poultice", rowan)
    assert res.success is True
    assert res.close_picker is True
    assert rowan.current_hp > hp_before

    # Equipment swap returns old gear to inventory and equips new gear
    old_weapon = rowan.equipment.weapon
    options = ctrl.get_compatible_equipment_options(0)
    assert "sunwarden_blade" in options
    eq_res = ctrl.equip_slot_item(rowan, 0, "sunwarden_blade")
    assert eq_res.success is True
    assert rowan.equipment.weapon == "sunwarden_blade"
    if old_weapon:
        assert session.party.has_item(old_weapon)

    # Roster reorder guard on slot 0 vs valid reorder with 3+ members
    assert ctrl.can_start_reorder(0).success is False
    session.unlock_character("lyra")
    assert ctrl.can_start_reorder(1).success is True
    new_idx, msg = ctrl.move_roster_member(1, 1)
    assert new_idx == 2 and msg is not None
    assert session.party.active_members[2].id == "rachel"

    # Quest tracking
    entries = ctrl.get_quest_entries()
    assert ("shadow_in_briarwood", False) in entries
    assert ctrl.track_quest("shadow_in_briarwood", False).success is True
    assert ctrl.track_quest("shadow_in_briarwood", True).success is False


def test_combat_command_service_and_victory_hooks_pure_domain() -> None:
    from src.data.enemies import create_enemy

    session = GameSession(seed=22)
    session.initialize_new_game()
    rowan = session.party.active_members[0]

    consumables = CombatCommandService.get_combat_consumables(session.party)
    assert "healing_poultice" in consumables
    assert "sunwarden_blade" not in consumables

    enemy = create_enemy("mandragora_matron", "matron_1")
    combat = RoundCombat(party=session.party, enemies=[enemy], event_bus=session.event_bus, seed=22)

    enemy_targets = CombatCommandService.get_valid_targets(combat, ActionType.ATTACK, "basic_attack")
    assert enemy_targets == [enemy]
    ally_targets = CombatCommandService.get_valid_targets(combat, ActionType.ITEM, None)
    assert len(ally_targets) == 2
    assert CombatCommandService.is_fixed_scope(ActionType.ATTACK, "basic_attack") is False
    assert CombatCommandService.can_use_ability(rowan, "basic_attack") is True

    # Victory hooks apply flags and pending dialogues without CombatView
    apply_combat_victory_hooks(session, {"mandragora_matron", "council_captain_varrick"})
    assert session.party.quest_flags.get("varrick_defeated") is True
    assert session.pending_dialogue_id == "lyra_rescue_dialogue"


def test_dialogue_controller_guards_triggers_and_routes_pure_domain() -> None:
    session = GameSession(seed=33)
    session.initialize_new_game()
    dc = DialogueController(session)

    # Pre-quest guard blocks SQ5 encounter before sq5_started
    out = dc.prepare_dialogue("sq5_blightmane_encounter")
    assert out.is_single_node_guard is True
    assert out.tree.id == "sq5_blightmane_encounter_unstarted"

    # Action triggers mutate domain state cleanly
    dc.execute_action_trigger("SET_FLAG:met_elder")
    assert session.party.quest_flags.get("met_elder") is True

    dc.execute_action_trigger("START_QUEST:bramble_hound_cull")
    assert session.quest_manager.is_quest_active("bramble_hound_cull")
    assert dc.resolve_tree_id("oakhaven_forager_hounds") == "oakhaven_forager_hounds_active"

    # Open inn rest outcome returns fade & next node instruction
    session.party.gold = 100
    rest_out = dc.execute_action_trigger("open_inn_rest")
    assert rest_out.start_rest_fade is True
    assert rest_out.advance_to_node_id == "inn_rest_success"
    assert session.party.gold == 50

    # Scripted combat guard blocks re-launching defeated boss combat
    session.quest_manager.on_dialogue_choice("elder_tomas", "elder_choices", 2)
    step = session.quest_manager.get_current_step("shadow_in_briarwood")
    px, py = step.target_pos if step and step.target_pos else (0.0, 0.0)
    session.quest_manager.on_player_moved(
        "briarwood_verge", px, py, target_positions={"talk_treant_boss": (px, py)}
    )
    session.quest_manager.on_enemy_defeated("corrupted_treant", 1)
    blocked = dc.execute_action_trigger("START_BOSS_COMBAT")
    assert blocked.blocked_by_guard is True
    assert session.current_mode != GameMode.COMBAT
