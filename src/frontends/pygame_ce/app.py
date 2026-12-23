"""PygameApp window manager, display scaling pipeline, and main loop."""

from __future__ import annotations

import sys
from typing import Any

import pygame

from src.core.events import AchievementUnlockedEvent
from src.core.fsm import GameMode
from src.core.i18n import t, t_achievement_title
from src.core.session import GameSession
from src.frontends.pygame_ce.input_handler import GamepadManager
from src.frontends.pygame_ce.music_engine import DynamicMusicEngine
from src.frontends.pygame_ce.sfx_engine import SfxEngine
from src.frontends.pygame_ce.ui_manager import GameUIManager
from src.frontends.pygame_ce.views.combat_view import CombatView
from src.frontends.pygame_ce.views.dialogue_view import DialogueView
from src.frontends.pygame_ce.views.exploration_view import ExplorationView
from src.frontends.pygame_ce.views.forge_view import ForgeView
from src.frontends.pygame_ce.views.menu_view import MenuView
from src.frontends.pygame_ce.views.party_view import PartyView
from src.frontends.pygame_ce.views.settings_view import SettingsView
from src.frontends.pygame_ce.views.shop_view import ShopView
from src.frontends.pygame_ce.views.title_view import TitleView

CANVAS_WIDTH = 640
CANVAS_HEIGHT = 360
DEFAULT_WINDOW_WIDTH = 1280
DEFAULT_WINDOW_HEIGHT = 720


