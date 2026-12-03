from __future__ import annotations

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from src.core.fsm import GameMode
from src.core.session import GameSession
from src.data.characters import create_character
from src.data.skill_trees import CHARACTER_TREES
from src.frontends.pygame_ce.views.combat_view import CombatView
from src.frontends.pygame_ce.views.dialogue_view import DialogueView
from src.systems.combat.round_combat import CombatPhase
from src.systems.exploration.map_data import load_map


def test_sister_valora_refactored_to_cleric():
    valora = create_character("valora", level=1)
    assert valora.class_id == "cleric"
    assert "radiant_mend" in valora.learned_abilities
    assert "sanctuary_ward" in valora.learned_abilities
    assert "valora" in CHARACTER_TREES
    assert "valora_ult" in CHARACTER_TREES["valora"]


def test_act1_greybox_maps_load_cleanly():
    for map_id, dims in (
        ("townhall_interior_oakhaven", (640, 360)),
        ("amberfell_pass_south", (1280, 720)),
        ("amberfell_pass_north", (1280, 360)),
    ):
        tilemap = load_map(map_id)
        assert (tilemap.pixel_width, tilemap.pixel_height) == dims
        assert len(tilemap.triggers) >= 2


def test_act1_bidirectional_map_transitions():
    ov = load_map("oakhaven_village")
    ovm = load_map("oakhaven_village_main")
    th = load_map("townhall_interior_oakhaven")
    aps = load_map("amberfell_pass_south")
    apn = load_map("amberfell_pass_north")

    assert not any(t.id == "exit_amberfell_pass" for t in ov.triggers)

    ovm_trigs = {t.id: t for t in ovm.triggers}
    assert "exit_amberfell_pass" in ovm_trigs
    exit_pass = ovm_trigs["exit_amberfell_pass"]
    assert exit_pass.trigger_type == "transition"
    assert exit_pass.target_map_id == "amberfell_pass_south"
    assert exit_pass.required_flag == "oakhaven_north_unlocked"
    assert not aps.is_rect_colliding((exit_pass.target_x or 0) - 8, (exit_pass.target_y or 0) - 10, 16, 10)

    assert "trigger_enter_townhall_oakhaven" in ovm_trigs
    assert ovm_trigs["trigger_enter_townhall_oakhaven"].target_map_id == "townhall_interior_oakhaven"

    th_trigs = {t.id: t for t in th.triggers}
    assert th_trigs["exit_townhall"].trigger_type == "transition"
    assert th_trigs["exit_townhall"].target_map_id == "oakhaven_village_main"
    assert not ovm.is_rect_colliding(
        (th_trigs["exit_townhall"].target_x or 0) - 8,
        (th_trigs["exit_townhall"].target_y or 0) - 10,
        16,
        10,
    )

    aps_trigs = {t.id: t for t in aps.triggers}
    back_ovm = aps_trigs["exit_back_oakhaven"]
    assert back_ovm.trigger_type == "transition"
    assert back_ovm.target_map_id == "oakhaven_village_main"
    assert not ovm.is_rect_colliding((back_ovm.target_x or 0) - 8, (back_ovm.target_y or 0) - 10, 16, 10)

    to_apn = aps_trigs["exit_to_pass_north"]
    assert to_apn.trigger_type == "transition"
    assert to_apn.target_map_id == "amberfell_pass_north"
    assert to_apn.required_flag == "varrick_defeated"
    assert not apn.is_rect_colliding((to_apn.target_x or 0) - 8, (to_apn.target_y or 0) - 10, 16, 10)

    apn_trigs = {t.id: t for t in apn.triggers}
    back_aps = apn_trigs["exit_back_pass_south"]
    assert back_aps.trigger_type == "transition"
    assert back_aps.target_map_id == "amberfell_pass_south"
    assert not aps.is_rect_colliding((back_aps.target_x or 0) - 8, (back_aps.target_y or 0) - 10, 16, 10)


