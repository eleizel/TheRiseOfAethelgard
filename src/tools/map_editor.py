"""The Rise of Aethelgard - Interactive Visual Map Editor.

Launch with:
    .venv\\Scripts\\python src/tools/map_editor.py [map_id]

Features:
- Pan (Middle click or Space+Drag or Arrow keys) and Zoom (Mouse Wheel or +/-).
- Snap-to-Grid toggle (Freeform, 8px, 16px, 32px).
- Click & Drag to create boxes in active mode:
    [1] Collision Box (Red)
    [2] Dialogue Trigger (Green)
    [3] Map Transition Trigger (Blue)
    [4] Point Light Prop (Yellow)
- Selection & Editing:
    - Click to select an element.
    - Drag body to move, drag bottom-right corner handle to resize.
    - Delete / Backspace to remove selected element.
    - Sidebar fields to edit ID, dialogue_id, target_map_id, target_x/y, radius, flicker.
- Fast map switcher dropdown: switch between Oakhaven Village, Briarwood Verge, etc.
- 1-Click Save (Ctrl+S or Save Button) which updates map.json (with automatic backup)
  and regenerates collision_overlay.png.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import pygame

if __package__:
    from .map_editor_utils import next_unique_id, validate_map_data
else:
    from map_editor_utils import next_unique_id, validate_map_data

FONT_SMALL: pygame.font.Font
FONT_MED: pygame.font.Font
FONT_TITLE: pygame.font.Font


def _ensure_fonts() -> None:
    global FONT_SMALL, FONT_MED, FONT_TITLE
    if not pygame.get_init():
        pygame.init()
    if not pygame.font.get_init():
        pygame.font.init()
    FONT_SMALL = pygame.font.SysFont("consolas", 12)
    FONT_MED = pygame.font.SysFont("arial", 14, bold=True)
    FONT_TITLE = pygame.font.SysFont("arial", 16, bold=True)


_ensure_fonts()

# Colors
COLOR_BG = (24, 26, 32)
COLOR_PANEL = (32, 35, 45)
COLOR_PANEL_BORDER = (55, 60, 75)
COLOR_TEXT = (220, 225, 235)
COLOR_TEXT_DIM = (140, 145, 160)
COLOR_TEXT_ACCENT = (255, 205, 90)

COLOR_COLLISION_FILL = (235, 45, 45, 90)
COLOR_COLLISION_LINE = (255, 50, 50, 240)
COLOR_DIALOGUE_FILL = (40, 215, 95, 95)
COLOR_DIALOGUE_LINE = (60, 255, 120, 240)
COLOR_TRANSITION_FILL = (45, 120, 245, 95)
COLOR_TRANSITION_LINE = (80, 160, 255, 240)
COLOR_LIGHT_FILL = (255, 230, 70, 130)
COLOR_LIGHT_LINE = (255, 240, 100, 240)
COLOR_PROP_FILL = (180, 95, 245, 95)
COLOR_PROP_LINE = (210, 120, 255, 240)
COLOR_NPC_LINE = (110, 220, 255, 240)

MODE_COLLISION = "collision"
MODE_DIALOGUE = "dialogue"
MODE_TRANSITION = "transition"
MODE_LIGHT = "light"
MODE_NPC = "npc"
MODE_PROP = "prop"

SIDEBAR_WIDTH = 320
MAP_DROPDOWN_ITEM_H = 24
MAP_DROPDOWN_SEARCH_H = 26
MAP_DROPDOWN_MAX_VISIBLE = 14
MAP_DROPDOWN_SCROLLBAR_W = 10


class VisualMapEditor:
    def __init__(self, project_root: Path, initial_map_id: str = "oakhaven_village"):
        _ensure_fonts()
        self.project_root = project_root
        self.maps_dir = project_root / "assets" / "maps"
        self.available_maps = self._discover_maps()
        self.available_npc_sprites = self._discover_npc_sprites()
        self.selected_npc_sprite_idx = 0
        self.available_prop_sprites = self._discover_prop_sprites()
        self.selected_prop_sprite_idx = 0
        self._prop_sprite_cache: dict[str, pygame.Surface] = {}

        self.screen_w = 1280
        self.screen_h = 768
        self.screen = pygame.display.set_mode((self.screen_w, self.screen_h), pygame.RESIZABLE)
        pygame.display.set_caption("Aethelgard Map Editor - [Gideon Edition]")

        self.clock = pygame.time.Clock()
        self.running = True

        # Editor Viewport State
        self.zoom_levels = [0.25, 0.35, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0]
        self.zoom_idx = 4  # 1.0 default
        self.zoom = self.zoom_levels[self.zoom_idx]
        self.camera_x = 40.0
        self.camera_y = 60.0
        self.is_panning = False
        self.pan_start_mouse = (0, 0)
        self.pan_start_cam = (0.0, 0.0)

        # Snapping: 0 (Off), 8, 16, 32
        self.snap_options = [0, 8, 16, 32]
        self.snap_idx = 3  # 32px snap default

        # Modes & Creation
        self.current_mode = MODE_COLLISION
        self.drag_start_world: tuple[int, int] | None = None
        self.is_drawing_rect = False
        self.current_drag_rect: tuple[int, int, int, int] | None = None

        # Selection & Resizing
        self.selected_item: dict[str, Any] | None = None
        self.selected_category: str | None = None  # "collisions", "triggers", "props"
        self.is_moving_selection = False
        self.is_resizing_selection = False
        self.move_offset = (0, 0)

        # Status / Feedback
        self.status_message = "Ready. Select a mode [1-4], draw boxes or click to edit."
        self.status_timer = 0

        # UI Input Field active
        self.active_text_field: str | None = None
        self.active_text_val: str = ""

        # Map Switcher Dropdown State
        self.map_dropdown_open: bool = False
        self.map_dropdown_scroll: int = 0
        self.map_dropdown_filter: str = ""
        self.map_dropdown_highlight_idx: int = 0
        self.is_dragging_dropdown_scrollbar: bool = False

        # Load Map Data
        self.map_id = initial_map_id if initial_map_id in self.available_maps else (self.available_maps[0] if self.available_maps else "")
        self.map_data: dict[str, Any] = {}
        self.bg_surface: pygame.Surface | None = None
        self.load_map(self.map_id)

    def _discover_maps(self) -> list[str]:
        if not self.maps_dir.exists():
            return []
        maps = []
        for d in self.maps_dir.iterdir():
            if d.is_dir() and (d / "map.json").exists():
                maps.append(d.name)
        return sorted(maps)

    def _discover_sprites_in(self, subdir: str) -> list[str]:
        target_dir = self.project_root / "assets" / "sprites" / subdir
        if not target_dir.exists():
            return []
        return sorted(
            str(p.relative_to(self.project_root)).replace("\\", "/")
            for p in target_dir.glob("*.png")
        )

    def _discover_npc_sprites(self) -> list[str]:
        return self._discover_sprites_in("npcs")

    def _discover_prop_sprites(self) -> list[str]:
        return self._discover_sprites_in("props")

    def reload_resources(self) -> None:
        self._prop_sprite_cache.clear()
        self.available_maps = self._discover_maps()
        self.available_npc_sprites = self._discover_npc_sprites()
        self.available_prop_sprites = self._discover_prop_sprites()

        if self.available_npc_sprites:
            self.selected_npc_sprite_idx = min(self.selected_npc_sprite_idx, len(self.available_npc_sprites) - 1)
        else:
            self.selected_npc_sprite_idx = 0

        if self.available_prop_sprites:
            self.selected_prop_sprite_idx = min(self.selected_prop_sprite_idx, len(self.available_prop_sprites) - 1)
        else:
            self.selected_prop_sprite_idx = 0

        if self.map_id not in self.available_maps and self.available_maps:
            self.map_id = self.available_maps[0]
        if self.map_id:
            self.load_map(self.map_id)

        self.set_status(
            f"Reloaded: {len(self.available_maps)} maps, "
            f"{len(self.available_npc_sprites)} NPCs, {len(self.available_prop_sprites)} props."
        )

    def _get_prop_sprite_surface(self, sprite_rel: str) -> pygame.Surface | None:
        if sprite_rel in self._prop_sprite_cache:
            return self._prop_sprite_cache[sprite_rel]
        full = self.project_root / sprite_rel
        if not full.exists():
            return None
        try:
            surf = pygame.image.load(str(full)).convert_alpha()
            self._prop_sprite_cache[sprite_rel] = surf
            return surf
        except pygame.error:
            return None

    def _get_prop_sprite_native_size(self, sprite_rel: str | None = None, mode: str | None = None) -> tuple[int, int]:
        if sprite_rel is None:
            active_mode = mode or self.current_mode
            if active_mode == MODE_NPC:
                if not self.available_npc_sprites:
                    return 64, 80
                sprite_rel = self.available_npc_sprites[self.selected_npc_sprite_idx]
            else:
                if not self.available_prop_sprites:
                    return 64, 80
                sprite_rel = self.available_prop_sprites[self.selected_prop_sprite_idx]
        surf = self._get_prop_sprite_surface(sprite_rel)
        if surf is not None:
            return surf.get_size()
        full = self.project_root / sprite_rel
        if full.exists():
            try:
                loaded = pygame.image.load(str(full))
                return loaded.get_size()
            except pygame.error:
                pass
        return 64, 80

    def _cycle_prop_sprite(self, delta: int) -> None:
        if self.current_mode == MODE_NPC:
            if not self.available_npc_sprites:
                self.set_status("No NPC sprites found in assets/sprites/npcs.")
                return
            self.selected_npc_sprite_idx = (self.selected_npc_sprite_idx + delta) % len(self.available_npc_sprites)
            name = Path(self.available_npc_sprites[self.selected_npc_sprite_idx]).stem
            self.set_status(f"Selected NPC Sprite: {name}")
            return

        if not self.available_prop_sprites:
            self.set_status("No prop sprites found in assets/sprites/props.")
            return
        self.selected_prop_sprite_idx = (self.selected_prop_sprite_idx + delta) % len(self.available_prop_sprites)
        name = Path(self.available_prop_sprites[self.selected_prop_sprite_idx]).stem
        self.set_status(f"Selected Prop Sprite: {name}")

    def load_map(self, map_id: str):
        self.map_id = map_id
        map_json_path = self.maps_dir / map_id / "map.json"
        if not map_json_path.exists():
            self.set_status(f"Error: map.json not found for '{map_id}'")
            return

        with open(map_json_path, encoding="utf-8") as f:
            self.map_data = json.load(f)

        # Ensure expected arrays exist
        self.map_data.setdefault("collisions", [])
        self.map_data.setdefault("triggers", [])
        self.map_data.setdefault("props", [])

        # Stitch or load background
        dims = self.map_data.get("dimensions", {"width": 1280, "height": 720})
        w, h = dims.get("width", 1280), dims.get("height", 720)
        self.bg_surface = pygame.Surface((w, h))
        self.bg_surface.fill((20, 24, 30))

        bg_info = self.map_data.get("background", {})
        bg_type = bg_info.get("type", "single_composite")

        bg_warning: str | None = None
        try:
            if bg_type == "single_composite":
                rel = bg_info.get("image", "")
                full = self.project_root / rel if rel else None
                if full is not None and full.exists():
                    loaded = pygame.image.load(str(full)).convert_alpha()
                    if loaded.get_size() != (w, h):
                        loaded = pygame.transform.smoothscale(loaded, (w, h))
                    self.bg_surface.blit(loaded, (0, 0))
                else:
                    bg_warning = f"Background image not found: '{rel}'"
            elif bg_type == "slices":
                for sl in bg_info.get("slices", []):
                    rel = sl.get("image", "")
                    full = self.project_root / rel if rel else None
                    sx, sy = sl.get("x", 0), sl.get("y", 0)
                    if full is not None and full.exists():
                        loaded = pygame.image.load(str(full)).convert_alpha()
                        # If w/h are omitted, use each source image's native dimensions.
                        sw = int(sl.get("w", loaded.get_width()))
                        sh = int(sl.get("h", loaded.get_height()))
                        if sw <= 0 or sh <= 0:
                            bg_warning = f"Invalid background slice dimensions: '{rel}'"
                            continue
                        if loaded.get_size() != (sw, sh):
                            loaded = pygame.transform.smoothscale(loaded, (sw, sh))
                        self.bg_surface.blit(loaded, (sx, sy))
                    else:
                        bg_warning = f"Background slice not found: '{rel}'"
        except Exception as e:
            bg_warning = f"Warning loading background: {e}"

        self.selected_item = None
        self.selected_category = None
        self.active_text_field = None
        self.active_text_val = ""
        if bg_warning:
            self.set_status(bg_warning)
        else:
            self.set_status(f"Loaded '{self.map_data.get('name', map_id)}' ({w}x{h} px)")

    def set_status(self, msg: str):
        self.status_message = msg
        self.status_timer = 240  # frames (~4 sec)

    def save_map(self):
        map_json_path = self.maps_dir / self.map_id / "map.json"
        bak_path = self.maps_dir / self.map_id / "map.json.bak"

        # Validate before making any backup or modifying the source JSON.
        errors, warnings = validate_map_data(self.map_data)
        if errors:
            details = errors[0]
            if len(errors) > 1:
                details += f" (+{len(errors) - 1} more)"
            self.set_status(f"Save blocked: {details}")
            return False

        # Backup current
        if map_json_path.exists():
            with open(map_json_path, encoding="utf-8") as f_in:
                with open(bak_path, "w", encoding="utf-8") as f_bak:
                    f_bak.write(f_in.read())

        # Write formatted json
        with open(map_json_path, "w", encoding="utf-8") as f_out:
            json.dump(self.map_data, f_out, indent=2)

        # Trigger overlay regeneration
        try:
            if __package__:
                from .generate_collision_overlay import render_map_debug_overlay
            else:
                from generate_collision_overlay import render_map_debug_overlay
            out_overlay = self.maps_dir / self.map_id / "collision_overlay.png"
            render_map_debug_overlay(map_json_path, out_overlay)
        except Exception as e:
            print("Note: overlay update:", e)

        status = "Saved successfully! Backup saved to map.json.bak."
        if warnings:
            status += f" Review {len(warnings)} out-of-bounds warning(s)."
        self.set_status(status)
        return True

    # ---------------- Coordinate Transformations ----------------
    def world_to_screen(self, wx: float, wy: float) -> tuple[int, int]:
        sx = int((wx * self.zoom) + self.camera_x)
        sy = int((wy * self.zoom) + self.camera_y)
        return sx, sy

    def screen_to_world(self, sx: int, sy: int) -> tuple[int, int]:
        wx = int((sx - self.camera_x) / self.zoom)
        wy = int((sy - self.camera_y) / self.zoom)
        return wx, wy

    def snap(self, val: int) -> int:
        step = self.snap_options[self.snap_idx]
        if step <= 0:
            return val
        return int(round(val / step) * step)

    # ---------------- Selection Helpers ----------------
    def get_element_rect(self, item: dict[str, Any], cat: str) -> pygame.Rect:
        x = item.get("x", 0)
        y = item.get("y", 0)
        w = item.get("w", item.get("width", 16))
        h = item.get("h", item.get("height", 16))
        return pygame.Rect(x, y, w, h)

    def find_item_at_world(self, wx: int, wy: int) -> tuple[dict[str, Any] | None, str | None]:
        # 1. Props first (smallest)
        for p in reversed(self.map_data.get("props", [])):
            r = self.get_element_rect(p, "props")
            if r.collidepoint(wx, wy):
                return p, "props"
        # 2. Triggers
        for t in reversed(self.map_data.get("triggers", [])):
            r = self.get_element_rect(t, "triggers")
            if r.collidepoint(wx, wy):
                return t, "triggers"
        # 3. Collisions
        for c in reversed(self.map_data.get("collisions", [])):
            r = self.get_element_rect(c, "collisions")
            if r.collidepoint(wx, wy):
                return c, "collisions"
        return None, None

    # ---------------- Event Handling ----------------
    def handle_events(self):
        sidebar_w = SIDEBAR_WIDTH
        canvas_w = self.screen_w - sidebar_w

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return

            elif event.type == pygame.VIDEORESIZE:
                self.screen_w = max(900, event.w)
                self.screen_h = max(600, event.h)
                self.screen = pygame.display.set_mode((self.screen_w, self.screen_h), pygame.RESIZABLE)
                canvas_w = self.screen_w - sidebar_w
                if self.map_dropdown_open:
                    self._scroll_map_dropdown(0)

            elif event.type == pygame.KEYDOWN:
                self._handle_keydown(event)

            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                if self.map_dropdown_open:
                    self._handle_map_dropdown_mouse_down(event, mx, my)
                    continue
                if mx < canvas_w:
                    self._handle_canvas_mouse_down(event, mx, my)
                else:
                    self._handle_sidebar_click(mx, my)

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1 and self.is_dragging_dropdown_scrollbar:
                    self.is_dragging_dropdown_scrollbar = False
                    continue
                self._handle_canvas_mouse_up(event)

            elif event.type == pygame.MOUSEMOTION:
                if self.is_dragging_dropdown_scrollbar:
                    self._set_dropdown_scroll_from_mouse_y(event.pos[1])
                    continue
                self._handle_mouse_motion(event)

            elif event.type == pygame.MOUSEWHEEL:
                mx, my = pygame.mouse.get_pos()
                if self.map_dropdown_open:
                    geom = self._get_map_dropdown_geometry()
                    if geom["panel_rect"].collidepoint(mx, my) or mx >= canvas_w:
                        self._scroll_map_dropdown(-event.y * 3)
                        continue
                if mx < canvas_w:
                    # Zoom centered around mouse
                    old_wx, old_wy = self.screen_to_world(mx, my)
                    if event.y > 0 and self.zoom_idx < len(self.zoom_levels) - 1:
                        self.zoom_idx += 1
                    elif event.y < 0 and self.zoom_idx > 0:
                        self.zoom_idx -= 1
                    self.zoom = self.zoom_levels[self.zoom_idx]
                    # Readjust camera to keep mouse over same world point
                    self.camera_x = mx - (old_wx * self.zoom)
                    self.camera_y = my - (old_wy * self.zoom)

    def _handle_keydown(self, event: pygame.event.Event):
        if self.map_dropdown_open:
            geom = self._get_map_dropdown_geometry()
            filtered = geom["filtered"]
            visible_count = geom["visible_count"]
            mods = pygame.key.get_mods()

            if event.key == pygame.K_ESCAPE:
                self._close_map_dropdown()
            elif event.key == pygame.K_UP:
                if filtered:
                    self.map_dropdown_highlight_idx = max(0, self.map_dropdown_highlight_idx - 1)
                    self._ensure_dropdown_highlight_visible()
            elif event.key == pygame.K_DOWN:
                if filtered:
                    self.map_dropdown_highlight_idx = min(len(filtered) - 1, self.map_dropdown_highlight_idx + 1)
                    self._ensure_dropdown_highlight_visible()
            elif event.key == pygame.K_PAGEUP:
                if filtered:
                    self.map_dropdown_highlight_idx = max(0, self.map_dropdown_highlight_idx - visible_count)
                    self._ensure_dropdown_highlight_visible()
            elif event.key == pygame.K_PAGEDOWN:
                if filtered:
                    self.map_dropdown_highlight_idx = min(len(filtered) - 1, self.map_dropdown_highlight_idx + visible_count)
                    self._ensure_dropdown_highlight_visible()
            elif event.key == pygame.K_HOME:
                if filtered:
                    self.map_dropdown_highlight_idx = 0
                    self._ensure_dropdown_highlight_visible()
            elif event.key == pygame.K_END:
                if filtered:
                    self.map_dropdown_highlight_idx = len(filtered) - 1
                    self._ensure_dropdown_highlight_visible()
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                if filtered:
                    idx = max(0, min(self.map_dropdown_highlight_idx, len(filtered) - 1))
                    self._select_map_from_dropdown(filtered[idx])
            elif event.key == pygame.K_BACKSPACE:
                self.map_dropdown_filter = self.map_dropdown_filter[:-1]
                self.map_dropdown_scroll = 0
                self.map_dropdown_highlight_idx = 0
            elif event.unicode and event.unicode.isprintable() and not (mods & (pygame.KMOD_CTRL | pygame.KMOD_ALT)):
                self.map_dropdown_filter += event.unicode
                self.map_dropdown_scroll = 0
                self.map_dropdown_highlight_idx = 0
            return

        # Text input handling
        if self.active_text_field is not None and self.selected_item is not None:
            if event.key == pygame.K_RETURN or event.key == pygame.K_ESCAPE:
                self._commit_text_field()
            elif event.key == pygame.K_BACKSPACE:
                self.active_text_val = self.active_text_val[:-1]
            else:
                if event.unicode and event.unicode.isprintable():
                    self.active_text_val += event.unicode
            return

        # Shortcuts
        ctrl = pygame.key.get_mods() & pygame.KMOD_CTRL
        if ctrl and event.key == pygame.K_s:
            self.save_map()
        elif event.key == pygame.K_1:
            self.current_mode = MODE_COLLISION
            self.set_status("Switched to [1] Collision Box mode.")
        elif event.key == pygame.K_2:
            self.current_mode = MODE_DIALOGUE
            self.set_status("Switched to [2] Dialogue Trigger mode.")
        elif event.key == pygame.K_3:
            self.current_mode = MODE_TRANSITION
            self.set_status("Switched to [3] Map Transition Trigger mode.")
        elif event.key == pygame.K_4:
            self.current_mode = MODE_LIGHT
            self.set_status("Switched to [4] Point Light Prop mode.")
        elif event.key == pygame.K_5:
            self.current_mode = MODE_NPC
            self.set_status("Switched to [5] NPC mode (assets/sprites/npcs). Click or drag; [ / ] to cycle.")
        elif event.key == pygame.K_6:
            self.current_mode = MODE_PROP
            self.set_status("Switched to [6] Prop mode (assets/sprites/props). Click or drag; [ / ] to cycle.")
        elif event.key == pygame.K_F5:
            self.reload_resources()
        elif event.key == pygame.K_LEFTBRACKET:
            self._cycle_prop_sprite(-1)
        elif event.key == pygame.K_RIGHTBRACKET:
            self._cycle_prop_sprite(1)
        elif event.key == pygame.K_g:
            self.snap_idx = (self.snap_idx + 1) % len(self.snap_options)
            self.set_status(f"Snap Grid: {self.snap_options[self.snap_idx]} px")
        elif event.key in (pygame.K_DELETE, pygame.K_BACKSPACE):
            self._delete_selected()
        elif event.key == pygame.K_ESCAPE:
            self.selected_item = None
            self.selected_category = None
            self.set_status("Deselected.")
        elif event.key == pygame.K_LEFT:
            self.camera_x += 40
        elif event.key == pygame.K_RIGHT:
            self.camera_x -= 40
        elif event.key == pygame.K_UP:
            self.camera_y += 40
        elif event.key == pygame.K_DOWN:
            self.camera_y -= 40

    def _handle_canvas_mouse_down(self, event: pygame.event.Event, mx: int, my: int):
        # Middle click or Alt/Space + Click -> Pan
        keys = pygame.key.get_pressed()
        if event.button == 2 or (event.button == 1 and keys[pygame.K_SPACE]):
            self.is_panning = True
            self.pan_start_mouse = (mx, my)
            self.pan_start_cam = (self.camera_x, self.camera_y)
            return

        if event.button == 1:
            wx, wy = self.screen_to_world(mx, my)

            # Check if clicking on resize handle of currently selected item
            if self.selected_item is not None:
                r = self.get_element_rect(self.selected_item, self.selected_category or "")
                handle_size = max(10, int(12 / self.zoom))
                handle_rect = pygame.Rect(r.right - handle_size, r.bottom - handle_size, handle_size * 2, handle_size * 2)
                if handle_rect.collidepoint(wx, wy):
                    self.is_resizing_selection = True
                    return

            # Check if selecting an existing item
            hit_item, hit_cat = self.find_item_at_world(wx, wy)
            if hit_item is not None:
                self.selected_item = hit_item
                self.selected_category = hit_cat
                self.is_moving_selection = True
                r = self.get_element_rect(hit_item, hit_cat or "")
                self.move_offset = (wx - r.x, wy - r.y)
                self.set_status(f"Selected {hit_cat}: '{hit_item.get('id', '')}'")
                return

            # Otherwise, start drawing a new rectangle
            self.selected_item = None
            self.selected_category = None
            self.is_drawing_rect = True
            snapped_wx = self.snap(wx)
            snapped_wy = self.snap(wy)
            self.drag_start_world = (snapped_wx, snapped_wy)
            self.current_drag_rect = (snapped_wx, snapped_wy, 0, 0)

    def _handle_canvas_mouse_up(self, event: pygame.event.Event):
        if event.button in (1, 2) and self.is_panning:
            self.is_panning = False

        if event.button == 1:
            if self.is_moving_selection:
                self.is_moving_selection = False

            if self.is_resizing_selection:
                self.is_resizing_selection = False

            if self.is_drawing_rect and self.drag_start_world and self.current_drag_rect:
                self.is_drawing_rect = False
                rx, ry, rw, rh = self.current_drag_rect
                # Require min 8x8 size (single click in MODE_NPC/MODE_PROP stamps native sprite size)
                if self.current_mode in (MODE_NPC, MODE_PROP) and (rw < 8 or rh < 8):
                    nat_w, nat_h = self._get_prop_sprite_native_size()
                    self._create_new_element(rx, ry, nat_w, nat_h)
                elif rw >= 8 and rh >= 8:
                    self._create_new_element(rx, ry, rw, rh)
                self.drag_start_world = None
                self.current_drag_rect = None

    def _handle_mouse_motion(self, event: pygame.event.Event):
        mx, my = event.pos
        if self.is_panning:
            dx = mx - self.pan_start_mouse[0]
            dy = my - self.pan_start_mouse[1]
            self.camera_x = self.pan_start_cam[0] + dx
            self.camera_y = self.pan_start_cam[1] + dy

        elif self.is_drawing_rect and self.drag_start_world:
            wx, wy = self.screen_to_world(mx, my)
            sx = min(self.drag_start_world[0], self.snap(wx))
            sy = min(self.drag_start_world[1], self.snap(wy))
            ex = max(self.drag_start_world[0], self.snap(wx))
            ey = max(self.drag_start_world[1], self.snap(wy))
            self.current_drag_rect = (sx, sy, max(8, ex - sx), max(8, ey - sy))

        elif self.is_moving_selection and self.selected_item is not None:
            wx, wy = self.screen_to_world(mx, my)
            new_x = self.snap(wx - self.move_offset[0])
            new_y = self.snap(wy - self.move_offset[1])
            self.selected_item["x"] = new_x
            self.selected_item["y"] = new_y

        elif self.is_resizing_selection and self.selected_item is not None:
            wx, wy = self.screen_to_world(mx, my)
            rx = self.selected_item.get("x", 0)
            ry = self.selected_item.get("y", 0)
            new_w = max(8, self.snap(wx - rx))
            new_h = max(8, self.snap(wy - ry))
            if "w" in self.selected_item:
                self.selected_item["w"] = new_w
                self.selected_item["h"] = new_h
            else:
                self.selected_item["width"] = new_w
                self.selected_item["height"] = new_h

    def _create_new_element(self, x: int, y: int, w: int, h: int):
        if self.current_mode == MODE_COLLISION:
            item = {"id": next_unique_id(self.map_data, "col"), "x": x, "y": y, "w": w, "h": h}
            self.map_data["collisions"].append(item)
            self.selected_item = item
            self.selected_category = "collisions"
            self.set_status(f"Created Collision '{item['id']}' ({w}x{h})")

        elif self.current_mode == MODE_DIALOGUE:
            item = {
                "id": next_unique_id(self.map_data, "dlg_trigger"),
                "trigger_type": "dialogue",
                "x": x,
                "y": y,
                "width": w,
                "height": h,
                "dialogue_id": "elder_tomas",
            }
            self.map_data["triggers"].append(item)
            self.selected_item = item
            self.selected_category = "triggers"
            self.set_status(f"Created Dialogue Trigger '{item['id']}'")

        elif self.current_mode == MODE_TRANSITION:
            item = {
                "id": next_unique_id(self.map_data, "trans_exit"),
                "trigger_type": "transition",
                "x": x,
                "y": y,
                "width": w,
                "height": h,
                "target_map_id": "briarwood_verge",
                "target_x": 320,
                "target_y": 64,
            }
            self.map_data["triggers"].append(item)
            self.selected_item = item
            self.selected_category = "triggers"
            self.set_status(f"Created Map Transition '{item['id']}'")

        elif self.current_mode == MODE_LIGHT:
            item = {
                "id": next_unique_id(self.map_data, "light_lamp"),
                "prop_type": "light_marker",
                "x": x,
                "y": y,
                "width": w,
                "height": h,
                "light": {
                    "radius": max(50, int((w + h) * 1.2)),
                    "color": [255, 210, 130],
                    "intensity": 1.0,
                    "flicker": True,
                },
            }
            self.map_data["props"].append(item)
            self.selected_item = item
            self.selected_category = "props"
            self.set_status(f"Created Light Source '{item['id']}'")

        elif self.current_mode == MODE_NPC:
            sprite_rel = (
                self.available_npc_sprites[self.selected_npc_sprite_idx]
                if self.available_npc_sprites
                else ""
            )
            item: dict[str, Any] = {
                "id": next_unique_id(self.map_data, "npc"),
                "prop_type": "npc",
                "x": x,
                "y": y,
                "width": w,
                "height": h,
                "solid_rect": [max(8, w // 4), max(0, h - 22), max(16, w // 2), 20],
            }
            if sprite_rel:
                item["sprite"] = sprite_rel
            self.map_data["props"].append(item)
            self.selected_item = item
            self.selected_category = "props"
            self.set_status(f"Created NPC '{item['id']}'")

        elif self.current_mode == MODE_PROP:
            sprite_rel = (
                self.available_prop_sprites[self.selected_prop_sprite_idx]
                if self.available_prop_sprites
                else ""
            )
            item = {
                "id": next_unique_id(self.map_data, "prop"),
                "prop_type": "prop",
                "x": x,
                "y": y,
                "width": w,
                "height": h,
                "solid_rect": [max(8, w // 4), max(0, h - 22), max(16, w // 2), 20],
            }
            if sprite_rel:
                item["sprite"] = sprite_rel
            self.map_data["props"].append(item)
            self.selected_item = item
            self.selected_category = "props"
            self.set_status(f"Created Prop '{item['id']}'")

    def _delete_selected(self):
        if not self.selected_item or not self.selected_category:
            return
        cat = self.selected_category
        if cat in self.map_data and self.selected_item in self.map_data[cat]:
            item_id = self.selected_item.get("id", "")
            self.map_data[cat].remove(self.selected_item)
            self.selected_item = None
            self.selected_category = None
            self.set_status(f"Deleted {cat} item '{item_id}'.")

    # ---------------- Sidebar Layout & Dropdown Helpers ----------------
    @staticmethod
    def _truncate_text(text: str, max_px: int, font: pygame.font.Font | None = None) -> str:
        active_font = font if font is not None else FONT_SMALL
        if max_px <= 0:
            return ""
        if active_font.size(text)[0] <= max_px:
            return text
        ellipsis = "..."
        if active_font.size(ellipsis)[0] > max_px:
            return ""
        trimmed = text
        while trimmed and active_font.size(trimmed + ellipsis)[0] > max_px:
            trimmed = trimmed[:-1]
        return trimmed + ellipsis

    def _get_sidebar_layout(self) -> dict[str, Any]:
        sidebar_x = self.screen_w - SIDEBAR_WIDTH
        save_rect = pygame.Rect(sidebar_x + 15, 12, 118, 32)
        reload_rect = pygame.Rect(sidebar_x + 139, 12, 82, 32)
        map_label_y = 52
        map_dropdown_rect = pygame.Rect(sidebar_x + 15, 70, 290, 28)

        mode_label_y = 110
        mode_defs = [
            (MODE_COLLISION, "[1] Collision Solid", COLOR_COLLISION_LINE),
            (MODE_DIALOGUE, "[2] Dialogue Trigger", COLOR_DIALOGUE_LINE),
            (MODE_TRANSITION, "[3] Map Transition", COLOR_TRANSITION_LINE),
            (MODE_LIGHT, "[4] Point Light Prop", COLOR_LIGHT_LINE),
            (MODE_NPC, "[5] NPC (npcs/)", COLOR_NPC_LINE),
            (MODE_PROP, "[6] Prop (props/)", COLOR_PROP_LINE),
        ]
        y = 128
        mode_rects = []
        for mode_key, mode_name, col in mode_defs:
            mode_rects.append((mode_key, mode_name, col, pygame.Rect(sidebar_x + 15, y, 290, 26)))
            y += 30

        prop_card_rect = None
        prop_prev_rect = None
        prop_next_rect = None
        prop_thumb_rect = None
        if self.current_mode in (MODE_NPC, MODE_PROP):
            prop_card_rect = pygame.Rect(sidebar_x + 15, y, 290, 56)
            prop_prev_rect = pygame.Rect(sidebar_x + 19, y + 12, 32, 32)
            prop_next_rect = pygame.Rect(sidebar_x + 269, y + 12, 32, 32)
            prop_thumb_rect = pygame.Rect(sidebar_x + 58, y + 4, 42, 48)
            y += 64

        snap_label_y = y + 8
        snap_y = snap_label_y + 18
        snap_rects = []
        snap_x = sidebar_x + 15
        for s_idx, s_val in enumerate(self.snap_options):
            snap_rects.append((s_idx, s_val, pygame.Rect(snap_x, snap_y, 60, 24)))
            snap_x += 68

        divider_y = snap_y + 38
        inspector_y = divider_y + 12

        field_rects = []
        delete_rect = None
        if self.selected_item is not None:
            fy = inspector_y + 24
            for f_name, f_val in self._get_editable_fields():
                row_rect = pygame.Rect(sidebar_x + 15, fy, 290, 24)
                input_rect = pygame.Rect(sidebar_x + 120, fy, 185, 24)
                field_rects.append((f_name, f_val, row_rect, input_rect))
                fy += 32
            delete_rect = pygame.Rect(sidebar_x + 15, fy + 8, 290, 28)

        return {
            "sidebar_x": sidebar_x,
            "save_rect": save_rect,
            "reload_rect": reload_rect,
            "map_label_y": map_label_y,
            "map_dropdown_rect": map_dropdown_rect,
            "mode_label_y": mode_label_y,
            "mode_rects": mode_rects,
            "prop_card_rect": prop_card_rect,
            "prop_prev_rect": prop_prev_rect,
            "prop_next_rect": prop_next_rect,
            "prop_thumb_rect": prop_thumb_rect,
            "snap_label_y": snap_label_y,
            "snap_rects": snap_rects,
            "divider_y": divider_y,
            "inspector_y": inspector_y,
            "field_rects": field_rects,
            "delete_rect": delete_rect,
        }

    def _get_filtered_maps(self) -> list[str]:
        query = self.map_dropdown_filter.strip().lower()
        if not query:
            return list(self.available_maps)
        return [m for m in self.available_maps if query in m.lower()]

    def _get_map_dropdown_geometry(self) -> dict[str, Any]:
        layout = self._get_sidebar_layout()
        trigger_rect: pygame.Rect = layout["map_dropdown_rect"]
        filtered = self._get_filtered_maps()

        panel_x = trigger_rect.x
        panel_y = trigger_rect.bottom + 2
        panel_w = trigger_rect.w
        max_panel_h = max(80, self.screen_h - panel_y - 12)
        max_visible_by_screen = max(1, (max_panel_h - MAP_DROPDOWN_SEARCH_H - 12) // MAP_DROPDOWN_ITEM_H)
        visible_count = min(MAP_DROPDOWN_MAX_VISIBLE, max_visible_by_screen, max(1, len(filtered)))

        list_h = visible_count * MAP_DROPDOWN_ITEM_H
        panel_h = MAP_DROPDOWN_SEARCH_H + 12 + list_h
        panel_rect = pygame.Rect(panel_x, panel_y, panel_w, panel_h)
        search_rect = pygame.Rect(panel_x + 6, panel_y + 6, panel_w - 12, MAP_DROPDOWN_SEARCH_H)

        needs_scrollbar = len(filtered) > visible_count
        list_w = panel_w - 12 - (MAP_DROPDOWN_SCROLLBAR_W + 4 if needs_scrollbar else 0)
        list_rect = pygame.Rect(panel_x + 6, search_rect.bottom + 4, list_w, list_h)

        max_scroll = max(0, len(filtered) - visible_count)
        scroll = max(0, min(self.map_dropdown_scroll, max_scroll))
        self.map_dropdown_scroll = scroll

        scrollbar_rect = None
        thumb_rect = None
        if needs_scrollbar and len(filtered) > 0:
            scrollbar_rect = pygame.Rect(list_rect.right + 4, list_rect.y, MAP_DROPDOWN_SCROLLBAR_W, list_h)
            thumb_h = max(20, int(list_h * (visible_count / len(filtered))))
            track_span = max(0, list_h - thumb_h)
            thumb_y = scrollbar_rect.y + (int(track_span * (scroll / max_scroll)) if max_scroll > 0 else 0)
            thumb_rect = pygame.Rect(scrollbar_rect.x + 1, thumb_y, MAP_DROPDOWN_SCROLLBAR_W - 2, thumb_h)

        item_rects: list[tuple[int, str, pygame.Rect]] = []
        for row_i, map_name in enumerate(filtered[scroll : scroll + visible_count]):
            abs_idx = scroll + row_i
            r = pygame.Rect(list_rect.x, list_rect.y + row_i * MAP_DROPDOWN_ITEM_H, list_rect.w, MAP_DROPDOWN_ITEM_H)
            item_rects.append((abs_idx, map_name, r))

        return {
            "trigger_rect": trigger_rect,
            "filtered": filtered,
            "visible_count": visible_count,
            "panel_rect": panel_rect,
            "search_rect": search_rect,
            "list_rect": list_rect,
            "needs_scrollbar": needs_scrollbar,
            "max_scroll": max_scroll,
            "scroll": scroll,
            "scrollbar_rect": scrollbar_rect,
            "thumb_rect": thumb_rect,
            "item_rects": item_rects,
        }

    def _open_map_dropdown(self) -> None:
        if self.active_text_field is not None:
            self._commit_text_field()
        self.map_dropdown_open = True
        self.map_dropdown_filter = ""
        self.is_dragging_dropdown_scrollbar = False
        filtered = self._get_filtered_maps()
        if self.map_id in filtered:
            self.map_dropdown_highlight_idx = filtered.index(self.map_id)
        else:
            self.map_dropdown_highlight_idx = 0
        geom = self._get_map_dropdown_geometry()
        half = geom["visible_count"] // 2
        self.map_dropdown_scroll = max(0, min(self.map_dropdown_highlight_idx - half, geom["max_scroll"]))

    def _close_map_dropdown(self) -> None:
        self.map_dropdown_open = False
        self.map_dropdown_filter = ""
        self.is_dragging_dropdown_scrollbar = False

    def _scroll_map_dropdown(self, delta: int) -> None:
        geom = self._get_map_dropdown_geometry()
        self.map_dropdown_scroll = max(0, min(self.map_dropdown_scroll + delta, geom["max_scroll"]))

    def _ensure_dropdown_highlight_visible(self) -> None:
        geom = self._get_map_dropdown_geometry()
        visible = geom["visible_count"]
        if self.map_dropdown_highlight_idx < self.map_dropdown_scroll:
            self.map_dropdown_scroll = self.map_dropdown_highlight_idx
        elif self.map_dropdown_highlight_idx >= self.map_dropdown_scroll + visible:
            self.map_dropdown_scroll = self.map_dropdown_highlight_idx - visible + 1
        self.map_dropdown_scroll = max(0, min(self.map_dropdown_scroll, geom["max_scroll"]))

    def _set_dropdown_scroll_from_mouse_y(self, my: int) -> None:
        geom = self._get_map_dropdown_geometry()
        scrollbar_rect = geom["scrollbar_rect"]
        max_scroll = geom["max_scroll"]
        if scrollbar_rect is None or max_scroll <= 0:
            self.map_dropdown_scroll = 0
            return
        ratio = (my - scrollbar_rect.y) / max(1, scrollbar_rect.h)
        ratio = max(0.0, min(1.0, ratio))
        self.map_dropdown_scroll = int(round(ratio * max_scroll))

    def _select_map_from_dropdown(self, map_id: str) -> None:
        self._close_map_dropdown()
        if map_id != self.map_id:
            self.load_map(map_id)

    # ---------------- Sidebar Interaction ----------------
    def _handle_map_dropdown_mouse_down(self, event: pygame.event.Event, mx: int, my: int) -> None:
        if event.button in (4, 5):
            return
        geom = self._get_map_dropdown_geometry()
        trigger_rect: pygame.Rect = geom["trigger_rect"]
        panel_rect: pygame.Rect = geom["panel_rect"]
        scrollbar_rect: pygame.Rect | None = geom["scrollbar_rect"]

        if trigger_rect.collidepoint(mx, my) and event.button == 1:
            self._close_map_dropdown()
            return

        if panel_rect.collidepoint(mx, my):
            if event.button == 1:
                if scrollbar_rect is not None and scrollbar_rect.collidepoint(mx, my):
                    self.is_dragging_dropdown_scrollbar = True
                    self._set_dropdown_scroll_from_mouse_y(my)
                    return
                for _, map_name, item_rect in geom["item_rects"]:
                    if item_rect.collidepoint(mx, my):
                        self._select_map_from_dropdown(map_name)
                        return
            return

        self._close_map_dropdown()

    def _handle_sidebar_click(self, mx: int, my: int):
        layout = self._get_sidebar_layout()

        # Save Button
        if layout["save_rect"].collidepoint(mx, my):
            self.save_map()
            return

        # Reload Resources Button
        if layout["reload_rect"].collidepoint(mx, my):
            self.reload_resources()
            return

        # Map Switcher Dropdown Trigger
        if layout["map_dropdown_rect"].collidepoint(mx, my):
            self._open_map_dropdown()
            return

        # Mode Selector Buttons
        for mode_key, mode_name, _, rect in layout["mode_rects"]:
            if rect.collidepoint(mx, my):
                self.current_mode = mode_key
                self.set_status(f"Switched mode to {mode_name}")
                return

        # Prop Sprite Picker (shown when MODE_NPC or MODE_PROP is active)
        if self.current_mode in (MODE_NPC, MODE_PROP):
            if layout["prop_prev_rect"] and layout["prop_prev_rect"].collidepoint(mx, my):
                self._cycle_prop_sprite(-1)
                return
            if layout["prop_next_rect"] and layout["prop_next_rect"].collidepoint(mx, my):
                self._cycle_prop_sprite(1)
                return

        # Snap toggles
        for s_idx, s_val, rect in layout["snap_rects"]:
            if rect.collidepoint(mx, my):
                label = "Free" if s_val == 0 else f"{s_val}px"
                self.snap_idx = s_idx
                self.set_status(f"Snap Grid: {label}")
                return

        # Property Field clicks (when an item is selected)
        if self.selected_item is not None:
            for f_name, f_val, row_rect, _ in layout["field_rects"]:
                if row_rect.collidepoint(mx, my):
                    self.active_text_field = f_name
                    self.active_text_val = str(f_val)
                    return

            # Delete button
            if layout["delete_rect"] and layout["delete_rect"].collidepoint(mx, my):
                self._delete_selected()

    def _get_editable_fields(self) -> list[tuple[str, Any]]:
        if not self.selected_item:
            return []
        item = self.selected_item
        res = [
            ("id", item.get("id", "")),
            ("x", item.get("x", 0)),
            ("y", item.get("y", 0)),
            ("width", item.get("w", item.get("width", 0))),
            ("height", item.get("h", item.get("height", 0))),
        ]
        if self.selected_category == "triggers":
            res.append(("dialogue_id", item.get("dialogue_id", "")))
            res.append(("target_map_id", item.get("target_map_id", "")))
            res.append(("target_x", item.get("target_x", 0)))
            res.append(("target_y", item.get("target_y", 0)))
        elif self.selected_category == "props" and "light" in item:
            light = item["light"]
            res.append(("light.radius", light.get("radius", 60)))
            res.append(("light.flicker", str(light.get("flicker", True))))
        elif self.selected_category == "props":
            res.append(("prop_type", item.get("prop_type", "npc")))
            res.append(("sprite", item.get("sprite", "")))
            res.append(("solid", str(bool(item.get("solid_rect")))))
        return res

    def _commit_text_field(self):
        if not self.selected_item or not self.active_text_field:
            self.active_text_field = None
            return

        f = self.active_text_field
        v = self.active_text_val.strip()

        try:
            if f in ("x", "y", "target_x", "target_y"):
                self.selected_item[f] = int(v)
            elif f == "width":
                if "w" in self.selected_item:
                    self.selected_item["w"] = int(v)
                else:
                    self.selected_item["width"] = int(v)
            elif f == "height":
                if "h" in self.selected_item:
                    self.selected_item["h"] = int(v)
                else:
                    self.selected_item["height"] = int(v)
            elif f == "light.radius":
                self.selected_item["light"]["radius"] = int(v)
            elif f == "light.flicker":
                self.selected_item["light"]["flicker"] = v.lower() in ("true", "1", "yes")
            elif f == "solid":
                if v.lower() in ("true", "1", "yes"):
                    w = int(self.selected_item.get("width", 64))
                    h = int(self.selected_item.get("height", 80))
                    self.selected_item["solid_rect"] = [max(8, w // 4), max(0, h - 22), max(16, w // 2), 20]
                else:
                    self.selected_item.pop("solid_rect", None)
            elif f == "sprite":
                self.selected_item[f] = v
                if v:
                    nat_w, nat_h = self._get_prop_sprite_native_size(v)
                    self.selected_item["width"] = nat_w
                    self.selected_item["height"] = nat_h
            else:
                self.selected_item[f] = v
            self.set_status(f"Updated {f} -> {v}")
        except Exception as e:
            self.set_status(f"Invalid input: {e}")

        self.active_text_field = None
        self.active_text_val = ""

    # ---------------- Rendering ----------------
    def render(self):
        sidebar_w = 320
        canvas_w = self.screen_w - sidebar_w
        canvas_h = self.screen_h

        # 1. Clear background
        self.screen.fill(COLOR_BG)

        # 2. Render Map Canvas
        canvas_rect = pygame.Rect(0, 0, canvas_w, canvas_h)
        self.screen.set_clip(canvas_rect)

        # Map Surface
        if self.bg_surface:
            scaled_w = int(self.bg_surface.get_width() * self.zoom)
            scaled_h = int(self.bg_surface.get_height() * self.zoom)
            # Simple zoom blit
            scaled_bg = pygame.transform.scale(self.bg_surface, (scaled_w, scaled_h))
            self.screen.blit(scaled_bg, (self.camera_x, self.camera_y))

            # Map outer boundary border
            pygame.draw.rect(
                self.screen,
                (200, 200, 200),
                (self.camera_x, self.camera_y, scaled_w, scaled_h),
                2,
            )

        # Draw Grid if snap active
        grid_step = self.snap_options[self.snap_idx]
        if grid_step > 0 and self.zoom >= 0.5:
            grid_surf = pygame.Surface((canvas_w, canvas_h), pygame.SRCALPHA)
            dims = self.map_data.get("dimensions", {"width": 1280, "height": 720})
            gw, gh = dims.get("width", 1280), dims.get("height", 720)
            for wx in range(0, gw + 1, grid_step):
                sx, sy = self.world_to_screen(wx, 0)
                _, ey = self.world_to_screen(wx, gh)
                pygame.draw.line(grid_surf, (255, 255, 255, 18), (sx, sy), (sx, ey), 1)
            for wy in range(0, gh + 1, grid_step):
                sx, sy = self.world_to_screen(0, wy)
                ex, _ = self.world_to_screen(gw, wy)
                pygame.draw.line(grid_surf, (255, 255, 255, 18), (sx, sy), (ex, sy), 1)
            self.screen.blit(grid_surf, (0, 0))

        # Render Zones (Collisions, Triggers, Props)
        overlay_surf = pygame.Surface((canvas_w, canvas_h), pygame.SRCALPHA)

        # Collisions
        for col in self.map_data.get("collisions", []):
            self._render_box(overlay_surf, col, "collisions", COLOR_COLLISION_FILL, COLOR_COLLISION_LINE)

        # Triggers
        for trig in self.map_data.get("triggers", []):
            ttype = trig.get("trigger_type", "dialogue")
            fill_c = COLOR_TRANSITION_FILL if ttype == "transition" else COLOR_DIALOGUE_FILL
            line_c = COLOR_TRANSITION_LINE if ttype == "transition" else COLOR_DIALOGUE_LINE
            self._render_box(overlay_surf, trig, "triggers", fill_c, line_c)

        # Props / Lights / NPCs
        for prop in self.map_data.get("props", []):
            is_light = "light" in prop
            p_fill = COLOR_LIGHT_FILL if is_light else COLOR_PROP_FILL
            p_line = COLOR_LIGHT_LINE if is_light else COLOR_PROP_LINE
            sprite_rel = prop.get("sprite")
            if sprite_rel:
                spr = self._get_prop_sprite_surface(sprite_rel)
                if spr is not None:
                    sx, sy = self.world_to_screen(prop.get("x", 0), prop.get("y", 0))
                    sw = max(1, int(prop.get("width", 64) * self.zoom))
                    sh = max(1, int(prop.get("height", 80) * self.zoom))
                    scaled = pygame.transform.smoothscale(spr, (sw, sh)) if spr.get_size() != (sw, sh) else spr
                    overlay_surf.blit(scaled, (sx, sy))
            self._render_box(overlay_surf, prop, "props", p_fill, p_line)
            if is_light:
                px = prop.get("x", 0) + prop.get("width", 16) / 2
                py = prop.get("y", 0) + prop.get("height", 16) / 2
                rad = prop["light"].get("radius", 60)
                spx, spy = self.world_to_screen(px, py)
                srad = int(rad * self.zoom)
                pygame.draw.circle(overlay_surf, (255, 240, 100, 70), (spx, spy), srad, 1)

        # Active Drag-to-Draw Box
        if self.is_drawing_rect and self.current_drag_rect:
            dx, dy, dw, dh = self.current_drag_rect
            sx, sy = self.world_to_screen(dx, dy)
            sw, sh = int(dw * self.zoom), int(dh * self.zoom)
            mode_colors = {
                MODE_COLLISION: COLOR_COLLISION_LINE,
                MODE_DIALOGUE: COLOR_DIALOGUE_LINE,
                MODE_TRANSITION: COLOR_TRANSITION_LINE,
                MODE_LIGHT: COLOR_LIGHT_LINE,
                MODE_NPC: COLOR_NPC_LINE,
                MODE_PROP: COLOR_PROP_LINE,
            }
            draw_color = mode_colors.get(self.current_mode, COLOR_LIGHT_LINE)
            pygame.draw.rect(overlay_surf, (*draw_color[:3], 90), (sx, sy, sw, sh))
            pygame.draw.rect(overlay_surf, draw_color, (sx, sy, sw, sh), 2)

        self.screen.blit(overlay_surf, (0, 0))
        self.screen.set_clip(None)

        # 3. Render Status Bar
        self._render_status_bar(canvas_w)

        # 4. Render Right Sidebar
        self._render_sidebar(sidebar_w, canvas_w)

        pygame.display.flip()

    def _render_box(self, surf: pygame.Surface, item: dict[str, Any], cat: str, fill_col: tuple, line_col: tuple):
        r = self.get_element_rect(item, cat)
        sx, sy = self.world_to_screen(r.x, r.y)
        sw, sh = int(r.w * self.zoom), int(r.h * self.zoom)

        is_selected = item is self.selected_item

        # Fill & Border
        pygame.draw.rect(surf, fill_col, (sx, sy, sw, sh))
        pygame.draw.rect(surf, (255, 255, 255, 255) if is_selected else line_col, (sx, sy, sw, sh), 3 if is_selected else 2)

        # Draw Label tag
        label = item.get("id", "")
        if self.zoom >= 0.5:
            txt_surf = FONT_SMALL.render(label, True, (255, 255, 255))
            badge_rect = pygame.Rect(sx + 2, sy + 2, txt_surf.get_width() + 6, txt_surf.get_height() + 2)
            pygame.draw.rect(surf, (15, 18, 24, 220), badge_rect)
            surf.blit(txt_surf, (sx + 5, sy + 3))

        # If selected, draw bottom-right corner resize handle
        if is_selected:
            handle_size = max(8, int(10 * self.zoom))
            hx = sx + sw - handle_size
            hy = sy + sh - handle_size
            pygame.draw.rect(surf, (255, 255, 255), (hx, hy, handle_size, handle_size))
            pygame.draw.rect(surf, (20, 20, 20), (hx, hy, handle_size, handle_size), 1)

    def _render_status_bar(self, canvas_w: int):
        bar_h = 32
        bar_y = self.screen_h - bar_h
        pygame.draw.rect(self.screen, (15, 17, 22), (0, bar_y, canvas_w, bar_h))
        pygame.draw.line(self.screen, COLOR_PANEL_BORDER, (0, bar_y), (canvas_w, bar_y), 1)

        # Message
        msg_col = COLOR_TEXT_ACCENT if self.status_timer > 0 else COLOR_TEXT_DIM
        msg_surf = FONT_SMALL.render(self.status_message, True, msg_col)
        self.screen.blit(msg_surf, (12, bar_y + 8))

        if self.status_timer > 0:
            self.status_timer -= 1

        # Mouse coords
        mx, my = pygame.mouse.get_pos()
        if mx < canvas_w:
            wx, wy = self.screen_to_world(mx, my)
            coord_str = f"World: ({wx}, {wy}) | Zoom: {int(self.zoom * 100)}%"
            coord_surf = FONT_SMALL.render(coord_str, True, COLOR_TEXT_DIM)
            self.screen.blit(coord_surf, (canvas_w - coord_surf.get_width() - 15, bar_y + 8))

    def _render_sidebar(self, sidebar_w: int, canvas_w: int):
        layout = self._get_sidebar_layout()
        sx = layout["sidebar_x"]
        sy = 0
        pygame.draw.rect(self.screen, COLOR_PANEL, (sx, sy, sidebar_w, self.screen_h))
        pygame.draw.line(self.screen, COLOR_PANEL_BORDER, (sx, sy), (sx, self.screen_h), 2)

        # Top Header / Save & Reload Buttons
        save_btn_rect = layout["save_rect"]
        pygame.draw.rect(self.screen, (40, 140, 80), save_btn_rect, border_radius=4)
        pygame.draw.rect(self.screen, (70, 210, 120), save_btn_rect, 1, border_radius=4)
        save_lbl = FONT_MED.render("Save (Ctrl+S)", True, (255, 255, 255))
        self.screen.blit(save_lbl, (save_btn_rect.x + 12, save_btn_rect.y + 7))

        reload_btn_rect = layout["reload_rect"]
        pygame.draw.rect(self.screen, (48, 86, 140), reload_btn_rect, border_radius=4)
        pygame.draw.rect(self.screen, (90, 150, 230), reload_btn_rect, 1, border_radius=4)
        reload_lbl = FONT_MED.render("Reload", True, (255, 255, 255))
        self.screen.blit(reload_lbl, (reload_btn_rect.x + 16, reload_btn_rect.y + 7))

        title = FONT_TITLE.render("Editor", True, COLOR_TEXT_ACCENT)
        self.screen.blit(title, (sx + 230, 16))

        # Map Selector Dropdown Trigger
        lbl = FONT_SMALL.render(f"ACTIVE MAP ({len(self.available_maps)}):", True, COLOR_TEXT_DIM)
        self.screen.blit(lbl, (sx + 15, layout["map_label_y"]))

        dd_rect: pygame.Rect = layout["map_dropdown_rect"]
        mx, my = pygame.mouse.get_pos()
        dd_hovered = dd_rect.collidepoint(mx, my)
        dd_bg = (52, 62, 82) if self.map_dropdown_open else ((46, 52, 66) if dd_hovered else (40, 44, 55))
        dd_border = (90, 150, 240) if self.map_dropdown_open else ((110, 125, 155) if dd_hovered else (65, 72, 90))
        pygame.draw.rect(self.screen, dd_bg, dd_rect, border_radius=4)
        pygame.draw.rect(self.screen, dd_border, dd_rect, 1, border_radius=4)

        active_label = self.map_id if self.map_id else "(no maps)"
        active_label = self._truncate_text(active_label, dd_rect.w - 30, FONT_SMALL)
        dd_txt = FONT_SMALL.render(active_label, True, (255, 255, 255))
        self.screen.blit(dd_txt, (dd_rect.x + 8, dd_rect.y + 7))

        # Vector chevron (up when open, down when closed)
        cx = dd_rect.right - 14
        cy = dd_rect.centery
        if self.map_dropdown_open:
            pts = [(cx - 4, cy + 2), (cx + 4, cy + 2), (cx, cy - 3)]
        else:
            pts = [(cx - 4, cy - 2), (cx + 4, cy - 2), (cx, cy + 3)]
        pygame.draw.polygon(self.screen, COLOR_TEXT, pts)

        # Tool Mode Selector
        lbl = FONT_SMALL.render("DRAW TOOL / MODE:", True, COLOR_TEXT_DIM)
        self.screen.blit(lbl, (sx + 15, layout["mode_label_y"]))
        for mode_key, mode_name, col, r in layout["mode_rects"]:
            is_active = self.current_mode == mode_key
            pygame.draw.rect(self.screen, (45, 50, 65) if is_active else (35, 38, 48), r, border_radius=4)
            pygame.draw.rect(self.screen, col if is_active else (60, 65, 80), r, 2 if is_active else 1, border_radius=4)
            t = FONT_SMALL.render(mode_name, True, col if is_active else COLOR_TEXT)
            self.screen.blit(t, (r.x + 10, r.y + 5))

        if self.current_mode in (MODE_NPC, MODE_PROP) and layout["prop_card_rect"] is not None:
            is_npc_mode = self.current_mode == MODE_NPC
            active_sprites = self.available_npc_sprites if is_npc_mode else self.available_prop_sprites
            active_idx = self.selected_npc_sprite_idx if is_npc_mode else self.selected_prop_sprite_idx
            accent_col = COLOR_NPC_LINE if is_npc_mode else COLOR_PROP_LINE

            card_r = layout["prop_card_rect"]
            pygame.draw.rect(self.screen, (26, 28, 36), card_r, border_radius=4)
            pygame.draw.rect(self.screen, (65, 55, 85), card_r, 1, border_radius=4)

            prev_r = layout["prop_prev_rect"]
            next_r = layout["prop_next_rect"]
            for r_btn, txt_btn in ((prev_r, "<"), (next_r, ">")):
                pygame.draw.rect(self.screen, (45, 50, 65), r_btn, border_radius=3)
                pygame.draw.rect(self.screen, accent_col, r_btn, 1, border_radius=3)
                t_btn = FONT_SMALL.render(txt_btn, True, COLOR_TEXT)
                self.screen.blit(t_btn, (r_btn.x + 12, r_btn.y + 8))

            thumb_r = layout["prop_thumb_rect"]
            pygame.draw.rect(self.screen, (18, 20, 26), thumb_r, border_radius=3)
            pygame.draw.rect(self.screen, (75, 80, 95), thumb_r, 1, border_radius=3)

            if active_sprites:
                spr_rel = active_sprites[active_idx]
                spr_name = Path(spr_rel).stem
                spr_surf = self._get_prop_sprite_surface(spr_rel)
                if spr_surf is not None:
                    sw, sh = spr_surf.get_size()
                    scale = min(38 / max(1, sw), 44 / max(1, sh))
                    tw, th = max(1, int(sw * scale)), max(1, int(sh * scale))
                    scaled = pygame.transform.smoothscale(spr_surf, (tw, th))
                    self.screen.blit(scaled, (thumb_r.x + (42 - tw) // 2, thumb_r.y + (48 - th) // 2))
                count_str = f"{active_idx + 1}/{len(active_sprites)} ({spr_surf.get_width()}x{spr_surf.get_height()})" if spr_surf else ""
            else:
                spr_name = "(none)"
                count_str = "0/0"

            if len(spr_name) > 20:
                spr_name = spr_name[:18] + ".."
            t_name = FONT_SMALL.render(spr_name, True, accent_col)
            t_cnt = FONT_SMALL.render(count_str, True, COLOR_TEXT_DIM)
            self.screen.blit(t_name, (sx + 108, card_r.y + 10))
            self.screen.blit(t_cnt, (sx + 108, card_r.y + 28))

        # Snap to grid selector
        lbl = FONT_SMALL.render("GRID SNAP (G):", True, COLOR_TEXT_DIM)
        self.screen.blit(lbl, (sx + 15, layout["snap_label_y"]))
        for s_idx, s_val, btn in layout["snap_rects"]:
            is_sel = s_idx == self.snap_idx
            pygame.draw.rect(self.screen, (60, 80, 110) if is_sel else (40, 44, 55), btn, border_radius=3)
            t = FONT_SMALL.render("Free" if s_val == 0 else f"{s_val}px", True, (255, 255, 255) if is_sel else COLOR_TEXT_DIM)
            self.screen.blit(t, (btn.x + 12, btn.y + 4))

        # Divider
        pygame.draw.line(self.screen, COLOR_PANEL_BORDER, (sx + 15, layout["divider_y"]), (sx + sidebar_w - 15, layout["divider_y"]), 1)

        # Selection Inspector
        ins_y = layout["inspector_y"]
        if self.selected_item is not None:
            cat_name = self.selected_category or "element"
            hdr = FONT_MED.render(f"Inspector: {cat_name.capitalize()}", True, COLOR_TEXT_ACCENT)
            self.screen.blit(hdr, (sx + 15, ins_y))

            for f_name, f_val, row_rect, input_box in layout["field_rects"]:
                is_editing = self.active_text_field == f_name
                lbl = FONT_SMALL.render(f"{f_name}:", True, COLOR_TEXT_DIM)
                self.screen.blit(lbl, (sx + 15, row_rect.y + 4))

                pygame.draw.rect(self.screen, (20, 22, 28) if is_editing else (28, 30, 38), input_box, border_radius=3)
                pygame.draw.rect(self.screen, COLOR_TEXT_ACCENT if is_editing else (60, 65, 80), input_box, 1, border_radius=3)

                val_str = self.active_text_val if is_editing else str(f_val)
                val_str = self._truncate_text(val_str, input_box.w - 12, FONT_SMALL)
                txt = FONT_SMALL.render(val_str, True, (255, 255, 255) if is_editing else COLOR_TEXT)
                self.screen.blit(txt, (input_box.x + 6, input_box.y + 4))

            # Delete button
            del_btn = layout["delete_rect"]
            if del_btn is not None:
                pygame.draw.rect(self.screen, (160, 40, 40), del_btn, border_radius=4)
                pygame.draw.rect(self.screen, (220, 70, 70), del_btn, 1, border_radius=4)
                del_lbl = FONT_MED.render("Delete Selected (Del)", True, (255, 255, 255))
                self.screen.blit(del_lbl, (del_btn.x + 65, del_btn.y + 5))
        else:
            txt1 = FONT_SMALL.render("No element selected.", True, COLOR_TEXT_DIM)
            txt2 = FONT_SMALL.render("Click an existing box to inspect,", True, COLOR_TEXT_DIM)
            txt3 = FONT_SMALL.render("or drag on the map to create one.", True, COLOR_TEXT_DIM)
            self.screen.blit(txt1, (sx + 15, ins_y))
            self.screen.blit(txt2, (sx + 15, ins_y + 18))
            self.screen.blit(txt3, (sx + 15, ins_y + 36))

        if self.map_dropdown_open:
            self._render_map_dropdown_overlay()

    def _render_map_dropdown_overlay(self) -> None:
        geom = self._get_map_dropdown_geometry()
        panel_rect: pygame.Rect = geom["panel_rect"]
        search_rect: pygame.Rect = geom["search_rect"]
        filtered: list[str] = geom["filtered"]
        scrollbar_rect: pygame.Rect | None = geom["scrollbar_rect"]
        thumb_rect: pygame.Rect | None = geom["thumb_rect"]

        # Subtle drop shadow
        shadow_rect = panel_rect.move(2, 4)
        shadow_surf = pygame.Surface((shadow_rect.w, shadow_rect.h), pygame.SRCALPHA)
        pygame.draw.rect(shadow_surf, (0, 0, 0, 120), shadow_surf.get_rect(), border_radius=5)
        self.screen.blit(shadow_surf, shadow_rect.topleft)

        # Panel background & border
        pygame.draw.rect(self.screen, (22, 25, 34), panel_rect, border_radius=4)
        pygame.draw.rect(self.screen, (90, 150, 240), panel_rect, 1, border_radius=4)

        # Filter / Search input box
        pygame.draw.rect(self.screen, (15, 17, 24), search_rect, border_radius=3)
        pygame.draw.rect(self.screen, (70, 80, 105), search_rect, 1, border_radius=3)
        if self.map_dropdown_filter:
            filter_str = self._truncate_text(f"{self.map_dropdown_filter}|", search_rect.w - 12, FONT_SMALL)
            f_surf = FONT_SMALL.render(filter_str, True, (255, 255, 255))
        else:
            f_surf = FONT_SMALL.render("Type to filter...", True, COLOR_TEXT_DIM)
        self.screen.blit(f_surf, (search_rect.x + 6, search_rect.y + 6))

        # Map items
        mx, my = pygame.mouse.get_pos()
        if not filtered:
            empty_surf = FONT_SMALL.render("No matching maps", True, COLOR_TEXT_DIM)
            self.screen.blit(empty_surf, (geom["list_rect"].x + 8, geom["list_rect"].y + 5))
        else:
            for abs_idx, map_name, item_rect in geom["item_rects"]:
                is_cur = map_name == self.map_id
                is_hl = abs_idx == self.map_dropdown_highlight_idx
                is_hover = item_rect.collidepoint(mx, my)

                if is_cur:
                    row_bg = (50, 75, 115)
                elif is_hover or is_hl:
                    row_bg = (44, 52, 70)
                else:
                    row_bg = None

                if row_bg is not None:
                    pygame.draw.rect(self.screen, row_bg, item_rect, border_radius=3)
                if is_hl and not is_cur:
                    pygame.draw.rect(self.screen, (90, 130, 190), item_rect, 1, border_radius=3)

                label = self._truncate_text(map_name, item_rect.w - 16, FONT_SMALL)
                txt_col = (255, 255, 255) if (is_cur or is_hover or is_hl) else COLOR_TEXT
                t_surf = FONT_SMALL.render(label, True, txt_col)
                self.screen.blit(t_surf, (item_rect.x + 8, item_rect.y + 5))

        # Scrollbar
        if scrollbar_rect is not None and thumb_rect is not None:
            pygame.draw.rect(self.screen, (16, 18, 25), scrollbar_rect, border_radius=3)
            pygame.draw.rect(self.screen, (90, 120, 170), thumb_rect, border_radius=3)

    def run(self):
        while self.running:
            self.handle_events()
            self.render()
            self.clock.tick(60)
        pygame.quit()


def main():
    parser = argparse.ArgumentParser(description="The Rise of Aethelgard - Visual Map Editor")
    parser.add_argument("map_id", nargs="?", default="oakhaven_village", help="Initial map ID to edit")
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parent.parent.parent
    editor = VisualMapEditor(project_root, args.map_id)
    editor.run()


if __name__ == "__main__":
    main()
