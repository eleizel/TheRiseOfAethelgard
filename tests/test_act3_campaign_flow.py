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

ACT3_MAP_DIMS = {
    "broken_light_priory": (1280, 720),
    "priory_chapel_interior": (640, 360),
    "priory_catacombs_upper": (1280, 720),
    "priory_reliquary_sanctum": (1280, 720),
    "lindenbrook_village": (1280, 720),
    "rowan_mother_cottage": (640, 360),
    "broken_light_priory_siege": (1280, 720),
    "highwatch_base_stair": (1280, 720),
    "highwatch_nave": (1280, 1080),
    "highwatch_spire_summit": (1280, 720),
}


def test_act3_maps_load_and_all_transitions_are_valid():
    check_maps = ["east_wellspring_altar", *ACT3_MAP_DIMS.keys()]
    for map_id, dims in ACT3_MAP_DIMS.items():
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


def test_act3_mq9_to_mq13_end_to_end():
    pygame.init()
    if pygame.display.get_surface() is None:
        pygame.display.set_mode((640, 360))

    session = GameSession(seed=303)
    session.initialize_new_game()
    for cid in ("lyra", "melissa", "jack"):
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
        ]
    )
    qm.active_quests.pop("shadow_in_briarwood", None)
    qm.initialize_auto_quests()
    assert qm.is_quest_active("priory_of_broken_light")

    dv = DialogueView(session)

    # MQ9: Priory of the Broken Light
    qm.on_player_moved("broken_light_priory", 96.0, 360.0)
    dv.start_dialogue("valora_priory_intro")
    dv._execute_action_trigger("SET_FLAG:priory_catacombs_unlocked")
    dv._close_dialogue()
    qm.on_player_moved("priory_chapel_interior", 320.0, 290.0)
    assert qm.is_quest_completed("priory_of_broken_light")
    assert qm.is_quest_active("chronicles_of_the_oath")

    # MQ10: Chronicles of the Oath (2 censers + Crimson Gargoyle + Valora unlocks)
    qm.on_player_moved("priory_catacombs_upper", 640.0, 630.0)
    dv._execute_action_trigger("PUZZLE_NODE:priory_censer_1:priory_censer_:2:priory_censers_unlocked")
    dv._execute_action_trigger("PUZZLE_NODE:priory_censer_2:priory_censer_:2:priory_censers_unlocked")
    assert session.party.quest_flags.get("priory_censers_unlocked") is True

    qm.on_player_moved("priory_reliquary_sanctum", 640.0, 630.0)
    dv.start_dialogue("crimson_gargoyle_boss_dlg")
    _win_scripted_combat(session, dv, "START_COMBAT:crimson_gargoyle:cathedral_imp,belltower_gargoyle")
    qm.on_enemy_defeated("crimson_gargoyle", 1)

    dv.start_dialogue("valora_join_dialogue")
    dv._execute_action_trigger("GIVE_ITEM:solar_vigil_tome:1")
    dv._execute_action_trigger("UNLOCK_CHAR:valora")
    dv._close_dialogue()
    assert session.has_character("valora")
    assert session.party.inventory.get("solar_vigil_tome", 0) >= 1
    assert qm.is_quest_completed("chronicles_of_the_oath")
    assert qm.is_quest_active("the_maids_letter")

    # MQ11: The Maid's Letter
    qm.on_player_moved("lindenbrook_village", 640.0, 90.0)
    dv.start_dialogue("marta_lindenbrook_dlg")
    dv._execute_action_trigger("SET_FLAG:marta_cottage_key")
    dv._close_dialogue()
    qm.on_player_moved("rowan_mother_cottage", 320.0, 290.0)
    dv.start_dialogue("rowan_lineage_revelation")
    dv._execute_action_trigger("GIVE_ITEM:maid_testament_letter:1")
    dv._execute_action_trigger("GIVE_ITEM:royal_signet_ring:1")
    dv._execute_action_trigger("SET_FLAG:lineage_revealed")
    dv._close_dialogue()
    assert session.party.inventory.get("maid_testament_letter", 0) >= 1
    assert session.party.inventory.get("royal_signet_ring", 0) >= 1

    dv.start_dialogue("rowan_rachel_grave_scene")
    dv._execute_action_trigger("SET_FLAG:priory_siege_active")
    dv._close_dialogue()
    assert qm.is_quest_completed("the_maids_letter")
    assert qm.is_quest_active("siege_of_the_priory")

    # MQ12: Siege of the Priory
    qm.on_player_moved("broken_light_priory_siege", 640.0, 630.0)
    dv.start_dialogue("malcor_siege_boss_dlg")
    _win_scripted_combat(session, dv, "START_COMBAT:high_inquisitor_malcor:penitent_zealot,chorus_of_damned")
    assert session.party.quest_flags.get("malcor_defeated") is True
    qm.on_enemy_defeated("high_inquisitor_malcor", 1)

    dv.start_dialogue("priory_siege_aftermath")
    dv._execute_action_trigger("HEAL_PARTY")
    dv._close_dialogue()
    assert qm.is_quest_completed("siege_of_the_priory")
    assert qm.is_quest_active("highwatch_spire")

    # MQ13: Highwatch Spire (2 prisms + High Prelate Aldric + confession)
    qm.on_player_moved("highwatch_base_stair", 96.0, 360.0)
    dv._execute_action_trigger("PUZZLE_NODE:hw_prism_1:hw_prism_:2:highwatch_prisms_unlocked")
    dv._execute_action_trigger("PUZZLE_NODE:hw_prism_2:hw_prism_:2:highwatch_prisms_unlocked")
    assert session.party.quest_flags.get("highwatch_prisms_unlocked") is True

    qm.on_player_moved("highwatch_spire_summit", 640.0, 630.0)
    dv.start_dialogue("aldric_boss_encounter")
    _win_scripted_combat(session, dv, "START_COMBAT:high_prelate_aldric:chorus_of_damned,void_mirror")
    assert session.party.quest_flags.get("aldric_defeated") is True
    assert session.pending_dialogue_id == "aldric_confession_dialogue"
    qm.on_enemy_defeated("high_prelate_aldric", 1)

    session.pending_dialogue_id = None
    dv.start_dialogue("aldric_confession_dialogue")
    dv._execute_action_trigger("SET_FLAG:aldric_confessed")
    dv._close_dialogue()

    assert qm.is_quest_completed("highwatch_spire")
    assert session.party.quest_flags.get("act3_complete") is True
    assert session.party.quest_flags.get("capital_route_open") is True
    assert session.party.inventory.get("sunwarden_royal_plate", 0) >= 1