def test_generic_dialogue_triggers_puzzle_and_heal():
    pygame.init()
    if pygame.display.get_surface() is None:
        pygame.display.set_mode((640, 360))

    session = GameSession(seed=7)
    session.initialize_new_game()
    rowan = session.party.active_members[0]
    rowan.current_hp = 1
    rowan.current_mp = 0

    dv = DialogueView(session)
    dv._execute_action_trigger("HEAL_PARTY")
    assert rowan.current_hp == rowan.effective_stats.max_hp
    assert rowan.current_mp == rowan.effective_stats.max_mp

    dv._execute_action_trigger("PUZZLE_NODE:test_node_1:test_node_:2:test_puzzle_open")
    assert not session.party.quest_flags.get("test_puzzle_open")
    dv._execute_action_trigger("PUZZLE_NODE:test_node_2:test_node_:2:test_puzzle_open")
    assert session.party.quest_flags.get("test_puzzle_open") is True

    dv._execute_action_trigger("GIVE_ITEM:elixir_of_dawn:2")
    assert session.party.inventory.get("elixir_of_dawn", 0) >= 2


def test_mq3_the_seal_in_the_ashes_end_to_end():
    pygame.init()
    if pygame.display.get_surface() is None:
        pygame.display.set_mode((640, 360))

    session = GameSession(seed=99)
    session.initialize_new_game()
    session.unlock_character("lyra")
    session.unlock_character("melissa")
    session.transition_to(GameMode.EXPLORATION)

    qm = session.quest_manager
    # Finish MQ1 & MQ2 -> auto-starts MQ3 (the_seal_in_the_ashes)
    qm.completed_quests.extend(["shadow_in_briarwood", "whispers_in_the_roots"])
    qm.active_quests.pop("shadow_in_briarwood", None)
    qm.initialize_auto_quests()
    assert qm.is_quest_active("the_seal_in_the_ashes")
    assert qm.get_current_step("the_seal_in_the_ashes").id == "enter_townhall"

    dv = DialogueView(session)
    # Town hall door now opens after MQ2
    dv.start_dialogue("enter_townhall_oakhaven")
    assert dv.current_tree is not None
    assert dv.current_tree.id == "enter_townhall_oakhaven_open"

    # Step 1: Enter Town Hall
    qm.on_player_moved("townhall_interior_oakhaven", 320.0, 290.0)
    assert qm.get_current_step("the_seal_in_the_ashes").id == "briefing_corin"

    # Step 2: War council briefing unlocks northern gate
    dv.start_dialogue("townhall_war_council")
    dv._execute_action_trigger("SET_FLAG:oakhaven_north_unlocked")
    dv._close_dialogue()
    assert session.party.quest_flags.get("oakhaven_north_unlocked") is True
    assert qm.get_current_step("the_seal_in_the_ashes").id == "enter_amberfell_pass"

    # Gate allows passage because Lyra & Melissa are unlocked
    dv._execute_action_trigger("CHECK_OAKHAVEN_PARTY:amberfell_pass_south:160:620")
    assert session.pending_map_transition == ("amberfell_pass_south", 160.0, 620.0)

    # Step 3: Enter Amberfell Pass South
    qm.on_player_moved("amberfell_pass_south", 160.0, 620.0)
    assert qm.get_current_step("the_seal_in_the_ashes").id == "defeat_captain_varrick"

    # Step 4: Trigger & win Varrick boss combat
    dv.start_dialogue("varrick_boss_encounter")
    dv._execute_action_trigger("START_COMBAT:council_captain_varrick:council_halberdier,council_halberdier")
    assert session.current_mode == GameMode.COMBAT
    assert session.combat is not None
    assert session.combat.enemies[0].sprite_id == "council_captain_varrick"

    for enemy in session.combat.enemies:
        enemy.current_hp = 0
    session.combat._check_battle_end()
    assert session.combat.phase == CombatPhase.VICTORY

    cv = CombatView(session)
    cv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    assert session.party.quest_flags.get("varrick_defeated") is True
    assert session.current_mode == GameMode.EXPLORATION

    qm.on_enemy_defeated("council_captain_varrick", 1)
    assert qm.get_current_step("the_seal_in_the_ashes").id == "reach_valley_overlook"

    # Step 5: Cross to Amberfell Pass North
    qm.on_player_moved("amberfell_pass_north", 96.0, 180.0)
    assert qm.get_current_step("the_seal_in_the_ashes").id == "overlook_camp_scene"

    # Step 6: Overlook shrine scene completes MQ3
    dv.start_dialogue("amberfell_overlook_scene")
    dv._execute_action_trigger("HEAL_PARTY")
    dv._close_dialogue()

    assert qm.is_quest_completed("the_seal_in_the_ashes")
    assert session.party.quest_flags.get("act1_complete") is True
    assert session.party.inventory.get("vanguard_bastion_armor", 0) >= 1
