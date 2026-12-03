from __future__ import annotations

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from src.core.fsm import GameMode
from src.core.session import GameSession
from src.data.dialogues import DIALOGUE_REGISTRY
from src.data.quests import QUEST_REGISTRY
from src.frontends.pygame_ce.views.combat_view import CombatView
from src.frontends.pygame_ce.views.dialogue_view import DialogueView
from src.systems.combat.round_combat import CombatPhase
from src.systems.exploration.map_data import load_map

ALL_NEW_GREYBOX_MAPS = (
    # Act I
    "townhall_interior_oakhaven",
    "amberfell_pass_south",
    "amberfell_pass_north",
    # Act II
    "amberfell_town",
    "amberfell_inn_interior",
    "greywood_mire_west",
    "greywood_spore_hollow",
    "lyceum_courtyard",
    "lyceum_sealed_wing",
    "lyceum_observatory_vault",
    "whitebridge_hamlet",
    "wellspring_sanctum_entry",
    "wellspring_catacombs",
    "east_wellspring_altar",
    # Act III
    "broken_light_priory",
    "priory_chapel_interior",
    "priory_catacombs_upper",
    "priory_reliquary_sanctum",
    "lindenbrook_village",
    "rowan_mother_cottage",
    "broken_light_priory_siege",
    "highwatch_base_stair",
    "highwatch_nave",
    "highwatch_spire_summit",
    # Act IV
    "capital_lower_district",
    "capital_safehouse_tavern",
    "capital_aqueducts_west",
    "capital_aqueducts_cistern",
    "royal_crypts_hall",
    "royal_crypts_ossuary",
    "royal_crypts_king_tomb",
    "veil_tower_interior",
    "veil_tower_chamber",
    "royal_audience_hall",
    # Act V
    "capital_avenue_blighted",
    "palace_outer_courtyard",
    "palace_grand_gallery",
    "palace_sunwarden_sanctum",
    "sanctum_threshold_arena",
    "void_nexus_approach",
    "void_nexus_core_gate",
    "primal_wellspring_throne",
    "aethelgard_coronation_hall",
)

EXPECTED_MAIN_CHAIN = (
    "shadow_in_briarwood",
    "whispers_in_the_roots",
    "the_seal_in_the_ashes",
    "gates_of_amberfell",
    "tracks_in_greywood",
    "lyceum_archive",
    "purge_of_whitebridge",
    "the_second_wellspring",
    "priory_of_broken_light",
    "chronicles_of_the_oath",
    "the_maids_letter",
    "siege_of_the_priory",
    "highwatch_spire",
    "gilded_city_in_shadow",
    "veins_beneath_the_walls",
    "the_royal_crypts",
    "tower_of_the_veil",
    "trial_of_the_regent",
    "the_terraformed_capital",
    "sanctum_of_ancient_kings",
    "pillars_of_the_void",
    "the_terraformed_throne",
)


def test_all_43_greybox_maps_and_transitions_are_valid():
    assert len(ALL_NEW_GREYBOX_MAPS) == 43
    for map_id in ALL_NEW_GREYBOX_MAPS:
        src_map = load_map(map_id)
        transitions = [t for t in src_map.triggers if t.trigger_type == "transition"]
        assert len(transitions) >= 1, f"{map_id} missing transition zones"
        for trig in transitions:
            assert trig.target_map_id is not None
            dst_map = load_map(trig.target_map_id)
            sx = trig.target_x if trig.target_x is not None else 64.0
            sy = trig.target_y if trig.target_y is not None else 64.0
            assert not dst_map.is_rect_colliding(sx - 8, sy - 10, 16, 10), (
                f"Transition {map_id}.{trig.id} spawns inside collision on {trig.target_map_id}"
            )
            if trig.locked_dialogue_id:
                assert trig.locked_dialogue_id in DIALOGUE_REGISTRY
        for trig in src_map.triggers:
            if trig.trigger_type == "dialogue" and trig.dialogue_id:
                assert trig.dialogue_id in DIALOGUE_REGISTRY, (
                    f"Missing dialogue '{trig.dialogue_id}' referenced by {map_id}.{trig.id}"
                )


def test_full_22_quest_main_chain_integrity():
    assert len(EXPECTED_MAIN_CHAIN) == 22
    for idx, qid in enumerate(EXPECTED_MAIN_CHAIN):
        assert qid in QUEST_REGISTRY
        defn = QUEST_REGISTRY[qid]
        if idx > 0:
            assert EXPECTED_MAIN_CHAIN[idx - 1] in defn.prereq_quests


def _win_scripted_combat(session: GameSession, dv: DialogueView, trigger: str) -> None:
    dv._execute_action_trigger(trigger)
    assert session.current_mode == GameMode.COMBAT
    assert session.combat is not None
    for enemy in session.combat.enemies:
        enemy.current_hp = 0
    session.combat._check_battle_end()
    assert session.combat.phase == CombatPhase.VICTORY
    cv = CombatView(session)
    cv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    assert session.current_mode == GameMode.EXPLORATION


