import json
import os
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from src.tools.map_editor import MODE_COLLISION, MODE_DIALOGUE, VisualMapEditor


def _create_dummy_maps_project(tmp_path: Path, count: int = 50) -> Path:
    maps_dir = tmp_path / "assets" / "maps"
    maps_dir.mkdir(parents=True)
    for i in range(count):
        map_id = f"zone_{i:02d}_area"
        mdir = maps_dir / map_id
        mdir.mkdir()
        (mdir / "map.json").write_text(
            json.dumps(
                {
                    "id": map_id,
                    "name": f"Zone {i:02d}",
                    "dimensions": {"width": 320, "height": 240},
                    "collisions": [],
                    "triggers": [],
                    "props": [],
                }
            ),
            encoding="utf-8",
        )
    return tmp_path


def test_sidebar_controls_stay_within_viewport_with_50_maps(tmp_path: Path):
    project_root = _create_dummy_maps_project(tmp_path, 50)
    editor = VisualMapEditor(project_root, "zone_00_area")

    layout = editor._get_sidebar_layout()
    assert len(editor.available_maps) == 50
    assert layout["map_dropdown_rect"].bottom < 120
    assert layout["mode_rects"][-1][3].bottom < 400
    assert layout["snap_rects"][-1][2].bottom < 450
    assert layout["inspector_y"] < editor.screen_h


def test_dropdown_open_close_on_trigger_and_outside_click(tmp_path: Path):
    project_root = _create_dummy_maps_project(tmp_path, 30)
    editor = VisualMapEditor(project_root, "zone_00_area")
    trigger_rect = editor._get_sidebar_layout()["map_dropdown_rect"]

    # Click trigger -> opens dropdown
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=trigger_rect.center))
    editor.handle_events()
    assert editor.map_dropdown_open is True

    # Click trigger again -> closes dropdown
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=trigger_rect.center))
    editor.handle_events()
    assert editor.map_dropdown_open is False

    # Open again, then click outside on canvas -> closes without drawing a rect
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=trigger_rect.center))
    editor.handle_events()
    assert editor.map_dropdown_open is True

    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(100, 100)))
    editor.handle_events()
    assert editor.map_dropdown_open is False
    assert editor.is_drawing_rect is False


def test_dropdown_scroll_and_select_scrolled_map(tmp_path: Path):
    project_root = _create_dummy_maps_project(tmp_path, 40)
    editor = VisualMapEditor(project_root, "zone_00_area")
    trigger_rect = editor._get_sidebar_layout()["map_dropdown_rect"]

    # Open dropdown
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=trigger_rect.center))
    editor.handle_events()
    assert editor.map_dropdown_open is True

    geom_before = editor._get_map_dropdown_geometry()
    assert geom_before["needs_scrollbar"] is True
    assert geom_before["scroll"] == 0

    # Legacy wheel buttons (4, 5) must not close the dropdown
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=5, pos=geom_before["panel_rect"].center))
    editor.handle_events()
    assert editor.map_dropdown_open is True

    # Scroll down via MOUSEWHEEL over the panel
    pygame.mouse.set_pos(geom_before["panel_rect"].center)
    pygame.event.post(pygame.event.Event(pygame.MOUSEWHEEL, x=0, y=-5))
    editor.handle_events()
    assert editor.map_dropdown_scroll > 0

    # Click first visible item in the scrolled list
    geom_after = editor._get_map_dropdown_geometry()
    _, expected_map, first_item_rect = geom_after["item_rects"][0]
    assert expected_map != "zone_00_area"

    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=first_item_rect.center))
    editor.handle_events()
    assert editor.map_dropdown_open is False
    assert editor.map_id == expected_map


def test_dropdown_keyboard_filter_navigation_and_escape(tmp_path: Path):
    project_root = _create_dummy_maps_project(tmp_path, 35)
    editor = VisualMapEditor(project_root, "zone_00_area")
    editor.current_mode = MODE_COLLISION
    trigger_rect = editor._get_sidebar_layout()["map_dropdown_rect"]

    # Open dropdown
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=trigger_rect.center))
    editor.handle_events()

    # Type "25" -> should filter to zone_25_area without triggering mode 2 shortcut
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_2, unicode="2"))
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_5, unicode="5"))
    editor.handle_events()
    assert editor.current_mode == MODE_COLLISION
    assert editor.map_dropdown_filter == "25"
    assert editor._get_filtered_maps() == ["zone_25_area"]

    # Press Enter -> selects zone_25_area and closes dropdown
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, unicode="\r"))
    editor.handle_events()
    assert editor.map_dropdown_open is False
    assert editor.map_id == "zone_25_area"

    # Re-open, type filter, then Escape -> closes and clears filter
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=trigger_rect.center))
    editor.handle_events()
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_2, unicode="2"))
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE, unicode="\x1b"))
    editor.handle_events()
    assert editor.map_dropdown_open is False
    assert editor.map_dropdown_filter == ""
    assert editor.current_mode != MODE_DIALOGUE


def test_dropdown_render_with_50_maps_and_empty_filter(tmp_path: Path):
    project_root = _create_dummy_maps_project(tmp_path, 50)
    editor = VisualMapEditor(project_root, "zone_00_area")

    # Closed
    editor.render()

    # Open with items
    editor._open_map_dropdown()
    editor.render()

    # Open with empty filter result
    editor.map_dropdown_filter = "nonexistent_map_xyz"
    editor.render()
