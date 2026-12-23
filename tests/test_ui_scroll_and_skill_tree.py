from __future__ import annotations

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

from src.core.session import GameSession
from src.data.skill_trees import CHARACTER_TREES, create_character_skill_tree
from src.frontends.pygame_ce.ui_manager import GameUIManager
from src.frontends.pygame_ce.views.combat_view import CombatView
from src.frontends.pygame_ce.views.menu_view import MenuView
from src.frontends.pygame_ce.views.shop_view import ShopView
from src.systems.combat.round_combat import RoundCombat


def test_inventory_and_shop_auto_scroll():
    session = GameSession(seed=42)
    session.initialize_new_game()
    for i in range(1, 7):
        session.party.add_item(f"armory_t{i}_vanguard_blade", 1)
        session.party.add_item(f"armory_t{i}_heavy_armor", 1)
        session.party.add_item(f"armory_t{i}_vital_charm", 1)

    ui_mgr = GameUIManager((1280, 720))
    mv = MenuView(session=session, ui_manager=ui_mgr)
    mv.on_enter()
    mv.active_tab_idx = 1  # Inventory
    mv._rebuild_ui()

    assert mv._inv_scroll is not None
    assert mv._inv_scroll_y == 0.0
    for _ in range(14):
        mv.handle_event(pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_DOWN}))
    assert mv._inv_scroll_y > 0.0

    # ShopView auto-scroll
    session.pending_shop_id = "oakhaven_shop"
    sv = ShopView(session=session, ui_manager=ui_mgr)
    sv.on_enter()
    assert sv._scroll is not None
    for _ in range(14):
        sv.handle_event(pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_DOWN}))
    assert sv._scroll_y > 0.0


def test_skill_tree_redesign_zero_overlap_and_2d_navigation():
    session = GameSession(seed=42)
    session.initialize_new_game()
    ui_mgr = GameUIManager((1280, 720))
    mv = MenuView(session=session, ui_manager=ui_mgr)
    mv.on_enter()
    mv.active_tab_idx = 3  # Skill Trees
    mv._rebuild_ui()

    # Verify zero overlapping cards across all 10 character skill trees
    for cid in CHARACTER_TREES:
        tree = create_character_skill_tree(cid)
        char = session.party.active_members[0]
        mv._render_skill_tree_surface(tree, char, 796, 446)
        rects = list(mv._skill_node_rects.values())
        assert len(rects) == len(tree.nodes)
        for i in range(len(rects)):
            for j in range(i + 1, len(rects)):
                assert not rects[i].colliderect(rects[j]), f"Overlap in {cid} tree: {rects[i]} vs {rects[j]}"

    # 2D navigation: Down moves to Tier 2, Up back to Tier 1, Up again focuses header
    assert mv.node_index == 0
    mv.handle_event(pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_RIGHT}))
    assert mv.node_index == 1
    mv.handle_event(pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_DOWN}))
    assert mv.node_index >= 4
    mv.handle_event(pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_UP}))
    assert mv.node_index < 4
    mv.handle_event(pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_UP}))
    assert mv._skill_header_focused is True

    # Tab switches character directly
    mv.handle_event(pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_TAB}))
    assert mv.char_index == 1
    assert mv._skill_header_focused is False


def test_skill_tree_mouse_click_selects_and_unlocks_nodes():
    session = GameSession(seed=42)
    session.initialize_new_game()
    rowan = session.party.active_members[0]
    rowan.skill_points = 2

    ui_mgr = GameUIManager((1280, 720))
    mv = MenuView(session=session, ui_manager=ui_mgr)
    mv.on_enter()
    try:
        mv.active_tab_idx = mv.tabs.index("Skill Trees")
        mv._rebuild_ui()

        assert mv._skill_canvas_img is not None
        tree = session.skill_trees[rowan.id]
        node_ids = list(tree.nodes.keys())
        canvas_rect = mv._skill_canvas_img.get_abs_rect()

        def node_center(nid: str) -> tuple[int, int]:
            r = mv._skill_node_rects[nid]
            return (canvas_rect.left + r.centerx, canvas_rect.top + r.centery)

        # Case A: clicking already-selected node 0 unlocks it without AttributeError
        mv.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=node_center(node_ids[0])))
        assert node_ids[0] in tree.unlocked_nodes
        assert rowan.skill_points == 1

        # Case B: clicking top-left edge of node 1 selects it (canvas-relative hit-test)
        r1 = mv._skill_node_rects[node_ids[1]]
        edge_pos = (canvas_rect.left + r1.left + 2, canvas_rect.top + r1.top + 2)
        mv.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=edge_pos))
        assert mv.node_index == 1
        assert mv._skill_header_focused is False
        assert node_ids[1] not in tree.unlocked_nodes
        assert mv._skill_desc_box is not None
        assert tree.nodes[node_ids[1]].name in mv._skill_desc_box.html_text

        # Case C: clicking a Tier-2 node (index 4) sets flat node_index == 4 (not row index 1)
        mv.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=node_center(node_ids[4])))
        assert mv.node_index == 4

        # Case D: clicking node 1 twice selects then unlocks
        mv.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=node_center(node_ids[1])))
        assert mv.node_index == 1
        assert node_ids[1] not in tree.unlocked_nodes
        mv.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=node_center(node_ids[1])))
        assert node_ids[1] in tree.unlocked_nodes
        assert rowan.skill_points == 0

        # Case E: clicking node 2 while header is focused unfocuses header without unlocking
        mv._skill_header_focused = True
        mv.node_index = 2
        rowan.skill_points = 1
        mv.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=node_center(node_ids[2])))
        assert mv._skill_header_focused is False
        assert mv.node_index == 2
        assert node_ids[2] not in tree.unlocked_nodes
    finally:
        mv.on_exit()


def test_combat_view_filters_non_consumables_and_paginates():
    session = GameSession(seed=42)
    session.initialize_new_game()
    for cid in ("greater_healing_draught", "sunlight_salve", "arcane_elixir", "warriors_tonic", "ironbark_brew"):
        session.party.add_item(cid, 1)
    session.party.add_item("beast_fang", 2)  # Material should be filtered out

    from src.data.enemies import create_enemy

    combat = RoundCombat(party=session.party, enemies=[create_enemy("thornvein_creeper", "e1")])
    session.combat = combat
    cv = CombatView(session=session)
    consumables = cv._get_combat_consumables()
    assert "beast_fang" not in consumables
    assert "sunwarden_blade" not in consumables
    assert len(consumables) > 6