def test_act5_mq19_to_mq22_and_coronation_epilogue():
    pygame.init()
    if pygame.display.get_surface() is None:
        pygame.display.set_mode((640, 360))

    session = GameSession(seed=505)
    session.initialize_new_game()
    for cid in ("lyra", "melissa", "jack", "valora"):
        session.unlock_character(cid)
    session.transition_to(GameMode.EXPLORATION)

    qm = session.quest_manager
    qm.completed_quests.extend(EXPECTED_MAIN_CHAIN[:-4])
    qm.active_quests.pop("shadow_in_briarwood", None)
    qm.initialize_auto_quests()
    assert qm.is_quest_active("the_terraformed_capital")

    dv = DialogueView(session)

    # MQ19: The Terraformed Capital
    qm.on_player_moved("capital_avenue_blighted", 640.0, 630.0)
    qm.on_player_moved("palace_outer_courtyard", 640.0, 630.0)
    dv.start_dialogue("palace_courtyard_push")
    dv._execute_action_trigger("SET_FLAG:palace_inner_unlocked")
    dv._close_dialogue()
    assert qm.is_quest_completed("the_terraformed_capital")
    assert qm.is_quest_active("sanctum_of_ancient_kings")

    # MQ20: Sanctum of Ancient Kings (3 braziers + Ashen Overseer)
    qm.on_player_moved("palace_grand_gallery", 640.0, 630.0)
    qm.on_player_moved("palace_sunwarden_sanctum", 640.0, 990.0)
    for i in (1, 2, 3):
        dv._execute_action_trigger(f"PUZZLE_NODE:king_brazier_{i}:king_brazier_:3:sanctum_braziers_unlocked")
    assert session.party.quest_flags.get("sanctum_braziers_unlocked") is True

    qm.on_player_moved("sanctum_threshold_arena", 640.0, 630.0)
    dv.start_dialogue("ashen_overseer_boss_dlg")
    _win_scripted_combat(session, dv, "START_COMBAT:ashen_overseer:chorus_of_damned,amalgam_of_veins")
    assert session.party.quest_flags.get("overseer_defeated") is True
    qm.on_enemy_defeated("ashen_overseer", 1)
    assert qm.is_quest_completed("sanctum_of_ancient_kings")
    assert qm.is_quest_active("pillars_of_the_void")

    # MQ21: Pillars of the Void (3 pillars + Null Singularity)
    qm.on_player_moved("void_nexus_approach", 640.0, 990.0)
    for i in (1, 2, 3):
        dv._execute_action_trigger(f"PUZZLE_NODE:void_pillar_{i}:void_pillar_:3:void_pillars_destroyed")
    assert session.party.quest_flags.get("void_pillars_destroyed") is True

    qm.on_player_moved("void_nexus_core_gate", 640.0, 630.0)
    dv.start_dialogue("null_singularity_boss_dlg")
    _win_scripted_combat(session, dv, "START_COMBAT:null_singularity:stareater_wisp,comet_stalker")
    assert session.party.quest_flags.get("singularity_defeated") is True
    qm.on_enemy_defeated("null_singularity", 1)
    assert qm.is_quest_completed("pillars_of_the_void")
    assert qm.is_quest_active("the_terraformed_throne")

    # MQ22: The Terraformed Throne (2-phase Vaelor boss + Coronation Epilogue)
    qm.on_player_moved("primal_wellspring_throne", 640.0, 630.0)
    dv.start_dialogue("vaelor_phase1_encounter")
    _win_scripted_combat(session, dv, "START_COMBAT:vaelor_astral_regent")
    assert session.party.quest_flags.get("vaelor_phase1_defeated") is True
    assert session.pending_dialogue_id == "vaelor_phase2_transform"
    qm.on_enemy_defeated("vaelor_astral_regent", 1)

    session.pending_dialogue_id = None
    dv.start_dialogue("vaelor_phase2_transform")
    _win_scripted_combat(session, dv, "START_COMBAT:devouring_constellation")
    assert session.party.quest_flags.get("vaelor_phase2_defeated") is True
    assert session.pending_dialogue_id == "vaelor_final_defeat_dialogue"
    qm.on_enemy_defeated("devouring_constellation", 1)

    session.pending_dialogue_id = None
    qm.on_player_moved("aethelgard_coronation_hall", 640.0, 600.0)
    dv.start_dialogue("coronation_epilogue_ceremony")
    dv._execute_action_trigger("SET_FLAG:campaign_complete")
    dv._close_dialogue()

    assert qm.is_quest_completed("the_terraformed_throne")
    assert session.party.quest_flags.get("act5_complete") is True
    assert session.party.quest_flags.get("campaign_complete") is True