class PygameApp:
    """Main application manager for The Rise of Aethelgard."""

    def __init__(
        self,
        session: GameSession | None = None,
        music_engine: DynamicMusicEngine | None = None,
        headless: bool = False,
    ) -> None:
        self.headless = headless
        if not pygame.get_init():
            pygame.init()
        if not pygame.font.get_init():
            pygame.font.init()

        self.session = session or GameSession()
        self.music_engine = music_engine or DynamicMusicEngine()

        self.canvas = pygame.Surface((CANVAS_WIDTH, CANVAS_HEIGHT))
        self.window_width = DEFAULT_WINDOW_WIDTH
        self.window_height = DEFAULT_WINDOW_HEIGHT
        self.is_fullscreen = False

        if not self.headless:
            from src.core.config import is_demo_build

            caption = "The Rise of Aethelgard (Demo)" if is_demo_build() else "The Rise of Aethelgard"
            pygame.display.set_caption(caption)
            self.screen = pygame.display.set_mode(
                (self.window_width, self.window_height),
                pygame.RESIZABLE,
            )
        else:
            self.screen = pygame.Surface((self.window_width, self.window_height))

        self.clock = pygame.time.Clock()
        self.is_running = True
        self.ui_manager = GameUIManager((self.window_width, self.window_height))
        self.gamepad = GamepadManager(enabled=not self.headless)
        self.gamepad.apply_custom_bindings(self.session.settings_manager.settings.input_bindings)
        self.sfx_engine = SfxEngine(
            self.session.event_bus,
            self.session.settings_manager,
            enabled=not self.headless,
        )

        # Views
        self.views: dict[GameMode, Any] = {
            GameMode.TITLE: TitleView(self.session, self.music_engine, CANVAS_WIDTH, CANVAS_HEIGHT, ui_manager=self.ui_manager, gamepad=self.gamepad),
            GameMode.EXPLORATION: ExplorationView(
                self.session,
                self.music_engine,
                CANVAS_WIDTH,
                CANVAS_HEIGHT,
                ui_manager=self.ui_manager,
                gamepad=self.gamepad,
            ),
            GameMode.COMBAT: CombatView(self.session, self.music_engine, CANVAS_WIDTH, CANVAS_HEIGHT, ui_manager=self.ui_manager, gamepad=self.gamepad),
            GameMode.MENU: MenuView(self.session, self.music_engine, CANVAS_WIDTH, CANVAS_HEIGHT, ui_manager=self.ui_manager, gamepad=self.gamepad),
            GameMode.PARTY: PartyView(self.session, self.music_engine, CANVAS_WIDTH, CANVAS_HEIGHT, ui_manager=self.ui_manager),
            GameMode.SHOP: ShopView(self.session, self.music_engine, CANVAS_WIDTH, CANVAS_HEIGHT, ui_manager=self.ui_manager, gamepad=self.gamepad),
            GameMode.DIALOGUE: DialogueView(self.session, self.music_engine, CANVAS_WIDTH, CANVAS_HEIGHT, ui_manager=self.ui_manager, gamepad=self.gamepad),
            GameMode.SETTINGS: SettingsView(self.session, self.music_engine, CANVAS_WIDTH, CANVAS_HEIGHT, ui_manager=self.ui_manager, gamepad=self.gamepad),
            GameMode.FORGE: ForgeView(self.session, self.music_engine, CANVAS_WIDTH, CANVAS_HEIGHT, ui_manager=self.ui_manager, gamepad=self.gamepad),
        }
        self.active_mode = self.session.current_mode
        self._achievement_toasts: list[tuple[str, str]] = []
        self._active_achievement_toast: tuple[str, str] | None = None
        self._achievement_toast_timer: float = 0.0
        self._achievement_toast_rect: pygame.Rect | None = None
        self.session.event_bus.subscribe(AchievementUnlockedEvent, self._on_achievement_unlocked)
        self._get_active_view().on_enter()

    def _on_achievement_unlocked(self, event: AchievementUnlockedEvent) -> None:
        title = t_achievement_title(event.achievement_id, event.title)
        self._achievement_toasts.append((t("achievement.unlocked_banner"), title))

    def _get_active_view(self) -> Any:
        return self.views.get(self.session.current_mode, self.views[GameMode.TITLE])

    def toggle_fullscreen(self) -> None:
        if self.headless:
            return
        self.is_fullscreen = not self.is_fullscreen
        flags = pygame.FULLSCREEN if self.is_fullscreen else pygame.RESIZABLE
        size = (0, 0) if self.is_fullscreen else (self.window_width, self.window_height)
        self.screen = pygame.display.set_mode(size, flags)
        w, h = self.screen.get_size()
        self.ui_manager.set_window_size(w, h)
        active = self._get_active_view()
        if hasattr(active, "on_resize"):
            active.on_resize(w, h)

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.is_running = False
                return

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F11:
                    self.toggle_fullscreen()
                    continue

            if event.type == pygame.VIDEORESIZE and not self.is_fullscreen:
                self.window_width, self.window_height = event.w, event.h
                self.screen = pygame.display.set_mode(
                    (self.window_width, self.window_height), pygame.RESIZABLE
                )
                self.ui_manager.set_window_size(self.window_width, self.window_height)
                active = self._get_active_view()
                if hasattr(active, "on_resize"):
                    active.on_resize(self.window_width, self.window_height)

            synth_events = self.gamepad.translate_event(event)
            self.ui_manager.process_event(event)
            # Delegate to active view
            self._get_active_view().handle_event(event)
            for se in synth_events:
                self.ui_manager.process_event(se)
                self._get_active_view().handle_event(se)

    def update(self, dt: float) -> None:
        # Check if mode switched
        if self.session.current_mode != self.active_mode:
            prev_view = self.views.get(self.active_mode)
            if prev_view and hasattr(prev_view, "on_exit"):
                prev_view.on_exit()

            self.active_mode = self.session.current_mode
            if self.active_mode == GameMode.DIALOGUE:
                tree_id = getattr(self.session, "pending_dialogue_id", None) or "prologue_intro"
                self.views[GameMode.DIALOGUE].start_dialogue(tree_id)
                self.session.pending_dialogue_id = None
            elif self.active_mode in self.views:
                self.views[self.active_mode].on_enter()

        for se in self.gamepad.update_repeat(dt):
            self.ui_manager.process_event(se)
            self._get_active_view().handle_event(se)

        self._get_active_view().update(dt)
        self.ui_manager.update(dt)
        if self._achievement_toast_timer > 0.0:
            self._achievement_toast_timer = max(0.0, self._achievement_toast_timer - dt)
            if self._achievement_toast_timer == 0.0:
                self._active_achievement_toast = None
        if self._active_achievement_toast is None and self._achievement_toasts:
            self._active_achievement_toast = self._achievement_toasts.pop(0)
            self._achievement_toast_timer = 3.5

    def draw(self) -> None:
        self.canvas.fill((12, 14, 24))
        # If in dialogue mode, render exploration backdrop beneath dialogue window
        if self.session.current_mode == GameMode.DIALOGUE:
            self.views[GameMode.EXPLORATION].draw(self.canvas)
            self.views[GameMode.DIALOGUE].draw(self.canvas)
        else:
            self._get_active_view().draw(self.canvas)

        # Scale canvas to screen preserving aspect ratio with letterboxing if needed
        screen_w, screen_h = self.screen.get_size()
        scale = min(screen_w / CANVAS_WIDTH, screen_h / CANVAS_HEIGHT)
        scaled_w = int(CANVAS_WIDTH * scale)
        scaled_h = int(CANVAS_HEIGHT * scale)

        scaled_canvas = pygame.transform.scale(self.canvas, (scaled_w, scaled_h))
        dest_x = (screen_w - scaled_w) // 2
        dest_y = (screen_h - scaled_h) // 2

        self.screen.fill((0, 0, 0))
        self.screen.blit(scaled_canvas, (dest_x, dest_y))

        active_view = self._get_active_view()
        if hasattr(active_view, "draw_screen_overlay"):
            active_view.draw_screen_overlay(self.screen)

        self.ui_manager.draw(self.screen)
        self._draw_achievement_toast()

        if not self.headless:
            pygame.display.flip()

    def _draw_achievement_toast(self) -> None:
        if self._active_achievement_toast is None:
            self._achievement_toast_rect = None
            return
        header, title = self._active_achievement_toast
        sw, sh = self.screen.get_size()
        sx = sw / 1280.0
        sy = sh / 720.0
        font_hdr = pygame.font.SysFont("arial", max(10, int(round(12 * sy))), bold=True)
        font_ttl = pygame.font.SysFont("arial", max(13, int(round(15 * sy))), bold=True)
        hdr_surf = font_hdr.render(header, True, (224, 184, 84))
        ttl_surf = font_ttl.render(title, True, (240, 242, 248))
        box_w = max(int(round(300 * sx)), max(hdr_surf.get_width(), ttl_surf.get_width()) + int(round(28 * sx)))
        box_h = max(48, int(round(54 * sy)))
        box_x = sw - box_w - int(round(16 * sx))
        if self.session.current_mode == GameMode.EXPLORATION:
            box_y = int(round(172 * sy))
        elif self.session.current_mode == GameMode.COMBAT:
            box_y = int(round(104 * sy))
        else:
            box_y = sh - box_h - int(round(62 * sy))
        box = pygame.Rect(box_x, box_y, box_w, box_h)
        self._achievement_toast_rect = box
        pygame.draw.rect(self.screen, (18, 22, 36), box, border_radius=6)
        pygame.draw.rect(self.screen, (224, 184, 84), box, width=2, border_radius=6)
        self.screen.blit(hdr_surf, (box.x + 12, box.y + 8))
        self.screen.blit(ttl_surf, (box.x + 12, box.y + 26))

    def run(self) -> None:
        """Run application game loop at 60 FPS."""
        while self.is_running:
            dt = self.clock.tick(60) / 1000.0
            dt = min(0.05, dt)  # Cap large delta time spikes
            self.handle_events()
            self.update(dt)
            self.draw()

        pygame.quit()
        sys.exit()
