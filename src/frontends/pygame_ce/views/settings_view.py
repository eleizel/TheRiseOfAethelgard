"""Settings screen for audio, language, difficulty, combat speed, and accessibility."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pygame
from pygame_gui.core import ObjectID
from pygame_gui.elements import UIButton, UILabel, UIPanel

from src.core.fsm import GameMode
from src.core.i18n import t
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
)

if TYPE_CHECKING:
    from src.core.session import GameSession


class SettingsView:
    """Interactive settings panel accessible from TitleView and Camp MenuView."""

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

        self.selected_index = 0
        self._root_panel: UIPanel | None = None
        self._row_buttons: list[UIButton] = []
        self._title_label: UILabel | None = None

    def _rows(self) -> list[tuple[str, str]]:
        s = self.session.settings_manager.settings
        return [
            ("master_volume", f"{t('settings.master_volume')}: {int(round(s.master_volume * 100))}%"),
            ("music_volume", f"{t('settings.music_volume')}: {int(round(s.music_volume * 100))}%"),
            ("sfx_volume", f"{t('settings.sfx_volume')}: {int(round(s.sfx_volume * 100))}%"),
            ("voice_volume", f"{t('settings.voice_volume')}: {int(round(s.voice_volume * 100))}%"),
            ("language", f"{t('settings.language')}: {t(f'settings.lang.{s.language}')}"),
            ("difficulty", f"{t('settings.difficulty')}: {t(f'settings.diff.{s.difficulty}')}"),
            ("combat_speed", f"{t('settings.combat_speed')}: {int(s.combat_speed)}x"),
            ("text_speed", f"{t('settings.text_speed')}: {t(f'settings.text_speed.{s.text_speed}')}"),
            ("skip_seen", f"{t('settings.skip_seen')}: {t('settings.on' if s.skip_seen_dialogue else 'settings.off')}"),
            ("screen_shake", f"{t('settings.screen_shake')}: {t('settings.on' if s.screen_shake_enabled else 'settings.off')}"),
            ("high_contrast", f"{t('settings.high_contrast')}: {t('settings.on' if s.high_contrast_elements else 'settings.off')}"),
            ("auto_victory", f"{t('settings.auto_victory')}: {t('settings.on' if s.auto_victory_enabled else 'settings.off')}"),
            ("remap_confirm", f"{t('settings.remap_confirm')}: {'SPACE' if s.input_bindings.get('button_0') == pygame.K_SPACE else 'ENTER'}"),
            ("reset_bindings", t("settings.reset_bindings")),
            ("back", t("settings.back")),
        ]

    def on_enter(self) -> None:
        self.selected_index = 0
        self._build_ui()

    def on_exit(self) -> None:
        if self._root_panel is not None:
            self._root_panel.kill()
            self._root_panel = None
        self._row_buttons.clear()
        self._title_label = None

    def on_resize(self, _w: int, _h: int) -> None:
        self._build_ui()

    def _build_ui(self) -> None:
        self.on_exit()
        mgr = self.ui_manager.manager
        r = self.ui_manager.rect

        self._root_panel = UIPanel(
            relative_rect=r(220, 40, 840, 640),
            starting_height=5,
            manager=mgr,
            object_id=ObjectID(class_id="@rpg_panel_gold"),
        )
        attach_ornate_corners(self._root_panel, self.ui_manager)

        self._title_label = UILabel(
            relative_rect=r(40, 12, 760, 40),
            text=t("settings.title"),
            manager=mgr,
            container=self._root_panel,
            object_id=ObjectID(class_id="@victory_header"),
        )

        rows = self._rows()
        self._row_buttons = []
        start_y = 60
        step_y = 37
        for idx, (_key, label) in enumerate(rows):
            btn = UIButton(
                relative_rect=r(60, start_y + idx * step_y, 720, 33),
                text=label,
                manager=mgr,
                container=self._root_panel,
                object_id=ObjectID(
                    class_id="@title_button_selected" if idx == self.selected_index else "@title_button"
                ),
            )
            self._row_buttons.append(btn)

    def _refresh_labels(self) -> None:
        rows = self._rows()
        for idx, (_key, label) in enumerate(rows):
            if idx < len(self._row_buttons):
                self._row_buttons[idx].set_text(label)
                set_button_selected(
                    self._row_buttons[idx],
                    idx == self.selected_index,
                    base_class="@title_button",
                    selected_class="@title_button_selected",
                )
        if self._title_label is not None:
            self._title_label.set_text(t("settings.title"))

    def _apply_audio_sync(self) -> None:
        mgr = self.session.settings_manager
        if self.music_engine is not None:
            eff_vol = mgr.effective_music_volume()
            self.music_engine.settings_manager.set_music_volume(eff_vol)
            if pygame.mixer.get_init():
                try:
                    pygame.mixer.music.set_volume(eff_vol)
                except Exception:
                    pass

    def _adjust_row(self, row_key: str, delta: int) -> None:
        mgr = self.session.settings_manager
        s = mgr.settings
        if row_key == "master_volume":
            s.master_volume = round(max(0.0, min(1.0, s.master_volume + 0.1 * delta)), 2)
        elif row_key == "music_volume":
            s.music_volume = round(max(0.0, min(1.0, s.music_volume + 0.1 * delta)), 2)
        elif row_key == "sfx_volume":
            s.sfx_volume = round(max(0.0, min(1.0, s.sfx_volume + 0.1 * delta)), 2)
        elif row_key == "voice_volume":
            s.voice_volume = round(max(0.0, min(1.0, s.voice_volume + 0.1 * delta)), 2)
        elif row_key == "language":
            new_lang = "es" if s.language == "en" else "en"
            mgr.set_language(new_lang)
        elif row_key == "difficulty":
            order = ("story", "classic", "tactical")
            cur = order.index(s.difficulty) if s.difficulty in order else 1
            s.difficulty = order[(cur + delta) % len(order)]
            self.session.difficulty = s.difficulty
        elif row_key == "combat_speed":
            s.combat_speed = 2.0 if s.combat_speed < 2.0 else 1.0
        elif row_key == "text_speed":
            order = ("normal", "fast", "instant")
            cur = order.index(s.text_speed) if s.text_speed in order else 0
            s.text_speed = order[(cur + delta) % len(order)]
        elif row_key == "skip_seen":
            s.skip_seen_dialogue = not s.skip_seen_dialogue
        elif row_key == "screen_shake":
            s.screen_shake_enabled = not s.screen_shake_enabled
        elif row_key == "high_contrast":
            s.high_contrast_elements = not s.high_contrast_elements
        elif row_key == "auto_victory":
            s.auto_victory_enabled = not s.auto_victory_enabled
        elif row_key == "remap_confirm":
            cur_key = s.input_bindings.get("button_0", pygame.K_RETURN)
            new_key = pygame.K_SPACE if cur_key == pygame.K_RETURN else pygame.K_RETURN
            s.input_bindings["button_0"] = new_key
            if self.gamepad is not None:
                self.gamepad.remap_button(0, new_key)
        elif row_key == "reset_bindings":
            s.input_bindings.clear()
            if self.gamepad is not None:
                self.gamepad.reset_bindings()
        elif row_key == "back":
            self._close()
            return

        mgr.save()
        self._apply_audio_sync()
        self._refresh_labels()

    def _close(self) -> None:
        target = getattr(self.session, "settings_return_mode", GameMode.TITLE)
        if target not in (GameMode.TITLE, GameMode.MENU, GameMode.EXPLORATION):
            target = GameMode.TITLE
        self.session.transition_to(target)

    def handle_event(self, event: pygame.event.Event) -> None:
        rows = self._rows()
        if is_ui_button_hovered(event):
            for idx, btn in enumerate(self._row_buttons):
                if event.ui_element == btn:
                    self.selected_index = idx
                    self._refresh_labels()
                    return

        if is_ui_button_pressed(event):
            for idx, btn in enumerate(self._row_buttons):
                if event.ui_element == btn:
                    self.selected_index = idx
                    self._adjust_row(rows[idx][0], 1)
                    return

        wheel = get_mouse_wheel_delta(event)
        if wheel != 0:
            self.selected_index = (self.selected_index - wheel) % len(rows)
            self._refresh_labels()
            return

        if event.type != pygame.KEYDOWN:
            return

        if event.key in (pygame.K_UP, pygame.K_w):
            self.selected_index = (self.selected_index - 1) % len(rows)
            self._refresh_labels()
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.selected_index = (self.selected_index + 1) % len(rows)
            self._refresh_labels()
        elif event.key in (pygame.K_LEFT, pygame.K_a):
            self._adjust_row(rows[self.selected_index][0], -1)
        elif event.key in (pygame.K_RIGHT, pygame.K_d, pygame.K_RETURN, pygame.K_SPACE):
            self._adjust_row(rows[self.selected_index][0], 1)
        elif event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            self._close()

    def update(self, dt: float) -> None:
        _ = dt

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill((12, 14, 24))
