"""E2E and asset tests for Phase S1 Wave 2 recruitment sidequests (SQ1-SQ4)."""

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

S1_NEW_MAPS = (
    "smuggler_tunnels_pass",
    "deepforge_mines_entry",
    "deepforge_molten_heart",
    "thaddeus_workshop_ruins",
    "highroad_waystation_inn",
)

PROMOTED_BCK_SPRITES = (
    ("flayed_duelist.png", (112, 112)),
    ("slag_homunculus.png", (80, 80)),
    ("furnace_warden.png", (112, 112)),
    ("ironforge_tyrant.png", (112, 112)),
    ("brass_tyrant_mk4.png", (128, 144)),
    ("molten_sovereign.png", (128, 144)),
    ("blood_god_avatar.png", (128, 144)),
)


def _win_scripted_combat(session: GameSession, dv: DialogueView, trigger: str) -> None:
    dv._execute_action_trigger(trigger)
    assert session.combat is not None
    for enemy in session.combat.enemies:
        enemy.current_hp = 0
    session.combat.phase = CombatPhase.VICTORY
    cv = CombatView(session)
    cv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))


def test_s1_maps_sprites_and_collision_free_transitions() -> None:
    root = Path(__file__).resolve().parents[1] / "assets"
    for filename, expected_size in PROMOTED_BCK_SPRITES:
        p = root / "sprites" / "enemies" / filename
        assert p.exists(), f"Missing promoted sprite: {p}"
        with Image.open(p) as im:
            assert im.size == expected_size

    for map_id in S1_NEW_MAPS:
        tm = load_map(map_id)
        assert (tm.pixel_width, tm.pixel_height) == (1280, 720)
        bg = root / "backgrounds" / "combat" / map_id / "combat_background_01.png"
        assert bg.exists(), f"Missing combat BG: {bg}"

    # Verify bidirectional transitions and collision-free spawns
    pairs = (
        ("amberfell_town", "enter_smuggler_tunnels", "smuggler_tunnels_pass", "exit_back_amberfell_sq1"),
        ("smuggler_tunnels_pass", "exit_to_oakhaven_shortcut", "oakhaven_village_main", "enter_oakhaven_smuggler_hatch"),
        ("amberfell_town", "exit_to_deepforge", "deepforge_mines_entry", "exit_back_amberfell_sq2"),
        ("deepforge_mines_entry", "exit_to_molten_heart", "deepforge_molten_heart", "exit_back_deepforge_entry"),
        ("lyceum_courtyard", "exit_to_thaddeus_workshop", "thaddeus_workshop_ruins", "exit_back_lyceum_sq3"),
        ("lindenbrook_village", "exit_to_highroad_waystation", "highroad_waystation_inn", "exit_back_lindenbrook_sq4"),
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


def test_sq1_to_sq4_recruitment_flow_and_rewards() -> None:
    pygame.init()
    if pygame.display.get_surface() is None:
        pygame.display.set_mode((640, 360))

    session = GameSession(seed=77)
    session.initialize_new_game()
    session.transition_to(GameMode.EXPLORATION)
    qm = session.quest_manager
    dv = DialogueView(session)

    # SQ1: Caelen
    dv._execute_action_trigger("SET_FLAG:sq1_started")
    dv._execute_action_trigger("START_QUEST:sq1_smuggler_tunnels")
    qm.on_player_moved("smuggler_tunnels_pass", 96.0, 360.0)
    dv.start_dialogue("sq1_caelen_recruit")
    assert dv.current_tree is not None and dv.current_tree.id == "sq1_caelen_recruit_locked"
    _win_scripted_combat(session, dv, "START_COMBAT:flayed_duelist:council_halberdier,crypt_lurker")
    qm.on_enemy_defeated("flayed_duelist", 1)
    assert session.party.quest_flags.get("flayed_duelist_defeated") is True
    dv._execute_action_trigger("UNLOCK_CHAR:caelen")
    qm.on_dialogue_finished("sq1_caelen_recruit")
    assert session.has_character("caelen")
    assert qm.is_quest_completed("sq1_smuggler_tunnels")
    assert session.party.quest_flags.get("sq1_complete") is True
    assert session.party.has_item("shadowweave_cloak")

    # SQ2: Goran
    dv._execute_action_trigger("SET_FLAG:sq2_started")
    dv._execute_action_trigger("START_QUEST:sq2_deepforge_vein")
    qm.on_player_moved("deepforge_mines_entry", 1150.0, 360.0)
    qm.on_player_moved("deepforge_molten_heart", 1160.0, 360.0)
    _win_scripted_combat(session, dv, "START_COMBAT:molten_sovereign:slag_homunculus,furnace_warden")
    qm.on_enemy_defeated("molten_sovereign", 1)
    dv._execute_action_trigger("UNLOCK_CHAR:goran")
    qm.on_dialogue_finished("sq2_goran_recruit")
    assert session.has_character("goran")
    assert qm.is_quest_completed("sq2_deepforge_vein")
    assert session.party.quest_flags.get("sq2_complete") is True
    assert session.party.has_item("emberforged_greataxe")

    # SQ3: Thaddeus (with 2-coil puzzle guard)
    dv._execute_action_trigger("SET_FLAG:sq3_started")
    dv._execute_action_trigger("START_QUEST:sq3_runaway_experiment")
    qm.on_player_moved("thaddeus_workshop_ruins", 1150.0, 360.0)
    dv.start_dialogue("sq3_brass_tyrant_boss")
    assert dv.current_tree is not None and dv.current_tree.id == "sq3_coils_locked"
    dv._execute_action_trigger("PUZZLE_NODE:sq3_coil_a:sq3_coil_:2:sq3_coils_stabilized")
    dv._execute_action_trigger("PUZZLE_NODE:sq3_coil_b:sq3_coil_:2:sq3_coils_stabilized")
    _win_scripted_combat(session, dv, "START_COMBAT:brass_tyrant_mk4:clockwork_flayer,possessed_grimoire")
    qm.on_enemy_defeated("brass_tyrant_mk4", 1)
    dv._execute_action_trigger("UNLOCK_CHAR:thaddeus")
    qm.on_dialogue_finished("sq3_thaddeus_recruit")
    assert session.has_character("thaddeus")
    assert qm.is_quest_completed("sq3_runaway_experiment")
    assert session.party.quest_flags.get("sq3_complete") is True
    assert session.party.has_item("leyline_capacitor")

    # SQ4: Zephyr
    dv._execute_action_trigger("SET_FLAG:sq4_started")
    dv._execute_action_trigger("START_QUEST:sq4_phantom_regent_ballad")
    qm.on_player_moved("highroad_waystation_inn", 1150.0, 360.0)
    _win_scripted_combat(session, dv, "START_COMBAT:blood_god_avatar:hemomancer_acolyte,sanguine_thrall")
    qm.on_enemy_defeated("blood_god_avatar", 1)
    dv._execute_action_trigger("UNLOCK_CHAR:zephyr")
    qm.on_dialogue_finished("sq4_zephyr_recruit")
    assert session.has_character("zephyr")
    assert qm.is_quest_completed("sq4_phantom_regent_ballad")
    assert session.party.quest_flags.get("sq4_complete") is True
    assert session.party.has_item("steppe_songbow")
