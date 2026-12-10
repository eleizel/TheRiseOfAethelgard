"""Tests for Oakhaven lore-friendly NPC dialogues, trigger reachability, and state routing."""

from __future__ import annotations

import os
from collections import deque

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from src.core.fsm import GameMode
from src.core.session import GameSession
from src.data.items import ITEM_REGISTRY  # ensure items loads before story modules
from src.data.story.oakhaven_lore_data import OAKHAVEN_LORE_DIALOGUES
from src.frontends.pygame_ce.views.dialogue_view import DialogueView
from src.frontends.pygame_ce.views.exploration_view import ExplorationView
from src.systems.exploration.map_data import Tilemap, load_map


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


def test_oakhaven_lore_dialogue_trees_are_registered_and_valid() -> None:
    from src.data.dialogues import DIALOGUE_REGISTRY, get_dialogue_tree

    assert ITEM_REGISTRY  # sanity check
    for tree_id, tree in OAKHAVEN_LORE_DIALOGUES.items():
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

    # Town Hall post-briefing follow-up dialogue is also registered
    after_tree = get_dialogue_tree("townhall_war_council_after")
    assert after_tree.start_node_id in after_tree.nodes


def test_oakhaven_triggers_do_not_overlap_and_all_lore_npcs_are_reachable() -> None:
    for map_id, spawn in (
        ("oakhaven_village_main", (640, 380)),
        ("inn_interior_oakhaven", (320, 300)),
    ):
        tm = load_map(map_id)
        # No two triggers on the same Oakhaven map should overlap
        for idx, trig_a in enumerate(tm.triggers):
            for trig_b in tm.triggers[idx + 1 :]:
                assert not trig_a.intersects_rect(
                    trig_b.x, trig_b.y, trig_b.width, trig_b.height
                ), f"Overlapping triggers on {map_id}: {trig_a.id} and {trig_b.id}"

        reachable = _reachable_points(tm, spawn[0], spawn[1])
        for trig in tm.triggers:
            if trig.trigger_type != "dialogue":
                continue
            min_dist = min(trig.distance_to(px, py) for px, py in reachable)
            assert min_dist <= 48.0, (
                f"Dialogue trigger '{trig.id}' on '{map_id}' is unreachable (min_dist={min_dist:.1f}px)"
            )


def test_oakhaven_lore_npc_interaction_disambiguation() -> None:
    _ensure_pygame()
    session = GameSession(seed=31)
    session.initialize_new_game()
    session.transition_to(GameMode.EXPLORATION)
    ev = ExplorationView(session)

    # Check every reachable Oakhaven Village Main NPC + adjacent Inn door
    village_cases = [
        ((144.0, 282.0), "up", "oakhaven_inn_watcher"),
        ((223.0, 286.0), "up", "enter_inn_oakhaven"),
        ((296.0, 290.0), "up", "oakhaven_forager_hounds"),
        ((376.0, 360.0), "up", "oakhaven_fountain_girl"),
        ((448.0, 432.0), "down", "oakhaven_kitten_girl"),
        ((688.0, 376.0), "up", "oakhaven_caravan_merchant"),
        ((776.0, 208.0), "up", "oakhaven_explorer_girl"),
    ]
    for (px, py), facing, expected_dlg in village_cases:
        session.pending_dialogue_id = None
        session.transition_to(GameMode.EXPLORATION)
        ev.switch_map("oakhaven_village_main", px, py)
        ev.facing = facing
        ev.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
        assert session.pending_dialogue_id == expected_dlg, (
            f"At {(px, py)} facing {facing}: expected {expected_dlg}, got {session.pending_dialogue_id}"
        )

    # Check Inn interior: Bessa vs Bram counter
    inn_cases = [
        ((400.0, 288.0), "up", "oakhaven_inn_hostess"),
        ((326.0, 184.0), "up", "oakhaven_inn_open"),
    ]
    for (px, py), facing, expected_dlg in inn_cases:
        session.pending_dialogue_id = None
        session.transition_to(GameMode.EXPLORATION)
        ev.switch_map("inn_interior_oakhaven", px, py)
        ev.facing = facing
        ev.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
        assert session.pending_dialogue_id == expected_dlg


