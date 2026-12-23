"""Exploration view managing 2D world movement, collision, camera, and map transitions."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

import pygame

from src.core.events import QuestCompletedEvent, QuestUpdatedEvent
from src.core.fsm import GameMode
from src.data.enemies import generate_encounter_for_map
from src.data.story.act_intros import get_act_intro_by_id, get_unseen_act_intro_for_quest
from src.frontends.pygame_ce.camera import Camera
from src.frontends.pygame_ce.hd2d_renderer import HD2DRenderer
from src.frontends.pygame_ce.input_handler import (
    GamepadManager,
    get_mouse_wheel_delta,
    is_ui_button_hovered,
    is_ui_button_pressed,
)
from src.frontends.pygame_ce.music_engine import DynamicMusicEngine, resolve_music_context
from src.frontends.pygame_ce.ui_manager import (
    GameUIManager,
    set_fitted_text,
    truncate_text_to_width,
)
from src.frontends.pygame_ce.views.act_intro_overlay import ActIntroOverlay
from src.systems.combat.round_combat import RoundCombat
from src.systems.exploration.encounter_system import EncounterSystem
from src.systems.exploration.fast_travel import (
    FastTravelHub,
    classify_minimap_marker,
    get_unlocked_hubs,
)
from src.systems.exploration.map_data import Tilemap, load_map

if TYPE_CHECKING:
    from pygame_gui.elements import UIButton, UILabel, UIPanel

    from src.core.session import GameSession


class ExplorationView:
    """Exploration screen with camera tracking, smooth collision, and HD pygame-gui HUD."""

    def __init__(
        self,
        session: GameSession,
        music_engine: DynamicMusicEngine | None = None,
        view_width: int = 640,
        view_height: int = 360,
        ui_manager: GameUIManager | None = None,
        gamepad: GamepadManager | None = None,
    ) -> None:
        self.session = session
        self.music_engine = music_engine
        self.view_width = view_width
        self.view_height = view_height
        self.ui_manager = ui_manager or GameUIManager()
        self.gamepad = gamepad

        self.camera = Camera(view_width=view_width, view_height=view_height)
        self.renderer = HD2DRenderer(view_width=view_width, view_height=view_height)
        self.encounter_system = EncounterSystem(seed=session.seed)

        self.current_map: Tilemap = load_map(session.map_id)
        self.player_x: float = float(session.player_x * self.current_map.tile_size + 16)
        self.player_y: float = float(session.player_y * self.current_map.tile_size + 16)
        self.player_speed: float = 120.0  # Pixels per second
        self.is_moving: bool = False
        self.walk_animation_time: float = 0.0
        self.facing: str = "down"
        self.time_sec: float = 0.0
        self.transition_cooldown: float = 0.0

        # Collision bounding box around feet (width 16, height 10)
        self.col_w = 16.0
        self.col_h = 10.0

        # HUD widgets
        self._area_panel: UIPanel | None = None
        self._area_label: UILabel | None = None
        self._bottom_panel: UIPanel | None = None
        self._gold_label: UILabel | None = None
        self._controls_label: UILabel | None = None
        self._quest_panel: UIPanel | None = None
        self._quest_title_label: UILabel | None = None
        self._quest_step_label: UILabel | None = None
        self._toast_panel: UIPanel | None = None
        self._toast_label: UILabel | None = None
        self._toast_timer: float = 0.0
        self._toast_text: str = ""
        self._recap_overlay: tuple[str, str] | None = None
        self._recap_timer: float = 0.0

        # Minimap & Fast Travel state
        self.show_minimap: bool = True
        self.fast_travel_open: bool = False
        self.fast_travel_index: int = 0
        self._fast_travel_panel: UIPanel | None = None
        self._fast_travel_buttons: list[UIButton] = []
        self._fast_travel_hubs: list[FastTravelHub] = []

        # Mouse navigation & quick-action buttons
        self._mouse_target: tuple[float, float] | None = None
        self._mouse_interact_trigger_id: str | None = None
        self._mouse_ring_timer: float = 0.0
        self._minimap_rect: pygame.Rect | None = None
        self._danger_pill_rect: pygame.Rect | None = None
        self._recap_rect: pygame.Rect | None = None
        self._btn_travel: UIButton | None = None
        self._btn_map: UIButton | None = None
        self._btn_menu: UIButton | None = None
        self.act_intro_overlay = ActIntroOverlay(
            music_engine=self.music_engine,
            restore_context_resolver=lambda: resolve_music_context(
                GameMode.EXPLORATION, map_id=self.current_map.id
            ),
        )

        self.session.event_bus.subscribe(QuestUpdatedEvent, self._on_quest_updated)
        self.session.event_bus.subscribe(QuestCompletedEvent, self._on_quest_completed)

    def _on_quest_updated(self, event: QuestUpdatedEvent) -> None:
        prefix = "New Quest" if event.is_new else "Quest Updated"
        self._toast_text = f"{prefix}: {event.quest_title}"
        self._toast_timer = 3.5

    def _on_quest_completed(self, event: QuestCompletedEvent) -> None:
        suffix = f" ({event.reward_summary})" if event.reward_summary else ""
        self._toast_text = f"Quest Completed: {event.quest_title}!{suffix}"
        self._toast_timer = 4.5
        intro = get_unseen_act_intro_for_quest(event.quest_id, self.session.party.quest_flags)
        if intro is not None:
            self.session.pending_act_intro_id = intro.id

    def _build_hud(self) -> None:
        from pygame_gui.core import ObjectID
        from pygame_gui.elements import UIButton, UILabel, UIPanel, UITextBox

        self.on_exit()
        mgr = self.ui_manager.manager
        r = self.ui_manager.rect

        # 1. Top-Left Area Banner
        self._area_panel = UIPanel(
            relative_rect=r(20, 18, 320, 52),
            starting_height=1,
            manager=mgr,
            object_id=ObjectID(class_id="@rpg_panel_gold"),
        )
        self._area_label = UILabel(
            relative_rect=r(12, 8, 296, 36),
            text="",
            manager=mgr,
            container=self._area_panel,
            object_id=ObjectID(class_id="@area_banner"),
        )

        # 2. Active Quest Tracker (below Area Banner)
        self._quest_panel = UIPanel(
            relative_rect=r(20, 76, 400, 84),
            starting_height=1,
            manager=mgr,
            object_id=ObjectID(class_id="@rpg_panel"),
        )
        self._quest_title_label = UILabel(
            relative_rect=r(12, 6, 376, 28),
            text="",
            manager=mgr,
            container=self._quest_panel,
            object_id=ObjectID(class_id="@sub_header_label"),
        )
        self._quest_step_label = UITextBox(
            html_text="",
            relative_rect=r(12, 34, 376, 44),
            manager=mgr,
            container=self._quest_panel,
            object_id=ObjectID(class_id="@rpg_textbox_clean"),
        )

        # 4. Top-Center Quest Notification Toast
        self._toast_panel = UIPanel(
            relative_rect=r(356, 18, 696, 48),
            starting_height=3,
            manager=mgr,
            object_id=ObjectID(class_id="@rpg_panel_gold"),
        )
        self._toast_label = UILabel(
            relative_rect=r(12, 8, 672, 32),
            text="",
            manager=mgr,
            container=self._toast_panel,
            object_id=ObjectID(class_id="@sub_header_label"),
        )
        if self._toast_timer <= 0.0:
            self._toast_panel.hide()

        # 5. Bottom Bar: Gold & Controls
        self._bottom_panel = UIPanel(
            relative_rect=r(20, 658, 1240, 44),
            starting_height=1,
            manager=mgr,
            object_id=ObjectID(class_id="@rpg_panel"),
        )
        self._gold_label = UILabel(
            relative_rect=r(14, 7, 168, 28),
            text="",
            manager=mgr,
            container=self._bottom_panel,
            object_id=ObjectID(class_id="@sub_header_label"),
        )
        self._controls_label = UILabel(
            relative_rect=r(186, 7, 676, 28),
            text="[WASD / Click / Stick] Move   [Space / A] Interact   [Shift] Dash",
            manager=mgr,
            container=self._bottom_panel,
            object_id=ObjectID(class_id="@footer_label"),
        )
        from src.core.i18n import t_or

        self._btn_travel = UIButton(
            relative_rect=r(872, 6, 112, 32),
            text=t_or("exploration.travel", "Travel [T]"),
            manager=mgr,
            container=self._bottom_panel,
            object_id=ObjectID(class_id="@hud_btn"),
        )
        self._btn_map = UIButton(
            relative_rect=r(992, 6, 112, 32),
            text=t_or("exploration.map", "Map [Tab]"),
            manager=mgr,
            container=self._bottom_panel,
            object_id=ObjectID(class_id="@hud_btn"),
        )
        self._btn_menu = UIButton(
            relative_rect=r(1112, 6, 114, 32),
            text=t_or("exploration.menu", "Menu [ESC]"),
            manager=mgr,
            container=self._bottom_panel,
            object_id=ObjectID(class_id="@hud_btn"),
        )
        self._sync_hud()

    def _sync_hud(self) -> None:
        if self._area_label is not None:
            set_fitted_text(self._area_label, self.current_map.name)

        if self._gold_label is not None:
            self._gold_label.set_text(f"Gold: {self.session.party.gold} G")

        if self._quest_panel is not None and self._quest_title_label is not None and self._quest_step_label is not None:
            tracked = self.session.quest_manager.get_tracked_quest()
            if tracked is None:
                self._quest_panel.hide()
            else:
                defn, prog, step = tracked
                tag = "MAIN" if defn.category.name == "MAIN" else "SIDE"
                set_fitted_text(self._quest_title_label, f"[{tag}] {defn.title}")
                step_txt = self.session.quest_manager.format_step_label(prog, step)
                if getattr(self, "_last_quest_step_txt", None) != step_txt:
                    self._last_quest_step_txt = step_txt
                    self._quest_step_label.set_text(f"<font color='#C8CEDE'>{step_txt}</font>")
                self._quest_panel.show()

        if self._controls_label is not None:
            from src.frontends.pygame_ce.input_handler import InputDeviceType
            from src.systems.dialogue.banter_manager import BanterManager

            if self.gamepad is not None and self.gamepad.active_device != InputDeviceType.KEYBOARD:
                p_int = self.gamepad.get_prompt("interact")
                p_trv = self.gamepad.get_prompt("fast_travel")
                p_mnu = self.gamepad.get_prompt("menu")
                base_ctrl = f"[Stick] Move   {p_int} Interact   {p_trv} Travel   {p_mnu} Menu"
            else:
                base_ctrl = "[WASD / Click / Stick] Move   [Space / A] Interact   [Shift] Dash"
            banter = BanterManager.get_next_banter(self.session)
            ctrl_txt = f"{base_ctrl}   [B] Banter" if banter is not None else base_ctrl
            if getattr(self, "_last_controls_txt", None) != ctrl_txt:
                self._last_controls_txt = ctrl_txt
                self._controls_label.set_text(ctrl_txt)

        if self._toast_panel is not None and self._toast_label is not None:
            if self._toast_timer > 0.0 and self._toast_text:
                set_fitted_text(self._toast_label, self._toast_text)
                self._toast_panel.show()
            else:
                self._toast_panel.hide()

        if self.act_intro_overlay.active:
            for panel in (
                self._area_panel,
                self._bottom_panel,
                self._quest_panel,
                self._toast_panel,
            ):
                if panel is not None:
                    panel.hide()
        else:
            for panel in (self._area_panel, self._bottom_panel):
                if panel is not None:
                    panel.show()

    def _consume_pending_act_intro(self) -> bool:
        """Start any queued Act introduction parchment if unseen; returns True if started."""
        if self.act_intro_overlay.active:
            return False
        pending_id = getattr(self.session, "pending_act_intro_id", None)
        if not pending_id:
            return False
        self.session.pending_act_intro_id = None
        intro = get_act_intro_by_id(pending_id)
        if intro is None or self.session.party.quest_flags.get(intro.seen_flag):
            return False
        self.session.party.quest_flags[intro.seen_flag] = True
        self.act_intro_overlay.start(intro)
        self._sync_hud()
        return True

    def on_enter(self) -> None:
        pending = getattr(self.session, "pending_map_transition", None)
        if pending is not None:
            self.session.pending_map_transition = None
            map_id, spawn_x, spawn_y = pending
            self.switch_map(map_id, spawn_x, spawn_y)
            self.transition_cooldown = 0.8
        elif (
            self.current_map.id != self.session.map_id
            or getattr(self.session, "_needs_exploration_sync", False)
        ):
            self.session._needs_exploration_sync = False
            target_map = load_map(self.session.map_id)
            px = (
                self.session.player_pixel_x
                if self.session.player_pixel_x is not None
                else float(self.session.player_x * target_map.tile_size + 16)
            )
            py = (
                self.session.player_pixel_y
                if self.session.player_pixel_y is not None
                else float(self.session.player_y * target_map.tile_size + 16)
            )
            self.switch_map(self.session.map_id, px, py)
            self.transition_cooldown = 0.8
        self._sync_map_music()
        self._consume_pending_act_intro()
        if not self.act_intro_overlay.active:
            pending_recap = getattr(self.session, "pending_load_recap", None)
            if isinstance(pending_recap, tuple) and len(pending_recap) == 2:
                self._recap_overlay = (str(pending_recap[0]), str(pending_recap[1]))
                self._recap_timer = 6.0
                self.session.pending_load_recap = None
        self._build_hud()
        if getattr(self.session, "pending_dialogue_id", None) and not self.act_intro_overlay.active:
            self.session.transition_to(GameMode.DIALOGUE)

    def on_exit(self) -> None:
        self._close_fast_travel()
        self._mouse_target = None
        self._mouse_interact_trigger_id = None
        for attr in ("_area_panel", "_bottom_panel", "_quest_panel", "_toast_panel"):
            widget = getattr(self, attr, None)
            if widget is not None:
                widget.kill()
                setattr(self, attr, None)
        self._btn_travel = None
        self._btn_map = None
        self._btn_menu = None
        self._area_label = None
        self._leader_label = None
        self._hp_bar = None
        self._mp_bar = None
        self._gold_label = None
        self._controls_label = None
        self._quest_title_label = None
        self._quest_step_label = None
        self._toast_label = None

    def on_resize(self, width: int, height: int) -> None:
        self._build_hud()

    def switch_map(self, map_id: str, spawn_x: float, spawn_y: float) -> None:
        self.walk_animation_time = 0.0
        self.is_moving = False
        self.current_map = load_map(map_id)
        self.session.map_id = map_id
        self.player_x = spawn_x
        self.player_y = spawn_y
        self.session.player_pixel_x = spawn_x
        self.session.player_pixel_y = spawn_y
        self.session.player_x = int(spawn_x // self.current_map.tile_size)
        self.session.player_y = int(spawn_y // self.current_map.tile_size)
        self.camera.update(
            self.player_x,
            self.player_y,
            self.current_map.pixel_width,
            self.current_map.pixel_height,
            dt=1.0,
        )
        self._sync_map_music()

    def _sync_map_music(self) -> None:
        if self.music_engine and not self.act_intro_overlay.active:
            ctx = resolve_music_context(GameMode.EXPLORATION, map_id=self.current_map.id)
            self.music_engine.set_context(ctx)

    def handle_event(self, event: pygame.event.Event) -> None:
        if self._recap_overlay is not None:
            if (
                (event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_ESCAPE))
                or (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1)
            ):
                self._recap_overlay = None
                self._recap_timer = 0.0
                return
        if self.act_intro_overlay.active:
            self.act_intro_overlay.handle_event(event)
            return

        if self.fast_travel_open:
            self._handle_fast_travel_event(event)
            return

        if is_ui_button_hovered(event):
            from src.frontends.pygame_ce.ui_manager import set_button_selected

            for idx, btn in enumerate(self._fast_travel_buttons):
                if event.ui_element == btn:
                    self.fast_travel_index = idx
                    for b_idx, b in enumerate(self._fast_travel_buttons):
                        set_button_selected(b, b_idx == idx, "@menu_btn", "@menu_btn_selected")
                    return

        if is_ui_button_pressed(event):
            if event.ui_element == self._btn_travel:
                self._open_fast_travel()
                return
            elif event.ui_element == self._btn_map:
                self.show_minimap = not self.show_minimap
                return
            elif event.ui_element == self._btn_menu:
                self.session.transition_to(GameMode.MENU)
                return

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 3:
                self.session.transition_to(GameMode.MENU)
                return
            elif event.button == 1:
                if self._minimap_rect is not None and self._minimap_rect.collidepoint(event.pos):
                    self._open_fast_travel()
                    return
                if self._is_point_over_hud(event.pos):
                    return
                world_pos = self._screen_to_world(event.pos)
                if world_pos is not None:
                    self._handle_world_click(world_pos[0], world_pos[1])
                return

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_TAB:
                self.show_minimap = not self.show_minimap
                return
            elif event.key == pygame.K_b:
                from src.systems.dialogue.banter_manager import BanterManager

                banter = BanterManager.get_next_banter(self.session)
                if banter is not None and banter.dialogue_tree is not None:
                    BanterManager.mark_seen(self.session, banter.id)
                    self.session.pending_banter_tree = banter.dialogue_tree
                    self.session.transition_to(GameMode.DIALOGUE)
                    return
            elif event.key == pygame.K_h:
                from src.systems.menu.menu_controller import CampMenuController

                res = CampMenuController(self.session).heal_all_party()
                self._show_toast(res.message, duration=2.5)
            elif event.key == pygame.K_t:
                self._open_fast_travel()
                return
            elif event.key in (pygame.K_SPACE, pygame.K_RETURN):
                # Check dialogue triggers from any direction: pick the best/closest matching trigger
                reach = 24.0
                facing_x = self.player_x + (reach if self.facing == "right" else (-reach if self.facing == "left" else 0.0))
                facing_y = self.player_y + (reach if self.facing == "down" else (-reach if self.facing == "up" else 0.0))

                # Check persistent chests first
                for trigger in self.current_map.triggers:
                    if trigger.trigger_type != "chest":
                        continue
                    if (
                        trigger.contains_point(facing_x, facing_y)
                        or trigger.contains_point(self.player_x, self.player_y)
                        or trigger.distance_to(self.player_x, self.player_y) <= 44.0
                    ):
                        from src.systems.exploration.encounter_system import open_chest_trigger

                        _opened, chest_msg = open_chest_trigger(self.session, trigger)
                        self._show_toast(chest_msg, duration=2.5)
                        return

                best_trigger = None
                best_score: tuple[int, float] | None = None
                for trigger in self.current_map.triggers:
                    if trigger.trigger_type != "dialogue" or not trigger.dialogue_id:
                        continue
                    in_facing = trigger.contains_point(facing_x, facing_y)
                    in_player = trigger.contains_point(self.player_x, self.player_y)
                    dist = trigger.distance_to(self.player_x, self.player_y)
                    if in_facing or in_player or dist <= 48.0:
                        priority = 0 if in_facing else (1 if in_player else 2)
                        score = (priority, dist)
                        if best_score is None or score < best_score:
                            best_score = score
                            best_trigger = trigger
                if best_trigger is not None and best_trigger.dialogue_id:
                    self.session.pending_dialogue_id = best_trigger.dialogue_id
                    self.session.transition_to(GameMode.DIALOGUE)
                    return
            elif event.key == pygame.K_m and self.music_engine:
                self.music_engine.toggle_mute()
            elif event.key == pygame.K_ESCAPE:
                self.session.transition_to(GameMode.MENU)

    def update(self, dt: float) -> None:
        self.time_sec += dt
        self.session.play_time_seconds += dt

        if not self.act_intro_overlay.active and getattr(self.session, "pending_act_intro_id", None):
            self._consume_pending_act_intro()

        if self.act_intro_overlay.active:
            self.act_intro_overlay.update(dt)
            if not self.act_intro_overlay.active:
                self._sync_hud()
                if getattr(self.session, "pending_dialogue_id", None):
                    self.session.transition_to(GameMode.DIALOGUE)
            return

        if self.fast_travel_open:
            return

        # Read movement keys + gamepad
        keys = pygame.key.get_pressed()
        move_x = 0.0
        move_y = 0.0

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            move_x -= 1.0
            self.facing = "left"
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            move_x += 1.0
            self.facing = "right"
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            move_y -= 1.0
            self.facing = "up"
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            move_y += 1.0
            self.facing = "down"

        pad_dashing = False
        if self.gamepad is not None:
            gx, gy, pad_dashing = self.gamepad.get_movement_vector()
            if gx != 0.0 or gy != 0.0:
                move_x = gx
                move_y = gy
                if abs(gx) >= abs(gy):
                    self.facing = "right" if gx > 0 else "left"
                else:
                    self.facing = "down" if gy > 0 else "up"

        if move_x != 0.0 or move_y != 0.0:
            self._mouse_target = None
            self._mouse_interact_trigger_id = None
        else:
            if pygame.mouse.get_pressed()[0]:
                mpos = pygame.mouse.get_pos()
                if (
                    (self._minimap_rect is None or not self._minimap_rect.collidepoint(mpos))
                    and not self._is_point_over_hud(mpos)
                ):
                    wpos = self._screen_to_world(mpos)
                    if wpos is not None:
                        self._mouse_target = wpos
                        self._mouse_interact_trigger_id = None

            if self._mouse_target is not None:
                tx, ty = self._mouse_target
                dx = tx - self.player_x
                dy = ty - self.player_y
                dist = math.hypot(dx, dy)
                stop_dist = 42.0 if self._mouse_interact_trigger_id else 6.0
                if dist <= stop_dist:
                    self._mouse_target = None
                    if self._mouse_interact_trigger_id is not None:
                        tid = self._mouse_interact_trigger_id
                        self._mouse_interact_trigger_id = None
                        self._trigger_dialogue_by_id(tid)
                        return
                else:
                    move_x = dx / dist
                    move_y = dy / dist
                    if abs(dx) >= abs(dy):
                        self.facing = "right" if dx > 0 else "left"
                    else:
                        self.facing = "down" if dy > 0 else "up"

        if self._mouse_ring_timer > 0.0:
            self._mouse_ring_timer = max(0.0, self._mouse_ring_timer - dt)

        # Sprint toggle
        is_dashing = bool(keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] or pad_dashing)
        speed = self.player_speed * 1.5 if is_dashing else self.player_speed

        # Normalize diagonal movement
        length = math.sqrt(move_x ** 2 + move_y ** 2)
        if length > 0.0:
            move_x /= length
            move_y /= length

        delta_x = move_x * speed * dt
        delta_y = move_y * speed * dt
        movement_start = (self.player_x, self.player_y)

        # Smooth axis-separated collision resolution (enables wall sliding)
        if delta_x != 0.0:
            next_x = self.player_x + delta_x
            box_x = next_x - self.col_w / 2.0
            box_y = self.player_y - self.col_h
            if not self.current_map.is_rect_colliding(box_x, box_y, self.col_w, self.col_h):
                self.player_x = next_x

        if delta_y != 0.0:
            next_y = self.player_y + delta_y
            box_x = self.player_x - self.col_w / 2.0
            box_y = next_y - self.col_h
            if not self.current_map.is_rect_colliding(box_x, box_y, self.col_w, self.col_h):
                self.player_y = next_y

        # Animate only when collision resolution produced actual movement.
        moved_distance = math.hypot(
            self.player_x - movement_start[0],
            self.player_y - movement_start[1],
        )
        self.is_moving = moved_distance > 0.01
        if not self.is_moving and self._mouse_target is not None:
            self._mouse_target = None
            self._mouse_interact_trigger_id = None
        if self.is_moving:
            self.walk_animation_time += max(0.0, dt)
        else:
            self.walk_animation_time = 0.0

        # Update session position & quest proximity/map objectives
        self.session.player_pixel_x = self.player_x
        self.session.player_pixel_y = self.player_y
        self.session.player_x = int(self.player_x // self.current_map.tile_size)
        self.session.player_y = int(self.player_y // self.current_map.tile_size)
        trigger_centers = {
            t.id: (t.x + t.width / 2.0, t.y + t.height / 2.0)
            for t in self.current_map.triggers
        }
        unlocked_dialogues = self.session.quest_manager.on_player_moved(
            self.current_map.id,
            self.player_x,
            self.player_y,
            target_positions=trigger_centers,
        )
        if unlocked_dialogues:
            self.session.pending_dialogue_id = unlocked_dialogues[0]
            self.session.transition_to(GameMode.DIALOGUE)
            return
        if self._toast_timer > 0.0:
            self._toast_timer = max(0.0, self._toast_timer - dt)
        if self._recap_timer > 0.0:
            self._recap_timer = max(0.0, self._recap_timer - dt)
            if self._recap_timer == 0.0:
                self._recap_overlay = None

        # Check map transitions (AABB overlap or point containment)
        if self.transition_cooldown > 0.0:
            self.transition_cooldown = max(0.0, self.transition_cooldown - dt)
        else:
            feet_box_x = self.player_x - self.col_w / 2.0
            feet_box_y = self.player_y - self.col_h
            for trigger in self.current_map.triggers:
                if trigger.trigger_type == "transition" and trigger.target_map_id:
                    if (
                        trigger.intersects_rect(feet_box_x, feet_box_y, self.col_w, self.col_h)
                        or trigger.contains_point(self.player_x, self.player_y)
                    ):
                        if trigger.required_flag and not self.session.party.quest_flags.get(trigger.required_flag):
                            if trigger.locked_dialogue_id:
                                self.session.pending_dialogue_id = trigger.locked_dialogue_id
                                self.transition_cooldown = 1.0
                                self.session.transition_to(GameMode.DIALOGUE)
                            break
                        from src.core.config import (
                            build_demo_cliffhanger_dialogue,
                            check_demo_map_gate,
                        )

                        allowed_demo, _demo_msg = check_demo_map_gate(trigger.target_map_id)
                        if not allowed_demo:
                            self.session.save_game(slot_id=0)
                            self.session.pending_banter_tree = build_demo_cliffhanger_dialogue(
                                trigger.target_map_id
                            )
                            self.transition_cooldown = 1.5
                            self.session.transition_to(GameMode.DIALOGUE)
                            break
                        self.switch_map(
                            trigger.target_map_id,
                            trigger.target_x or 64.0,
                            trigger.target_y or 64.0,
                        )
                        self.transition_cooldown = 0.8  # Grace period prevents ping-pong double transitions
                        break

        # Check random encounter
        if self.is_moving:
            dist = math.sqrt(delta_x ** 2 + delta_y ** 2)
            if self.encounter_system.record_movement(dist, self.current_map.id):
                from src.systems.exploration.encounter_system import (
                    can_auto_win_encounter,
                    resolve_auto_victory,
                )
                from src.systems.progression.astral_weaving import party_has_astral_resonance

                astral_active = party_has_astral_resonance(self.session.party)
                enemies = generate_encounter_for_map(
                    self.current_map.id,
                    party_avg_level=self.session.party.average_active_level,
                    astral_resonance_active=astral_active,
                    ng_plus_cycle=getattr(self.session, "ng_plus_cycle", 0),
                )
                auto_enabled = (
                    self.session.settings_manager.settings.auto_victory_enabled
                    if getattr(self.session, "settings_manager", None) is not None
                    else True
                )
                if can_auto_win_encounter(self.session.party, enemies, auto_victory_enabled=auto_enabled):
                    rewards = resolve_auto_victory(self.session, enemies)
                    self._show_toast(
                        f"Auto-Victory! +{rewards.total_exp} EXP, +{rewards.total_gold} G",
                        duration=2.5,
                    )
                else:
                    self.session.capture_combat_snapshot(enemies)
                    self.session.combat = RoundCombat(
                        party=self.session.party,
                        enemies=enemies,
                        event_bus=self.session.event_bus,
                        seed=self.session.rng.randint(1, 100000),
                        difficulty=self.session.difficulty,
                    )
                    self.session.transition_to(GameMode.COMBAT)

        # Update camera
        self.camera.update(
            self.player_x,
            self.player_y,
            self.current_map.pixel_width,
            self.current_map.pixel_height,
            dt,
        )
        self._sync_hud()

    def draw(self, surface: pygame.Surface) -> None:
        from src.systems.progression.astral_weaving import party_has_astral_resonance

        self.renderer.astral_resonance_active = (
            self.current_map.id not in self.encounter_system.SAFE_ZONES
            and party_has_astral_resonance(self.session.party)
        )
        # Render HD-2D world onto the 640x360 canvas (HUD renders in HD pygame-gui overlay)
        self.renderer.render_map(
            dest_surf=surface,
            tilemap=self.current_map,
            cam_x=self.camera.x,
            cam_y=self.camera.y,
            player_x=self.player_x,
            player_y=self.player_y,
            player_moving=self.is_moving,
            player_facing=self.facing,
            time_sec=self.time_sec,
            player_animation_time=self.walk_animation_time,
            opened_chests=set(self.session.opened_chests) | set(self.session.party.opened_chests),
        )
        if self._mouse_target is not None:
            tx = int(self._mouse_target[0] - self.camera.x)
            ty = int(self._mouse_target[1] - self.camera.y)
            pygame.draw.circle(surface, (235, 200, 90), (tx, ty), 6, 1)

    def draw_screen_overlay(self, screen: pygame.Surface) -> None:
        if self.show_minimap and not self.act_intro_overlay.active and self.current_map is not None:
            self._draw_minimap(screen)
        else:
            self._minimap_rect = None
        if not self.act_intro_overlay.active and self.current_map is not None:
            if self.current_map.id not in self.encounter_system.SAFE_ZONES:
                from src.systems.progression.astral_weaving import party_has_astral_resonance

                ratio = self.encounter_system.get_danger_ratio(self.current_map.id)
                astral_active = party_has_astral_resonance(self.session.party)
                if astral_active:
                    fill_col = (175, 95, 255)
                    lbl_txt = "ASTRAL VEIL"
                elif ratio < 0.40:
                    fill_col = (75, 200, 110)
                    lbl_txt = "DANGER"
                elif ratio < 0.75:
                    fill_col = (235, 180, 60)
                    lbl_txt = "DANGER"
                else:
                    fill_col = (225, 75, 75)
                    lbl_txt = "DANGER"
                sw, sh = screen.get_size()
                sx = sw / 1280.0
                sy = sh / 720.0
                quest_vis = self._quest_panel is not None and self._quest_panel.visible
                pill_x = int(round(20 * sx))
                pill_y = int(round((166 if quest_vis else 76) * sy))
                pill_w = max(120, int(round(180 * sx)))
                pill_h = max(22, int(round(26 * sy)))
                pill_rect = pygame.Rect(pill_x, pill_y, pill_w, pill_h)
                self._danger_pill_rect = pill_rect
                pygame.draw.rect(screen, (14, 18, 30), pill_rect, border_radius=5)
                pygame.draw.rect(screen, fill_col, pill_rect, 1, border_radius=5)
                bar_w = int((pill_rect.width - 8) * max(0.08, ratio))
                pygame.draw.rect(screen, fill_col, (pill_rect.x + 4, pill_rect.bottom - 6, bar_w, 3))
                from src.frontends.pygame_ce.font_utils import get_font

                d_font = get_font(max(10, int(round(12 * sy))), bold=True)
                t_surf = d_font.render(lbl_txt, True, fill_col)
                screen.blit(t_surf, (pill_rect.x + 8, pill_rect.y + 3))
            else:
                self._danger_pill_rect = None
        else:
            self._danger_pill_rect = None
        if self._recap_overlay is not None:
            sw, sh = screen.get_size()
            sx = sw / 1280.0
            sy = sh / 720.0
            box_w = min(int(round(760 * sx)), sw - int(round(40 * sx)))
            box_h = max(92, int(round(104 * sy)))
            box_x = (sw - box_w) // 2
            box_y = int(round(536 * sy))
            box = pygame.Rect(box_x, box_y, box_w, box_h)
            self._recap_rect = box
            pygame.draw.rect(screen, (16, 20, 34), box, border_radius=8)
            pygame.draw.rect(screen, (224, 184, 84), box, width=2, border_radius=8)
            f_hdr = pygame.font.SysFont("arial", max(11, int(round(13 * sy))), bold=True)
            f_sub = pygame.font.SysFont("arial", max(13, int(round(15 * sy))), bold=True)
            f_body = pygame.font.SysFont("arial", max(11, int(round(13 * sy))))
            heading, body = self._recap_overlay
            max_tw = box.width - 28
            screen.blit(
                f_hdr.render(
                    truncate_text_to_width("PREVIOUSLY ON AETHELGARD...   [SPACE] Dismiss", max_tw, f_hdr),
                    True,
                    (224, 184, 84),
                ),
                (box.x + 14, box.y + 8),
            )
            screen.blit(
                f_sub.render(truncate_text_to_width(heading, max_tw, f_sub), True, (242, 244, 250)),
                (box.x + 14, box.y + 28),
            )
            words = body.split()
            lines: list[str] = []
            cur = ""
            for w_tok in words:
                cand = f"{cur} {w_tok}".strip()
                if f_body.size(cand)[0] <= max_tw or not cur:
                    cur = cand
                else:
                    lines.append(cur)
                    cur = w_tok
                    if len(lines) >= 2:
                        break
            if cur and len(lines) < 2:
                lines.append(cur)
            for l_idx, ln in enumerate(lines[:2]):
                screen.blit(
                    f_body.render(truncate_text_to_width(ln, max_tw, f_body), True, (200, 210, 230)),
                    (box.x + 14, box.y + 52 + l_idx * 18),
                )
        else:
            self._recap_rect = None
        if self.act_intro_overlay.active:
            self.act_intro_overlay.draw(screen)

    # ------------------------------------------------------------------
    # Fast Travel Modal
    # ------------------------------------------------------------------
    def _show_toast(self, text: str, duration: float = 3.0) -> None:
        self._toast_text = text
        self._toast_timer = duration
        self._sync_hud()

    def _open_fast_travel(self) -> None:
        hubs = get_unlocked_hubs(self.session.navigation.discovered_maps)
        if not hubs:
            self._show_toast("No Fast Travel destinations unlocked yet.")
            return
        self._fast_travel_hubs = hubs
        self.fast_travel_open = True
        self.fast_travel_index = 0
        for idx, hub in enumerate(hubs):
            if hub.map_id == self.session.map_id:
                self.fast_travel_index = idx
                break
        self._rebuild_fast_travel_modal()

    def _close_fast_travel(self) -> None:
        self.fast_travel_open = False
        self._fast_travel_buttons.clear()
        if self._fast_travel_panel is not None:
            self._fast_travel_panel.kill()
            self._fast_travel_panel = None

    def _rebuild_fast_travel_modal(self) -> None:
        if self._fast_travel_panel is not None:
            self._fast_travel_panel.kill()
            self._fast_travel_panel = None
        self._fast_travel_buttons.clear()

        from pygame_gui.core import ObjectID
        from pygame_gui.elements import UIButton, UILabel, UIPanel

        from src.frontends.pygame_ce.ui_manager import attach_ornate_corners

        mgr = self.ui_manager.manager
        r = self.ui_manager.rect

        row_h = 44
        panel_h = min(460, 120 + len(self._fast_travel_hubs) * row_h)
        panel_y = (720 - panel_h) // 2
        self._fast_travel_panel = UIPanel(
            relative_rect=r(390, panel_y, 500, panel_h),
            starting_height=15,
            manager=mgr,
            object_id=ObjectID(class_id="@rpg_panel_gold"),
        )
        attach_ornate_corners(self._fast_travel_panel, self.ui_manager, starting_height=16)

        UILabel(
            relative_rect=r(20, 14, 460, 32),
            text="FAST TRAVEL",
            manager=mgr,
            container=self._fast_travel_panel,
            object_id=ObjectID(class_id="@header_label"),
        )

        for idx, hub in enumerate(self._fast_travel_hubs):
            is_sel = idx == self.fast_travel_index
            is_here = hub.map_id == self.session.map_id
            prefix = "> " if is_sel else "  "
            suffix = " (Here)" if is_here else ""
            btn = UIButton(
                relative_rect=r(24, 56 + idx * row_h, 452, 36),
                text=f"{prefix}[{hub.act_label}] {hub.name}{suffix}",
                manager=mgr,
                container=self._fast_travel_panel,
                object_id=ObjectID(class_id="@rpg_button_selected" if is_sel else "@rpg_button"),
            )
            self._fast_travel_buttons.append(btn)

        UILabel(
            relative_rect=r(20, panel_h - 38, 460, 26),
            text="[Up/Down] Select   [Enter] Travel   [T / ESC] Close",
            manager=mgr,
            container=self._fast_travel_panel,
            object_id=ObjectID(class_id="@footer_label"),
        )

    def _handle_fast_travel_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            self._close_fast_travel()
            return

        wheel = get_mouse_wheel_delta(event)
        if wheel != 0 and self._fast_travel_hubs:
            self.fast_travel_index = (self.fast_travel_index - wheel) % len(self._fast_travel_hubs)
            self._rebuild_fast_travel_modal()
            return

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_t):
                self._close_fast_travel()
                return
            elif event.key in (pygame.K_UP, pygame.K_w):
                self.fast_travel_index = (self.fast_travel_index - 1) % len(self._fast_travel_hubs)
                self._rebuild_fast_travel_modal()
                return
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.fast_travel_index = (self.fast_travel_index + 1) % len(self._fast_travel_hubs)
                self._rebuild_fast_travel_modal()
                return
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self._teleport_to_hub(self._fast_travel_hubs[self.fast_travel_index])
                return

        if is_ui_button_hovered(event):
            from src.frontends.pygame_ce.ui_manager import set_button_selected

            for idx, btn in enumerate(self._fast_travel_buttons):
                if event.ui_element == btn:
                    self.fast_travel_index = idx
                    for b_idx, b in enumerate(self._fast_travel_buttons):
                        set_button_selected(b, b_idx == idx, "@menu_btn", "@menu_btn_selected")
                    return

        if is_ui_button_pressed(event):
            for idx, btn in enumerate(self._fast_travel_buttons):
                if event.ui_element == btn:
                    self._teleport_to_hub(self._fast_travel_hubs[idx])
                    return

    def _teleport_to_hub(self, hub: FastTravelHub) -> None:
        self._close_fast_travel()
        if hub.map_id == self.session.map_id:
            self._show_toast(f"Already at {hub.name}.")
            return
        self.switch_map(hub.map_id, hub.spawn_x, hub.spawn_y)
        self._show_toast(f"Traveled to {hub.name}")

    # ------------------------------------------------------------------
    # Minimap Overlay
    # ------------------------------------------------------------------
    def _draw_minimap(self, screen: pygame.Surface) -> None:
        if self.current_map is None:
            return
        sw, sh = screen.get_size()
        scale_x = sw / 1280.0
        scale_y = sh / 720.0

        mm_w = max(120, int(196 * scale_x))
        mm_h = max(80, int(124 * scale_y))
        mm_x = sw - mm_w - int(16 * scale_x)
        mm_y = int(16 * scale_y)
        self._minimap_rect = pygame.Rect(mm_x, mm_y, mm_w, mm_h)

        # Semi-transparent dark background + double border
        bg = pygame.Surface((mm_w, mm_h), pygame.SRCALPHA)
        bg.fill((12, 16, 26, 200))
        screen.blit(bg, (mm_x, mm_y))
        pygame.draw.rect(screen, (28, 34, 50), (mm_x + 1, mm_y + 1, mm_w - 2, mm_h - 2), 1)
        pygame.draw.rect(screen, (212, 175, 55), (mm_x, mm_y, mm_w, mm_h), 1)

        map_w = max(1, self.current_map.pixel_width)
        map_h = max(1, self.current_map.pixel_height)
        sx = mm_w / map_w
        sy = mm_h / map_h

        # Collision / obstacle blocks
        for rect in self.current_map.collision_boxes:
            rx = mm_x + int(rect.x * sx)
            ry = mm_y + int(rect.y * sy)
            rw = max(2, int(rect.width * sx))
            rh = max(2, int(rect.height * sy))
            pygame.draw.rect(screen, (52, 60, 78), (rx, ry, rw, rh))

        # Trigger markers
        marker_colors = {
            "portal": (75, 195, 255),
            "shop": (255, 210, 75),
            "inn": (110, 235, 140),
            "npc": (235, 235, 245),
            "event": (190, 130, 255),
        }
        for trig in self.current_map.triggers:
            kind = classify_minimap_marker(trig.trigger_type, trig.dialogue_id)
            color = marker_colors.get(kind, (220, 220, 220))
            tx = mm_x + int((trig.x + trig.width * 0.5) * sx)
            ty = mm_y + int((trig.y + trig.height * 0.5) * sy)
            pygame.draw.circle(screen, color, (tx, ty), 3)

        # Player marker (bright gold/white dot with dark outline, using pixel coords)
        px = mm_x + int(self.player_x * sx)
        py = mm_y + int(self.player_y * sy)
        px = max(mm_x + 3, min(mm_x + mm_w - 3, px))
        py = max(mm_y + 3, min(mm_y + mm_h - 3, py))
        pygame.draw.circle(screen, (10, 10, 14), (px, py), 5)
        pygame.draw.circle(screen, (255, 235, 120), (px, py), 3)

        # Compact legend strip below minimap
        legend_h = max(16, int(20 * scale_y))
        legend_y = mm_y + mm_h + 2
        legend_bg = pygame.Surface((mm_w, legend_h), pygame.SRCALPHA)
        legend_bg.fill((12, 16, 26, 180))
        screen.blit(legend_bg, (mm_x, legend_y))
        font = pygame.font.SysFont("arial", max(10, int(11 * scale_y)))
        items = (
            ((75, 195, 255), "Exit"),
            ((255, 210, 75), "Shop"),
            ((110, 235, 140), "Inn"),
            ((235, 235, 245), "NPC"),
        )
        cx = mm_x + 8
        cy = legend_y + legend_h // 2
        for col, label in items:
            pygame.draw.circle(screen, col, (cx, cy), 3)
            txt_surf = font.render(label, True, (205, 212, 228))
            screen.blit(txt_surf, (cx + 6, cy - txt_surf.get_height() // 2))
            cx += 6 + txt_surf.get_width() + 8

    # ------------------------------------------------------------------
    # Mouse Helpers
    # ------------------------------------------------------------------
    def _is_point_over_hud(self, pos: tuple[int, int]) -> bool:
        for panel in (self._area_panel, self._quest_panel, self._bottom_panel, self._toast_panel):
            if panel is not None and panel.visible and panel.get_abs_rect().collidepoint(pos):
                return True
        if self._danger_pill_rect is not None and self._danger_pill_rect.collidepoint(pos):
            return True
        if self._recap_rect is not None and self._recap_rect.collidepoint(pos):
            return True
        return False

    def _screen_to_world(self, screen_pos: tuple[int, int]) -> tuple[float, float] | None:
        sw, sh = self.ui_manager.manager.window_resolution
        if sw <= 0 or sh <= 0:
            return None
        scale = min(sw / self.view_width, sh / self.view_height)
        if scale <= 0:
            return None
        scaled_w = int(self.view_width * scale)
        scaled_h = int(self.view_height * scale)
        dest_x = (sw - scaled_w) // 2
        dest_y = (sh - scaled_h) // 2
        cx = (screen_pos[0] - dest_x) / scale
        cy = (screen_pos[1] - dest_y) / scale
        if cx < 0 or cy < 0 or cx > self.view_width or cy > self.view_height:
            return None
        return (cx + self.camera.x, cy + self.camera.y)

    def _handle_world_click(self, wx: float, wy: float) -> None:
        best_npc = None
        best_dist = 28.0
        for trig in self.current_map.triggers:
            if trig.trigger_type != "npc_dialogue" or not trig.dialogue_id:
                continue
            cx = trig.x + trig.width / 2.0
            cy = trig.y + trig.height / 2.0
            d = math.hypot(wx - cx, wy - cy)
            if d < best_dist:
                best_dist = d
                best_npc = (trig, cx, cy)

        if best_npc is not None:
            trig, cx, cy = best_npc
            if math.hypot(self.player_x - cx, self.player_y - cy) <= 48.0:
                self._mouse_target = None
                self._mouse_interact_trigger_id = None
                self._trigger_dialogue_by_id(trig.id)
                return
            self._mouse_interact_trigger_id = trig.id
            self._mouse_target = (cx, cy)
            self._mouse_ring_timer = 0.6
            return

        self._mouse_interact_trigger_id = None
        self._mouse_target = (wx, wy)
        self._mouse_ring_timer = 0.6

    def _trigger_dialogue_by_id(self, trigger_id: str) -> None:
        for trig in self.current_map.triggers:
            if trig.id == trigger_id and trig.dialogue_id:
                self.session.pending_dialogue_id = trig.dialogue_id
                self.session.transition_to(GameMode.DIALOGUE)
                return
