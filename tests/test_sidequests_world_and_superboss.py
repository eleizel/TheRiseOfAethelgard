"""E2E and asset tests for Phase S2 Living World sidequests (SQ5-SQ10), Superboss (SQ11), and Epilogue cameos."""

from __future__ import annotations

import os
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
from PIL import Image

from src.core.fsm import GameMode
from src.core.session import GameSession
from src.frontends.pygame_ce.views.combat_view import CombatView
from src.frontends.pygame_ce.views.dialogue_view import DialogueView
from src.systems.combat.round_combat import CombatPhase
from src.systems.exploration.map_data import load_map


def _win_scripted_combat(session: GameSession, dv: DialogueView, trigger: str) -> None:
    dv._execute_action_trigger(trigger)
    assert session.combat is not None
    for enemy in session.combat.enemies:
        enemy.current_hp = 0
    session.combat.phase = CombatPhase.VICTORY
    cv = CombatView(session)
    cv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))


def test_s2_superboss_maps_sprites_and_transitions() -> None:
    root = Path(__file__).resolve().parents[1] / "assets"
    for fname, size in (
        ("blightmane_alpha.png", (112, 112)),
        ("obsidian_reliquary_warden.png", (112, 112)),
        ("abyssal_cistern_maw.png", (128, 144)),
        ("echo_of_the_first_star.png", (128, 144)),
    ):
        p = root / "sprites" / "enemies" / fname
        assert p.exists(), f"Missing sprite: {p}"
        with Image.open(p) as im:
            assert im.size == size

    with Image.open(root / "portraits" / "echo_of_the_first_star.png") as pr:
        assert pr.size == (128, 128)

    for map_id in ("sunken_observatory_entry", "sunken_observatory_sanctum"):
        tm = load_map(map_id)
        assert (tm.pixel_width, tm.pixel_height) == (1280, 720)
        assert (root / "backgrounds" / "combat" / map_id / "combat_background_01.png").exists()

    pairs = (
        ("void_nexus_core_gate", "exit_to_sunken_observatory", "sunken_observatory_entry", "exit_back_core_gate_sq11"),
        ("sunken_observatory_entry", "exit_to_first_star_sanctum", "sunken_observatory_sanctum", "exit_back_observatory_entry"),
    )
    for src_id, src_trig_id, dst_id, dst_trig_id in pairs:
        src_map = load_map(src_id)
        dst_map = load_map(dst_id)
        src_trig = next(t for t in src_map.triggers if t.id == src_trig_id)
        dst_trig = next(t for t in dst_map.triggers if t.id == dst_trig_id)
        assert src_trig.target_map_id == dst_id
        assert dst_trig.target_map_id == src_id
        assert not dst_map.is_rect_colliding((src_trig.target_x or 0) - 8, (src_trig.target_y or 0) - 16, 16, 16)
        assert not src_map.is_rect_colliding((dst_trig.target_x or 0) - 8, (dst_trig.target_y or 0) - 16, 16, 16)