def test_oakhaven_lore_dialogue_progression_routing() -> None:
    _ensure_pygame()
    session = GameSession(seed=73)
    session.initialize_new_game()
    session.transition_to(GameMode.EXPLORATION)
    qm = session.quest_manager
    dv = DialogueView(session)

    # Initial Act I start (before Briarwood Treant, Lyra rescue, or Rooted Hollows)
    for base_id in (
        "oakhaven_kitten_girl",
        "oakhaven_explorer_girl",
        "oakhaven_fountain_girl",
        "oakhaven_caravan_merchant",
        "oakhaven_inn_watcher",
        "oakhaven_inn_hostess",
    ):
        dv.start_dialogue(base_id)
        assert dv.current_tree is not None and dv.current_tree.id == base_id

    # Rescuing Lyra updates Tilly by the fountain
    session.unlock_character("lyra")
    dv.start_dialogue("oakhaven_fountain_girl")
    assert dv.current_tree is not None and dv.current_tree.id == "oakhaven_fountain_girl_lyra"

    # Completing MQ1 (shadow_in_briarwood) updates Alden outside the Inn
    qm.completed_quests.append("shadow_in_briarwood")
    qm.active_quests.pop("shadow_in_briarwood", None)
    dv.start_dialogue("oakhaven_inn_watcher")
    assert dv.current_tree is not None and dv.current_tree.id == "oakhaven_inn_watcher_after"

    # Completing MQ2 (whispers_in_the_roots) updates Lina, Pippa, and Bessa
    qm.completed_quests.append("whispers_in_the_roots")
    qm.active_quests.pop("whispers_in_the_roots", None)
    qm.initialize_auto_quests()
    assert qm.is_quest_active("the_seal_in_the_ashes")

    dv.start_dialogue("oakhaven_kitten_girl")
    assert dv.current_tree is not None and dv.current_tree.id == "oakhaven_kitten_girl_calm"

    dv.start_dialogue("oakhaven_explorer_girl")
    assert dv.current_tree is not None and dv.current_tree.id == "oakhaven_explorer_girl_council"

    dv.start_dialogue("oakhaven_inn_hostess")
    assert dv.current_tree is not None and dv.current_tree.id == "oakhaven_inn_hostess_clear"

    # Before war council briefing finishes, townhall_war_council still plays the full scene
    qm.on_player_moved("townhall_interior_oakhaven", 320.0, 290.0)
    dv.start_dialogue("townhall_war_council")
    assert dv.current_tree is not None and dv.current_tree.id == "townhall_war_council"
    dv._execute_action_trigger("SET_FLAG:oakhaven_north_unlocked")
    dv._close_dialogue()

    # After war council briefing completes, revisiting routes to follow-up, and Pippa & Haldor react
    dv.start_dialogue("townhall_war_council")
    assert dv.current_tree is not None and dv.current_tree.id == "townhall_war_council_after"

    dv.start_dialogue("oakhaven_explorer_girl")
    assert dv.current_tree is not None and dv.current_tree.id == "oakhaven_explorer_girl_road"

    dv.start_dialogue("oakhaven_caravan_merchant")
    assert dv.current_tree is not None and dv.current_tree.id == "oakhaven_caravan_merchant_blockade"

    # After breaking the blockade (act1_complete) and opening Caelen's tunnel (sq1_complete)
    session.party.quest_flags["act1_complete"] = True
    dv.start_dialogue("oakhaven_caravan_merchant")
    assert dv.current_tree is not None and dv.current_tree.id == "oakhaven_caravan_merchant_open"

    session.party.quest_flags["sq1_complete"] = True
    dv.start_dialogue("oakhaven_kitten_girl")
    assert dv.current_tree is not None and dv.current_tree.id == "oakhaven_kitten_girl_tunnel"
