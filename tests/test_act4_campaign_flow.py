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

ACT4_MAP_DIMS = {
    "capital_lower_district": (1280, 720),
    "capital_safehouse_tavern": (640, 360),
    "capital_aqueducts_west": (1280, 720),
    "capital_aqueducts_cistern": (1280, 720),
    "royal_crypts_hall": (1280, 720),
    "royal_crypts_ossuary": (1280, 1080),
    "royal_crypts_king_tomb": (1280, 720),
    "veil_tower_interior": (640, 1080),
    "veil_tower_chamber": (1280, 720),
    "royal_audience_hall": (1280, 720),
}


def test_act4_maps_load_and_all_transitions_are_valid():
    check_maps = ["highwatch_spire_summit", *ACT4_MAP_DIMS.keys()]
    for map_id, dims in ACT4_MAP_DIMS.items():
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


def test_act4_mq14_to_mq18_end_to_end():
    pygame.init()
    if pygame.display.get_surface() is None:
        pygame.display.set_mode((640, 360))

    session = GameSession(seed=404)
    session.initialize_new_game()
    for cid in ("lyra", "melissa", "jack", "valora"):
        session.unlock_character(cid)
    session.transition_to(GameMode.EXPLORATION)

    qm = session.quest_manager
    qm.completed_quests.extend(
        [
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
        ]
    )
    qm.active_quests.pop("shadow_in_briarwood", None)
    qm.initialize_auto_quests()
    assert qm.is_quest_active("gilded_city_in_shadow")

    dv = DialogueView(session)

    # MQ14: Gilded City in Shadow
    qm.on_player_moved("capital_lower_district", 96.0, 360.0)
    qm.on_player_moved("capital_safehouse_tavern", 320.0, 290.0)
    dv.start_dialogue("garrick_safehouse_briefing")
    dv._execute_action_trigger("SET_FLAG:garrick_aqueduct_key")
    dv._close_dialogue()
    assert qm.is_quest_completed("gilded_city_in_shadow")
    assert qm.is_quest_active("veins_beneath_the_walls")

    # MQ15: Veins Beneath the Walls (2 valves + Drowned Patriarch + Jack & Lyra confession)
    qm.on_player_moved("capital_aqueducts_west", 640.0, 90.0)
    dv._execute_action_trigger("PUZZLE_NODE:aq_valve_1:aq_valve_:2:aqueduct_valves_unlocked")
    dv._execute_action_trigger("PUZZLE_NODE:aq_valve_2:aq_valve_:2:aqueduct_valves_unlocked")
    assert session.party.quest_flags.get("aqueduct_valves_unlocked") is True

    qm.on_player_moved("capital_aqueducts_cistern", 96.0, 360.0)
    dv.start_dialogue("drowned_patriarch_boss_dlg")
    _win_scripted_combat(session, dv, "START_COMBAT:drowned_patriarch:drowned_skulls,retching_alchemist")
    qm.on_enemy_defeated("drowned_patriarch", 1)

    dv.start_dialogue("jack_lyra_confession_scene")
    dv._execute_action_trigger("HEAL_PARTY")
    dv._close_dialogue()
    assert qm.is_quest_completed("veins_beneath_the_walls")
    assert qm.is_quest_active("the_royal_crypts")

    # MQ16: The Royal Crypts (2 bloodline seals + Carrion Behemoth + proof)
    qm.on_player_moved("royal_crypts_hall", 640.0, 630.0)
    qm.on_player_moved("royal_crypts_ossuary", 640.0, 990.0)
    dv._execute_action_trigger("PUZZLE_NODE:crypt_seal_1:crypt_seal_:2:crypt_seals_unlocked")
    dv._execute_action_trigger("PUZZLE_NODE:crypt_seal_2:crypt_seal_:2:crypt_seals_unlocked")
    assert session.party.quest_flags.get("crypt_seals_unlocked") is True

    qm.on_player_moved("royal_crypts_king_tomb", 640.0, 630.0)
    dv.start_dialogue("carrion_behemoth_boss_dlg")
    _win_scripted_combat(session, dv, "START_COMBAT:carrion_behemoth:crypt_lurker,amalgam_of_veins")
    qm.on_enemy_defeated("carrion_behemoth", 1)

    dv.start_dialogue("kings_tomb_proof_dialogue")
    dv._execute_action_trigger("GIVE_ITEM:astral_regicide_proof:1")
    dv._execute_action_trigger("GIVE_ITEM:royal_succession_decree:1")
    dv._execute_action_trigger("SET_FLAG:veil_tower_unlocked")
    dv._close_dialogue()
    assert session.party.inventory.get("royal_succession_decree", 0) >= 1
    assert session.party.inventory.get("astral_regicide_proof", 0) >= 1
    assert qm.is_quest_completed("the_royal_crypts")
    assert qm.is_quest_active("tower_of_the_veil")

    # MQ17: Tower of the Veil (Vespera + Veil Prism)
    qm.on_player_moved("veil_tower_interior", 320.0, 990.0)
    qm.on_player_moved("veil_tower_chamber", 640.0, 630.0)
    dv.start_dialogue("vespera_boss_encounter")
    _win_scripted_combat(session, dv, "START_COMBAT:baroness_vespera:hemomancer_acolyte,sanguine_thrall")
    assert session.party.quest_flags.get("vespera_defeated") is True
    qm.on_enemy_defeated("baroness_vespera", 1)

    dv.start_dialogue("shatter_veil_prism_dialogue")
    dv._execute_action_trigger("SET_FLAG:audience_hall_unlocked")
    dv._close_dialogue()
    assert qm.is_quest_completed("tower_of_the_veil")
    assert qm.is_quest_active("trial_of_the_regent")

    # MQ18: Trial of the Regent (Unmask Vaelor + Vanguard + Rally)
    qm.on_player_moved("royal_audience_hall", 640.0, 630.0)
    dv.start_dialogue("trial_of_the_regent_dialogue")
    _win_scripted_combat(session, dv, "START_COMBAT:rift_warden:celestial_hermit,comet_stalker")
    assert session.party.quest_flags.get("trial_vanguard_defeated") is True
    dv._close_dialogue()
    qm.on_enemy_defeated("rift_warden", 1)

    dv.start_dialogue("trial_aftermath_dialogue")
    dv._execute_action_trigger("HEAL_PARTY")
    dv._close_dialogue()

    assert qm.is_quest_completed("trial_of_the_regent")
    assert session.party.quest_flags.get("act4_complete") is True
    assert session.party.quest_flags.get("act5_palace_open") is True
    assert session.party.inventory.get("sovereign_sunblade", 0) >= 1
