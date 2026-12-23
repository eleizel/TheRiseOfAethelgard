"""Interactive dialogue presentation view using pygame-gui HD overlay."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, Any

import pygame
import pygame_gui
from pygame_gui.core import ObjectID
from pygame_gui.elements import UIButton, UIImage, UILabel, UIPanel, UITextBox

from src.core.events import AudioCue
from src.core.fsm import GameMode
from src.frontends.pygame_ce.combat_animator import EnemySpriteManager
from src.frontends.pygame_ce.input_handler import (
    get_mouse_wheel_delta,
    is_ui_button_hovered,
    is_ui_button_pressed,
)
from src.frontends.pygame_ce.music_engine import DynamicMusicEngine
from src.frontends.pygame_ce.ui_manager import (
    GameUIManager,
    attach_ornate_corners,
    set_button_selected,
    set_fitted_text,
)
from src.systems.dialogue.dialogue_controller import (
    DEFEATED_ENCOUNTER_DIALOGUES,
    SCRIPTED_COMBAT_GUARDS,
    DialogueController,
    make_single_node_tree,
)
from src.systems.dialogue.dialogue_models import DialogueNode, DialogueTree

if TYPE_CHECKING:
    from src.core.session import GameSession


class DialogueView:
    """Dialogue and narrative choice interface rendered in the HD-2D pygame-gui overlay."""

    _SCRIPTED_COMBAT_GUARDS = SCRIPTED_COMBAT_GUARDS
    _DEFEATED_ENCOUNTER_DIALOGUES = DEFEATED_ENCOUNTER_DIALOGUES

    def __init__(
        self,
        session: GameSession,
        music_engine: DynamicMusicEngine | None = None,
        view_width: int = 640,
        view_height: int = 360,
        ui_manager: GameUIManager | None = None,
        gamepad: Any = None,
    ) -> None:
        self.session = session
        self.music_engine = music_engine
        self.view_width = view_width
        self.view_height = view_height
        self.ui_manager = ui_manager or GameUIManager()
        self.gamepad = gamepad
        self.controller = DialogueController(session)

        self.sprite_manager = EnemySpriteManager()

        self.current_tree: DialogueTree | None = None
        self.current_node: DialogueNode | None = None
        self.choice_index = 0
        self.displayed_chars = 0
        self.typewriter_speed = 45.0
        self.time_sec = 0.0

        # pygame-gui widgets
        self._box_panel: UIPanel | None = None
        self._portrait_img: UIImage | None = None
        self._speaker_label: UILabel | None = None
        self._text_box: UITextBox | None = None
        self._hint_label: UILabel | None = None
        self._choices_panel: UIPanel | None = None
        self._choice_buttons: list[UIButton] = []
        self._choices_shown = False
        self._rest_fade_timer = 0.0
        self._rest_fade_duration = 1.5

    def _show_single_node_message(self, tree_id: str, text: str) -> None:
        self.current_tree = make_single_node_tree(tree_id, text)
        self.current_node = self.current_tree.get_node("msg_1")
        self.choice_index = 0
        self.displayed_chars = 0
        self.time_sec = 0.0
        self._choices_shown = False
        self._rebuild_node_ui()

    def _resolve_dialogue_tree_id(self, tree_id: str) -> str:
        return self.controller.resolve_tree_id(tree_id)

    def start_dialogue(self, tree_id: str) -> None:
        """Begin a dialogue sequence from tree_id (or pending_banter_tree)."""
        pending_tree = getattr(self.session, "pending_banter_tree", None)
        if pending_tree is not None:
            self.session.pending_banter_tree = None
            self.current_tree = pending_tree
            self.current_node = self.current_tree.get_node(self.current_tree.start_node_id)
            self.choice_index = 0
            self.displayed_chars = 0
            self.time_sec = 0.0
            self._choices_shown = False
            self._rebuild_node_ui()
            return
        outcome = self.controller.prepare_dialogue(tree_id)
        self.current_tree = outcome.tree
        self.current_node = self.current_tree.get_node(self.current_tree.start_node_id)
        if not outcome.is_single_node_guard:
            self.session.quest_manager.on_dialogue_started(self.current_tree.id)
        self.choice_index = 0
        self.displayed_chars = 0
        self.time_sec = 0.0
        self._choices_shown = False
        self._rebuild_node_ui()

    def on_enter(self) -> None:
        self.choice_index = 0
        self.displayed_chars = 0
        if self.current_node is not None:
            self._rebuild_node_ui()

    def on_exit(self) -> None:
        for attr in ("_box_panel", "_choices_panel"):
            widget = getattr(self, attr, None)
            if widget is not None:
                widget.kill()
                setattr(self, attr, None)
        self._portrait_img = None
        self._speaker_label = None
        self._text_box = None
        self._hint_label = None
        self._choice_buttons.clear()
        self._choices_shown = False

    def on_resize(self, width: int, height: int) -> None:
        if self.current_node is not None:
            self._rebuild_node_ui()

    def _rebuild_node_ui(self) -> None:
        self.on_exit()
        if not self.current_node:
            return

        mgr = self.ui_manager.manager
        r = self.ui_manager.rect

        self._box_panel = UIPanel(
            relative_rect=r(40, 492, 1200, 200),
            starting_height=2,
            manager=mgr,
            object_id=ObjectID(class_id="@rpg_panel_gold"),
        )
        attach_ornate_corners(self._box_panel, self.ui_manager)

        # Portrait on left
        mood = getattr(self.current_node, "portrait_mood", "neutral") or "neutral"
        p_surf = self._build_portrait_surface(self.current_node.speaker_id, size=144, mood=mood)
        self._portrait_img = UIImage(
            relative_rect=r(24, 28, 144, 144),
            image_surface=p_surf,
            manager=mgr,
            container=self._box_panel,
        )

        # Speaker badge
        self._speaker_label = UILabel(
            relative_rect=r(190, 20, 700, 34),
            text=self.current_node.speaker_name,
            manager=mgr,
            container=self._box_panel,
            object_id=ObjectID(class_id="@header_label"),
        )

        # Rich text box with native typewriter effect
        from src.core.i18n import t_dialogue_text

        tree_id = self.current_tree.id if self.current_tree else ""
        loc_text = t_dialogue_text(tree_id, self.current_node.id, self.current_node.text)
        self._text_box = UITextBox(
            html_text=loc_text,
            relative_rect=r(186, 56, 980, 108),
            manager=mgr,
            container=self._box_panel,
            object_id=ObjectID(class_id="@dialogue_textbox"),
        )
        self._text_box.set_active_effect(
            pygame_gui.TEXT_EFFECT_TYPING_APPEAR,
            params={"time_per_letter": 1.0 / self.typewriter_speed},
        )
        self._apply_text_speed_and_seen()

        p_ok = self.gamepad.get_prompt("confirm") if self.gamepad is not None else "[SPACE / ENTER]"
        hint = f"{p_ok} Continue" if not self.current_node.choices else f"[ARROWS] Choose   {p_ok} Confirm"
        self._hint_label = UILabel(
            relative_rect=r(700, 162, 466, 28),
            text=hint,
            manager=mgr,
            container=self._box_panel,
            object_id=ObjectID(class_id="@footer_label"),
        )

    def _build_choices_ui(self) -> None:
        if self._choices_panel is not None:
            self._choices_panel.kill()
            self._choices_panel = None
        self._choice_buttons.clear()

        if not self.current_node or not self.current_node.choices:
            return

        mgr = self.ui_manager.manager
        r = self.ui_manager.rect
        from src.frontends.pygame_ce.font_utils import get_font

        choices = self.current_node.choices
        row_h = 46
        panel_h = len(choices) * row_h + 24
        measure_font = get_font(18, bold=True)
        max_choice_w = max((measure_font.size(f"> {c.text}")[0] for c in choices), default=300)
        panel_w = min(1040, max(560, max_choice_w + 128))
        panel_x = (1280 - panel_w) // 2
        panel_y = max(16, 482 - panel_h)

        self._choices_panel = UIPanel(
            relative_rect=r(panel_x, panel_y, panel_w, panel_h),
            starting_height=3,
            manager=mgr,
            object_id=ObjectID(class_id="@rpg_panel_gold"),
        )
        attach_ornate_corners(self._choices_panel, self.ui_manager)

        for idx, choice in enumerate(choices):
            is_sel = idx == self.choice_index
            btn = UIButton(
                relative_rect=r(38, 12 + idx * row_h, panel_w - 76, 40),
                text="",
                manager=mgr,
                container=self._choices_panel,
                object_id=ObjectID(
                    class_id="@rpg_button_selected" if is_sel else "@rpg_button"
                ),
            )
            set_fitted_text(btn, f"> {choice.text}" if is_sel else f"  {choice.text}")
            self._choice_buttons.append(btn)
        self._choices_shown = True

    def _refresh_choice_selection(self) -> None:
        if not self.current_node:
            return
        for idx, btn in enumerate(self._choice_buttons):
            is_sel = idx == self.choice_index
            text = self.current_node.choices[idx].text
            btn.set_text(f"> {text}" if is_sel else f"  {text}")
            set_button_selected(btn, is_sel)

    def handle_event(self, event: pygame.event.Event) -> None:
        if not self.current_node:
            return

        has_choices = len(self.current_node.choices) > 0
        full_text_shown = self.displayed_chars >= len(self.current_node.text)

        if is_ui_button_hovered(event) and has_choices and full_text_shown:
            for idx, btn in enumerate(self._choice_buttons):
                if event.ui_element == btn:
                    self.choice_index = idx
                    self._refresh_choice_selection()
                    return

        if is_ui_button_pressed(event) and has_choices and full_text_shown:
            for idx, btn in enumerate(self._choice_buttons):
                if event.ui_element == btn:
                    choice = self.current_node.choices[idx]
                    if self.current_tree:
                        self.session.quest_manager.on_dialogue_choice(
                            self.current_tree.id, self.current_node.id, idx
                        )
                    self._advance_to_node(choice.target_node_id)
                    return

        wheel = get_mouse_wheel_delta(event)
        if wheel != 0 and has_choices and full_text_shown:
            self.choice_index = (self.choice_index - wheel) % len(self.current_node.choices)
            self._refresh_choice_selection()
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if not full_text_shown:
                self.displayed_chars = len(self.current_node.text)
                if self._text_box is not None:
                    self._text_box.set_active_effect(None)
                if has_choices and not self._choices_shown:
                    self._build_choices_ui()
            elif not has_choices:
                self._advance_node()
            return

        if event.type != pygame.KEYDOWN:
            return

        if has_choices and full_text_shown:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.choice_index = (self.choice_index - 1) % len(self.current_node.choices)
                self._refresh_choice_selection()
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.choice_index = (self.choice_index + 1) % len(self.current_node.choices)
                self._refresh_choice_selection()
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                choice = self.current_node.choices[self.choice_index]
                if self.current_tree:
                    self.session.quest_manager.on_dialogue_choice(
                        self.current_tree.id, self.current_node.id, self.choice_index
                    )
                self._advance_to_node(choice.target_node_id)
        else:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                if not full_text_shown:
                    self.displayed_chars = len(self.current_node.text)
                    if self._text_box is not None:
                        self._text_box.set_active_effect(None)
                    if has_choices and not self._choices_shown:
                        self._build_choices_ui()
                else:
                    self._advance_node()

    def _advance_node(self) -> None:
        if not self.current_node or not self.current_tree:
            self._close_dialogue()
            return

        if self.current_node.action_trigger:
            prev_node_id = self.current_node.id
            self._execute_action_trigger(self.current_node.action_trigger)
            if self.current_node is None or self.current_node.id != prev_node_id:
                return

        next_id = self.current_node.next_node_id
        if next_id:
            self._advance_to_node(next_id)
        else:
            self._close_dialogue()

    def _advance_to_node(self, node_id: str) -> None:
        if not self.current_tree:
            return
        next_node = self.current_tree.get_node(node_id)
        if next_node:
            self.current_node = next_node
            self.displayed_chars = 0
            self.choice_index = 0
            self._choices_shown = False
            self.session.event_bus.emit_audio(AudioCue.CLICK)
            self._rebuild_node_ui()
        else:
            self._close_dialogue()

    def _execute_action_trigger(self, trigger: str) -> None:
        outcome = self.controller.execute_action_trigger(trigger)
        if outcome.blocked_by_guard:
            return
        if outcome.start_rest_fade:
            self._rest_fade_timer = self._rest_fade_duration
        if outcome.advance_to_node_id is not None:
            self._advance_to_node(outcome.advance_to_node_id)
            return
        if outcome.single_node_message is not None:
            msg_id, msg_text = outcome.single_node_message
            if not msg_text:
                self.start_dialogue(msg_id)
            else:
                self._show_single_node_message(msg_id, msg_text)

    def _close_dialogue(self) -> None:
        finished_tree_id = self.current_tree.id if self.current_tree else None
        self.current_tree = None
        self.current_node = None
        self.on_exit()
        self.controller.notify_dialogue_finished(finished_tree_id)
        if getattr(self.session, "pending_banter_tree", None) is not None:
            next_id = getattr(self.session, "pending_dialogue_id", None) or "dynamic_epilogue"
            self.session.pending_dialogue_id = None
            self.start_dialogue(next_id)
            return
        if self.session.current_mode == GameMode.DIALOGUE:
            self.session.transition_to(GameMode.EXPLORATION)

    def update(self, dt: float) -> None:
        self.time_sec += dt
        if self._rest_fade_timer > 0.0:
            self._rest_fade_timer = max(0.0, self._rest_fade_timer - dt)
        if self.current_node and self.displayed_chars < len(self.current_node.text):
            self.displayed_chars += int(self.typewriter_speed * dt) + 1
            self.displayed_chars = min(self.displayed_chars, len(self.current_node.text))
            if (
                self.displayed_chars >= len(self.current_node.text)
                and self.current_node.choices
                and not self._choices_shown
            ):
                self._build_choices_ui()

    def draw(self, surface: pygame.Surface) -> None:
        """Draw optional rest fade overlay; dialogue UI renders via HD pygame-gui."""
        if self._rest_fade_timer > 0.0 and self._rest_fade_duration > 0.0:
            ratio = self._rest_fade_timer / self._rest_fade_duration
            alpha = int(200 * math.sin(ratio * math.pi))
            if alpha > 0:
                fade = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
                fade.fill((10, 8, 18, alpha))
                surface.blit(fade, (0, 0))

    def _apply_text_speed_and_seen(self) -> None:
        if not self.current_node:
            return
        settings = getattr(getattr(self.session, "settings_manager", None), "settings", None)
        speed_mode = getattr(settings, "text_speed", "normal")
        self.typewriter_speed = 95.0 if speed_mode == "fast" else 45.0
        skip_seen = bool(getattr(settings, "skip_seen_dialogue", False))

        tree_id = self.current_tree.id if self.current_tree else "unknown"
        seen_key = f"{tree_id}:{self.current_node.id}"
        seen_list = self.session.codex_data.setdefault("seen_dialogues", [])
        already_seen = seen_key in seen_list
        if not already_seen:
            seen_list.append(seen_key)

        if speed_mode == "instant" or (skip_seen and already_seen):
            self.displayed_chars = len(self.current_node.text)
            if self._text_box is not None:
                self._text_box.set_active_effect(None)
            if self.current_node.choices and not self._choices_shown:
                self._build_choices_ui()
        elif self._text_box is not None:
            self._text_box.set_active_effect(
                pygame_gui.TEXT_EFFECT_TYPING_APPEAR,
                params={"time_per_letter": 1.0 / self.typewriter_speed},
            )

    def _build_portrait_surface(
        self, speaker_id: str, size: int = 144, mood: str = "neutral"
    ) -> pygame.Surface:
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        prt = self.sprite_manager.get_portrait(speaker_id, size=size, mood=mood)
        if prt is not None:
            surf.blit(prt, (0, 0))
            return surf

        # Crisp fallback portrait badge
        cx, cy = size // 2, size // 2
        pygame.draw.circle(surf, (45, 55, 80), (cx, cy), size // 2 - 4)
        pygame.draw.circle(surf, (212, 175, 55), (cx, cy), size // 2 - 4, 2)
        if speaker_id == "rowan":
            pygame.draw.circle(surf, (170, 175, 185), (cx, cy - 8), size // 4)
        elif speaker_id == "lyra":
            pygame.draw.circle(surf, (50, 130, 70), (cx, cy - 8), size // 4)
        else:
            pygame.draw.circle(surf, (200, 185, 165), (cx, cy - 8), size // 4)
        return surf