def test_sq5_to_sq11_and_epilogue_cameos() -> None:
    pygame.init()
    if pygame.display.get_surface() is None:
        pygame.display.set_mode((640, 360))

    session = GameSession(seed=88)
    session.initialize_new_game()
    session.transition_to(GameMode.EXPLORATION)
    qm = session.quest_manager
    dv = DialogueView(session)

    # Pre-quest guard on SQ5
    dv.start_dialogue("sq5_blightmane_encounter")
    assert dv.current_tree is not None and dv.current_tree.id == "sq5_blightmane_encounter_unstarted"

    # SQ5
    dv._execute_action_trigger("SET_FLAG:sq5_started")
    dv._execute_action_trigger("START_QUEST:sq5_hunt_briarwood_stalker")
    _win_scripted_combat(session, dv, "START_COMBAT:blightmane_alpha:rotting_woodwose")
    qm.on_enemy_defeated("blightmane_alpha", 1)
    dv.start_dialogue("sq5_bounty_intro")
    assert dv.current_tree is not None and dv.current_tree.id == "sq5_bounty_turnin"
    qm.on_dialogue_finished("sq5_bounty_turnin")
    assert qm.is_quest_completed("sq5_hunt_briarwood_stalker")
    assert session.party.has_item("frontier_warden_signet")

    # SQ6
    dv._execute_action_trigger("SET_FLAG:sq6_started")
    dv._execute_action_trigger("START_QUEST:sq6_hunt_priory_gargoyle")
    _win_scripted_combat(session, dv, "START_COMBAT:obsidian_reliquary_warden:belltower_gargoyle")
    qm.on_enemy_defeated("obsidian_reliquary_warden", 1)
    qm.on_dialogue_finished("sq6_bounty_turnin")
    assert qm.is_quest_completed("sq6_hunt_priory_gargoyle")
    assert session.party.has_item("sunwarden_aegis_charm")

    # SQ7
    dv._execute_action_trigger("SET_FLAG:sq7_started")
    dv._execute_action_trigger("START_QUEST:sq7_hunt_aqueduct_leviathan")
    _win_scripted_combat(session, dv, "START_COMBAT:abyssal_cistern_maw:drowned_skulls")
    qm.on_enemy_defeated("abyssal_cistern_maw", 1)
    qm.on_dialogue_finished("sq7_bounty_turnin")
    assert qm.is_quest_completed("sq7_hunt_aqueduct_leviathan")
    assert session.party.has_item("cistern_starlight_blade")

    # SQ8
    dv._execute_action_trigger("SET_FLAG:sq8_started")
    dv._execute_action_trigger("START_QUEST:sq8_oakhaven_letters")
    qm.on_dialogue_finished("sq8_oakhaven_delivery")
    qm.on_dialogue_finished("sq8_oakhaven_turnin")
    assert qm.is_quest_completed("sq8_oakhaven_letters")
    assert session.party.has_item("oakhaven_keepsake_locket")

    # SQ9
    dv._execute_action_trigger("SET_FLAG:sq9_started")
    dv._execute_action_trigger("START_QUEST:sq9_torn_psalter")
    qm.on_dialogue_finished("sq9_lyceum_comparison")
    qm.on_dialogue_finished("sq9_psalter_turnin")
    assert qm.is_quest_completed("sq9_torn_psalter")
    assert session.party.has_item("sunweave_diadem")

    # SQ10
    dv._execute_action_trigger("SET_FLAG:sq10_started")
    dv._execute_action_trigger("START_QUEST:sq10_lanterns_of_the_lower_ward")
    dv._execute_action_trigger("PUZZLE_NODE:sq10_lantern_1:sq10_lantern_:3:sq10_lanterns_lit")
    dv._execute_action_trigger("PUZZLE_NODE:sq10_lantern_2:sq10_lantern_:3:sq10_lanterns_lit")
    dv._execute_action_trigger("PUZZLE_NODE:sq10_lantern_3:sq10_lantern_:3:sq10_lanterns_lit")
    qm.on_dialogue_finished("sq10_lanterns_turnin")
    assert qm.is_quest_completed("sq10_lanterns_of_the_lower_ward")
    assert session.party.has_item("dawnfire_lantern_charm")

    # SQ11 Superboss
    dv._execute_action_trigger("SET_FLAG:sq11_observatory_unlocked")
    dv._execute_action_trigger("START_QUEST:sq11_echo_of_the_first_star")
    qm.on_player_moved("sunken_observatory_entry", 96.0, 360.0)
    dv._execute_action_trigger("PUZZLE_NODE:sq11_orrery_1:sq11_orrery_:3:sq11_orrery_aligned")
    dv._execute_action_trigger("PUZZLE_NODE:sq11_orrery_2:sq11_orrery_:3:sq11_orrery_aligned")
    dv._execute_action_trigger("PUZZLE_NODE:sq11_orrery_3:sq11_orrery_:3:sq11_orrery_aligned")
    qm.on_player_moved("sunken_observatory_sanctum", 640.0, 620.0)
    _win_scripted_combat(session, dv, "START_COMBAT:echo_of_the_first_star:celestial_hermit,stareater_wisp")
    qm.on_enemy_defeated("echo_of_the_first_star", 1)
    assert session.party.quest_flags.get("echo_first_star_defeated") is True
    qm.on_dialogue_finished("sq11_first_star_aftermath")
    assert qm.is_quest_completed("sq11_echo_of_the_first_star")
    assert session.party.quest_flags.get("sq11_complete") is True
    assert session.party.has_item("first_star_blade")
    assert session.party.has_item("crown_of_the_first_dawn")

    # Epilogue cameos: unrecruited vs recruited + SQ11 tribute
    dv.start_dialogue("epilogue_wave2_caelen")
    assert dv.current_tree is not None and dv.current_tree.id == "epilogue_wave2_unrecruited"
    session.unlock_character("caelen")
    dv.start_dialogue("epilogue_wave2_caelen")
    assert dv.current_tree is not None and dv.current_tree.id == "epilogue_wave2_caelen"
    dv.start_dialogue("epilogue_tomas_dlg")
    assert dv.current_tree is not None and dv.current_tree.id == "epilogue_first_star_tribute"
