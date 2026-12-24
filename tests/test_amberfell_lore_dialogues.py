"""Tests for Amberfell lore-friendly NPC dialogues, sprite sizes, reachability, and state routing."""

from __future__ import annotations

import os
from collections import deque
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from src.core.fsm import GameMode
from src.core.session import GameSession
from src.data.dialogues import DIALOGUE_REGISTRY, get_dialogue_tree
from src.data.story.amberfell_lore_data import AMBERFELL_LORE_DIALOGUES
from src.frontends.pygame_ce.views.dialogue_view import DialogueView
from src.frontends.pygame_ce.views.exploration_view import ExplorationView
from src.systems.exploration.map_data import Tilemap, load_map

REPO_ROOT = Path(__file__).resolve().parent.parent

EXPECTED_NEW_NPCS: dict[str, tuple[str, int, int, str]] = {
    "amberfell_lyceum_sentry": (
        "assets/sprites/npcs/guardia_01_guardia_vigilante.png",
        64,
        80,
        "amberfell_north_sentry",
    ),
    "amberfell_deepforge_miner": (
        "assets/sprites/npcs/npc_01_herrero.png",
        64,
        80,
        "amberfell_west_miner",
    ),
    "amberfell_market_vendor": (
        "assets/sprites/npcs/npc_variant_03_trabajador_barbudo.png",
        64,
        80,
        "amberfell_market_vendor",
    ),
    "amberfell_greywood_scout": (
        "assets/sprites/npcs/guardia_08_explorador_del_bosque.png",
        64,
        80,
        "amberfell_south_scout",
    ),
    "amberfell_watch_boy": (
        "assets/sprites/npcs/nino_07_tirachinas.png",
        64,
        64,
        "amberfell_east_boy",
    ),
}


def _ensure_pygame() -> None:
    pygame.init()
    if pygame.display.get_surface() is None:
        pygame.display.set_mode((640, 360))


