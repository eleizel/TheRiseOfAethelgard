from __future__ import annotations

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from src.core.fsm import GameMode
from src.core.session import GameSession
from src.frontends.pygame_ce.views.combat_view import CombatView
from src.frontends.pygame_ce.views.dialogue_view import DialogueView
from src.systems.combat.round_combat import CombatPhase
from src.systems.exploration.map_data import load_map

ACT2_MAP_DIMS = {
    "amberfell_town": (1280, 720),
    "amberfell_inn_interior": (640, 360),
    "greywood_mire_west": (1280, 720),
    "greywood_spore_hollow": (1280, 720),
    "lyceum_courtyard": (1280, 720),
    "lyceum_sealed_wing": (1280, 720),
    "lyceum_observatory_vault": (1280, 720),
    "whitebridge_hamlet": (1280, 720),
    "wellspring_sanctum_entry": (1280, 720),
    "wellspring_catacombs": (1280, 1080),
    "east_wellspring_altar": (1280, 720),
}


def test_act2_maps_load_and_all_transitions_are_valid():
    check_maps = ["amberfell_pass_north", *ACT2_MAP_DIMS.keys()]
    for map_id, dims in ACT2_MAP_DIMS.items():
        tm = load_map(map_id)
        assert (tm.pixel_width, tm.pixel_height) == dims

    for map_id in check_maps:
        src_map = load_map(map_id)
        transitions = [t for t in src_map.triggers if t.trigger_type == "transition"]
        assert len(transitions) >= 1, f"{map_id} missing transition zones"
        for trig in transitions:
            assert trig.target_map_id is not None
            dst_map = load_map(trig.target_map_id)
            sx = trig.target_x if trig.target_x is not None else 64.0
            sy = trig.target_y if trig.target_y is not None else 64.0
            assert not dst_map.is_rect_colliding(sx - 8, sy - 10, 16, 10), (
                f"Transition {map_id}.{trig.id} spawns inside collision on {trig.target_map_id} at ({sx}, {sy})"
            )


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


def test_act2_mq4_to_mq8_end_to_end():
    pygame.init()
    if pygame.display.get_surface() is None:
        pygame.display.set_mode((640, 360))

    session = GameSession(seed=102)
    session.initialize_new_game()
    session.unlock_character("lyra")
    session.unlock_character("melissa")
    session.transition_to(GameMode.EXPLORATION)

    qm = session.quest_manager
    qm.completed_quests.extend(["shadow_in_briarwood", "whispers_in_the_roots", "the_seal_in_the_ashes"])
    qm.active_quests.pop("shadow_in_briarwood", None)
    qm.initialize_auto_quests()
    assert qm.is_quest_active("gates_of_amberfell")

    dv = DialogueView(session)

    # MQ4: Gates of Amberfell
    qm.on_player_moved("amberfell_town", 640.0, 360.0)
    dv.start_dialogue("jack_amberfell_intro")
    dv._execute_action_trigger("SET_FLAG:jack_greywood_unlocked")
    dv._close_dialogue()
    assert session.party.quest_flags.get("jack_greywood_unlocked") is True
    assert qm.is_quest_completed("gates_of_amberfell")
    assert qm.is_quest_active("tracks_in_greywood")

    # MQ5: Tracks in Greywood Mire -> unlocks Jack
    qm.on_player_moved("greywood_mire_west", 640.0, 90.0)
    qm.on_player_moved("greywood_spore_hollow", 96.0, 360.0)
    dv.start_dialogue("greywood_boss_encounter")
    _win_scripted_combat(session, dv, "START_COMBAT:verdant_abomination:mire_ghoul,leech_husk")
    assert session.pending_dialogue_id == "jack_join_dialogue"
    qm.on_enemy_defeated("verdant_abomination", 1)

    session.pending_dialogue_id = None
    dv.start_dialogue("jack_join_dialogue")
    dv._execute_action_trigger("UNLOCK_CHAR:jack")
    dv._close_dialogue()
    assert session.has_character("jack")
    assert qm.is_quest_completed("tracks_in_greywood")
    assert qm.is_quest_active("lyceum_archive")

    # MQ6: The Lyceum Archive (3-lectern puzzle + Automaton + Codex)
    qm.on_player_moved("lyceum_courtyard", 640.0, 630.0)
    dv.start_dialogue("lyceum_archmage_briefing")
    dv._execute_action_trigger("SET_FLAG:lyceum_seal_key")
    dv._close_dialogue()

    for i in (1, 2, 3):
        dv._execute_action_trigger(f"PUZZLE_NODE:lyceum_lectern_{i}:lyceum_lectern_:3:lyceum_lecterns_unlocked")
    assert session.party.quest_flags.get("lyceum_lecterns_unlocked") is True

    qm.on_player_moved("lyceum_observatory_vault", 640.0, 630.0)
    dv.start_dialogue("lyceum_automaton_boss")
    _win_scripted_combat(session, dv, "START_COMBAT:inquisitor_automaton:clockwork_flayer,possessed_grimoire")
    qm.on_enemy_defeated("inquisitor_automaton", 1)

    dv.start_dialogue("lyceum_terraforming_revelation")
    dv._execute_action_trigger("SET_FLAG:lyceum_whitebridge_unlocked")
    dv._close_dialogue()
    assert qm.is_quest_completed("lyceum_archive")
    assert qm.is_quest_active("purge_of_whitebridge")

    # MQ7: The Purge of Whitebridge
    qm.on_player_moved("whitebridge_hamlet", 96.0, 360.0)
    dv.start_dialogue("whitebridge_solarius_boss")
    _win_scripted_combat(session, dv, "START_COMBAT:inquisitor_solarius:penitent_zealot,penitent_zealot")
    assert session.party.quest_flags.get("solarius_defeated") is True
    qm.on_enemy_defeated("inquisitor_solarius", 1)

    dv.start_dialogue("whitebridge_aftermath")
    dv._execute_action_trigger("SET_FLAG:whitebridge_east_unlocked")
    dv._close_dialogue()
    assert qm.is_quest_completed("purge_of_whitebridge")
    assert qm.is_quest_active("the_second_wellspring")

    # MQ8: The Second Wellspring (2-pedestal puzzle + Rift Warden)
    qm.on_player_moved("wellspring_sanctum_entry", 96.0, 360.0)
    dv._execute_action_trigger("PUZZLE_NODE:ws_pedestal_1:ws_pedestal_:2:wellspring_pedestals_unlocked")
    dv._execute_action_trigger("PUZZLE_NODE:ws_pedestal_2:ws_pedestal_:2:wellspring_pedestals_unlocked")
    assert session.party.quest_flags.get("wellspring_pedestals_unlocked") is True

    qm.on_player_moved("wellspring_catacombs", 96.0, 540.0)
    qm.on_player_moved("east_wellspring_altar", 96.0, 360.0)
    dv.start_dialogue("rift_warden_boss_dlg")
    _win_scripted_combat(session, dv, "START_COMBAT:rift_warden:stareater_wisp,comet_stalker")
    assert session.party.quest_flags.get("rift_warden_defeated") is True
    qm.on_enemy_defeated("rift_warden", 1)

    dv.start_dialogue("east_wellspring_aftermath")
    dv._execute_action_trigger("HEAL_PARTY")
    dv._close_dialogue()

    assert qm.is_quest_completed("the_second_wellspring")
    assert session.party.quest_flags.get("act2_complete") is True
    assert session.party.quest_flags.get("priory_route_open") is True
    assert session.party.inventory.get("dawnbreaker_edge", 0) >= 1