def _reachable_points(tm: Tilemap, start_x: int, start_y: int, step: int = 8) -> set[tuple[int, int]]:
    sx, sy = (start_x // step) * step, (start_y // step) * step
    visited: set[tuple[int, int]] = {(sx, sy)}
    queue: deque[tuple[int, int]] = deque([(sx, sy)])
    while queue:
        x, y = queue.popleft()
        for dx, dy in ((step, 0), (-step, 0), (0, step), (0, -step)):
            nx, ny = x + dx, y + dy
            if (nx, ny) in visited:
                continue
            if 0 <= nx < tm.pixel_width and 0 <= ny < tm.pixel_height:
                if not tm.is_rect_colliding(nx - 8, ny - 10, 16, 10):
                    visited.add((nx, ny))
                    queue.append((nx, ny))
    return visited


def test_amberfell_lore_dialogue_trees_are_registered_and_valid() -> None:
    assert len(AMBERFELL_LORE_DIALOGUES) == 10
    for tree_id, tree in AMBERFELL_LORE_DIALOGUES.items():
        assert tree_id in DIALOGUE_REGISTRY
        loaded = get_dialogue_tree(tree_id)
        assert loaded.id == tree_id
        assert loaded.start_node_id in loaded.nodes
        for node in loaded.nodes.values():
            assert node.speaker_name.strip()
            assert node.text.strip()
            if node.next_node_id is not None:
                assert node.next_node_id in loaded.nodes
            for choice in node.choices:
                if choice.target_node_id is not None:
                    assert choice.target_node_id in loaded.nodes


def test_amberfell_new_npcs_sprites_dimensions_and_non_overlapping_triggers() -> None:
    _ensure_pygame()
    tm = load_map("amberfell_town")

    props_by_id = {p.id: p for p in tm.props}
    triggers_by_dlg = {t.dialogue_id: t for t in tm.triggers if t.trigger_type == "dialogue"}

    # Verify all 5 new NPCs exist with valid sprites, strict dimensions, and collision-free solid_rects
    for prop_id, (sprite_rel, exp_w, exp_h, dlg_id) in EXPECTED_NEW_NPCS.items():
        assert prop_id in props_by_id, f"Missing NPC prop '{prop_id}' in amberfell_town"
        prop = props_by_id[prop_id]
        assert prop.prop_type == "npc"
        assert prop.sprite == sprite_rel
        assert (prop.width, prop.height) == (exp_w, exp_h)

        sprite_path = REPO_ROOT / sprite_rel
        assert sprite_path.is_file(), f"Missing sprite file: {sprite_path}"
        surf = pygame.image.load(str(sprite_path))
        assert surf.get_size() == (exp_w, exp_h), (
            f"Sprite {sprite_rel} has size {surf.get_size()}, expected {(exp_w, exp_h)}"
        )

        # Ensure prop solid_rect does not intersect any static map collision box
        assert prop.solid_rect is not None
        sx, sy, sw, sh = prop.solid_rect
        world_rect = pygame.Rect(prop.x + sx, prop.y + sy, sw, sh)
        for col in tm.collision_boxes:
            col_rect = pygame.Rect(col.x, col.y, col.width, col.height)
            assert not world_rect.colliderect(col_rect), (
                f"NPC '{prop_id}' solid_rect {world_rect} overlaps map collision '{col.id}' {col_rect}"
            )

        assert dlg_id in triggers_by_dlg, f"Missing dialogue trigger for '{dlg_id}' in amberfell_town"

    # No two triggers on amberfell_town should overlap
    for idx, trig_a in enumerate(tm.triggers):
        for trig_b in tm.triggers[idx + 1 :]:
            assert not trig_a.intersects_rect(
                trig_b.x, trig_b.y, trig_b.width, trig_b.height
            ), f"Overlapping triggers on amberfell_town: {trig_a.id} and {trig_b.id}"

    # All dialogue triggers and major town exits remain reachable via BFS from central square
    reachable = _reachable_points(tm, 640, 360)
    for trig in tm.triggers:
        if trig.trigger_type != "dialogue":
            continue
        min_dist = min(trig.distance_to(px, py) for px, py in reachable)
        assert min_dist <= 48.0, (
            f"Dialogue trigger '{trig.id}' on amberfell_town is unreachable (min_dist={min_dist:.1f}px)"
        )

    for exit_id in ("exit_to_lyceum", "exit_to_deepforge", "exit_to_greywood", "exit_to_overlook"):
        exit_trig = next(t for t in tm.triggers if t.id == exit_id)
        min_dist = min(exit_trig.distance_to(px, py) for px, py in reachable)
        assert min_dist <= 16.0, f"Town exit '{exit_id}' blocked by NPC placement (min_dist={min_dist:.1f}px)"


def test_amberfell_lore_npc_interaction_disambiguation() -> None:
    _ensure_pygame()
    session = GameSession(seed=41)
    session.initialize_new_game()
    session.transition_to(GameMode.EXPLORATION)
    ev = ExplorationView(session)

    # New lore NPCs + nearby existing Amberfell NPCs
    cases = [
        ((676.0, 184.0), "up", "amberfell_north_sentry"),
        ((147.0, 384.0), "up", "amberfell_west_miner"),
        ((398.0, 356.0), "up", "amberfell_market_vendor"),
        ((602.0, 610.0), "up", "amberfell_south_scout"),
        ((912.0, 370.0), "up", "amberfell_east_boy"),
        ((590.0, 334.0), "up", "amberfell_guard_captain"),
        ((596.0, 470.0), "up", "jack_amberfell_intro"),
        ((312.0, 380.0), "left", "sq8_oakhaven_intro"),
        ((730.0, 350.0), "right", "sq5_bounty_intro"),
        ((1055.0, 340.0), "up", "sq1_courier_intro"),
    ]
    for (px, py), facing, expected_dlg in cases:
        session.pending_dialogue_id = None
        session.transition_to(GameMode.EXPLORATION)
        ev.switch_map("amberfell_town", px, py)
        ev.facing = facing
        ev.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
        assert session.pending_dialogue_id == expected_dlg, (
            f"At {(px, py)} facing {facing}: expected {expected_dlg}, got {session.pending_dialogue_id}"
        )


def test_amberfell_lore_dialogue_progression_routing() -> None:
    _ensure_pygame()
    session = GameSession(seed=89)
    session.initialize_new_game()
    session.transition_to(GameMode.EXPLORATION)
    dv = DialogueView(session)

    # Initial Act II arrival state (all base lore dialogues)
    for base_id in (
        "amberfell_north_sentry",
        "amberfell_west_miner",
        "amberfell_market_vendor",
        "amberfell_south_scout",
        "amberfell_east_boy",
    ):
        dv.start_dialogue(base_id)
        assert dv.current_tree is not None and dv.current_tree.id == base_id

    # Rescuing the Greywood trappers (mq5_complete) updates Sentry Dorian & Scout Kael
    session.party.quest_flags["mq5_complete"] = True
    dv.start_dialogue("amberfell_north_sentry")
    assert dv.current_tree is not None and dv.current_tree.id == "amberfell_north_sentry_open"
    dv.start_dialogue("amberfell_south_scout")
    assert dv.current_tree is not None and dv.current_tree.id == "amberfell_south_scout_clear"

    # Sealing the Deepforge vein (sq2_complete) updates Orson
    session.party.quest_flags["sq2_complete"] = True
    dv.start_dialogue("amberfell_west_miner")
    assert dv.current_tree is not None and dv.current_tree.id == "amberfell_west_miner_safe"

    # Reopening contact with Oakhaven (sq8_complete) updates Verna
    session.party.quest_flags["sq8_complete"] = True
    dv.start_dialogue("amberfell_market_vendor")
    assert dv.current_tree is not None and dv.current_tree.id == "amberfell_market_vendor_relief"

    # Clearing the Briarwood Stalker bounty (sq5_complete) updates Milo
    session.party.quest_flags["sq5_complete"] = True
    dv.start_dialogue("amberfell_east_boy")
    assert dv.current_tree is not None and dv.current_tree.id == "amberfell_east_boy_hero"
