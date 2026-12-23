"""Interactive Kingdom Codex modal: Bestiary with EnemyTribe filter + Story Recap."""

from __future__ import annotations

import html
from collections.abc import Callable
from typing import TYPE_CHECKING

import pygame
from pygame_gui.core import ObjectID
from pygame_gui.elements import UIButton, UILabel, UIPanel, UIScrollingContainer, UITextBox

from src.frontends.pygame_ce.input_handler import (
    get_mouse_wheel_delta,
    is_ui_button_hovered,
    is_ui_button_pressed,
)
from src.frontends.pygame_ce.ui_manager import (
    GameUIManager,
    attach_ornate_corners,
    ensure_row_visible,
    set_button_selected,
    set_fitted_text,
)
from src.systems.codex.codex_service import BestiaryEntry, CodexService

if TYPE_CHECKING:
    from src.core.session import GameSession


class CodexModal:
    """Modal overlay for browsing discovered enemies by tribe and reviewing Story Recap."""

    TRIBE_FILTERS: tuple[str, ...] = ("ALL", "ASTRAL_VOID", "BLIGHT", "HUMAN", "BEAST", "CONSTRUCT")

    def __init__(
        self,
        session: GameSession,
        ui_manager: GameUIManager,
        on_close: Callable[[], None],
    ) -> None:
        self.session = session
        self.ui_manager = ui_manager
        self.on_close = on_close

        self.view_mode: str = "BESTIARY"  # "BESTIARY" | "RECAP"
        self.tribe_idx: int = 0
        self.entry_idx: int = 0
        self.last_detail_html: str = ""

        self._panel: UIPanel | None = None
        self._scroll: UIScrollingContainer | None = None
        self._scroll_y: float = 0.0
        self._tab_buttons: list[UIButton] = []
        self._tribe_buttons: list[UIButton] = []
        self._entry_buttons: list[UIButton] = []
        self._close_btn: UIButton | None = None
        self._detail_box: UITextBox | None = None

        self._rebuild_ui()

    def _filtered_entries(self) -> list[BestiaryEntry]:
        entries = CodexService.get_bestiary_entries(self.session)
        flt = self.TRIBE_FILTERS[self.tribe_idx]
        if flt == "ALL":
            return entries
        return [e for e in entries if e.tribe.name == flt]

    def kill(self) -> None:
        if self._panel is not None:
            self._panel.kill()
            self._panel = None
        self._scroll = None
        self._tab_buttons.clear()
        self._tribe_buttons.clear()
        self._entry_buttons.clear()
        self._close_btn = None
        self._detail_box = None

    def _rebuild_ui(self) -> None:
        self.kill()
        mgr = self.ui_manager.manager
        r = self.ui_manager.rect

        self._panel = UIPanel(
            relative_rect=r(100, 60, 1080, 600),
            starting_height=20,
            manager=mgr,
            object_id=ObjectID(class_id="@rpg_panel_gold"),
        )
        attach_ornate_corners(self._panel, self.ui_manager, starting_height=21)

        seen, total = CodexService.get_completion_summary(self.session)
        UILabel(
            relative_rect=r(28, 14, 820, 34),
            text=f"KINGDOM CODEX  •  Bestiary: {seen}/{total} Discovered",
            manager=mgr,
            container=self._panel,
            object_id=ObjectID(class_id="@header_label"),
        )
        self._close_btn = UIButton(
            relative_rect=r(900, 14, 150, 34),
            text="[ESC] Close",
            manager=mgr,
            container=self._panel,
            object_id=ObjectID(class_id="@rpg_button"),
        )

        for idx, (mode_id, lbl) in enumerate((("BESTIARY", "Bestiary"), ("RECAP", "Story Recap"))):
            btn = UIButton(
                relative_rect=r(28 + idx * 170, 56, 160, 34),
                text=lbl,
                manager=mgr,
                container=self._panel,
                object_id=ObjectID(
                    class_id="@rpg_tab_active" if self.view_mode == mode_id else "@rpg_tab"
                ),
            )
            self._tab_buttons.append(btn)

        if self.view_mode == "BESTIARY":
            self._build_bestiary(mgr, r)
        else:
            self._build_recap(mgr, r)

    def _build_bestiary(self, mgr, r) -> None:
        for idx, flt in enumerate(self.TRIBE_FILTERS):
            lbl = "All" if flt == "ALL" else flt.replace("_", " ").title()
            btn = UIButton(
                relative_rect=r(28 + idx * 168, 98, 160, 30),
                text=lbl,
                manager=mgr,
                container=self._panel,
                object_id=ObjectID(
                    class_id="@rpg_button_selected" if idx == self.tribe_idx else "@rpg_button"
                ),
            )
            self._tribe_buttons.append(btn)

        entries = self._filtered_entries()
        scroll_rect = r(28, 138, 460, 434)
        self._scroll = UIScrollingContainer(
            relative_rect=scroll_rect,
            manager=mgr,
            container=self._panel,
            allow_scroll_x=False,
        )
        row_h = 42
        if entries:
            self.entry_idx = min(self.entry_idx, len(entries) - 1)
            total_h = r(0, 0, 1, max(426, len(entries) * row_h + 8)).height
            self._scroll.set_scrollable_area_dimensions((432, total_h))
            for idx, entry in enumerate(entries):
                is_sel = idx == self.entry_idx
                btn = UIButton(
                    relative_rect=r(4, 4 + idx * row_h, 424, 36),
                    text="",
                    manager=mgr,
                    container=self._scroll,
                    object_id=ObjectID(class_id="@rpg_button_selected" if is_sel else "@rpg_button"),
                )
                set_fitted_text(btn, f"{'> ' if is_sel else '  '}{entry.name} [{entry.tribe.name}]")
                self._entry_buttons.append(btn)
            row_rect = r(4, 4 + self.entry_idx * row_h, 424, 36)
            self._scroll_y = ensure_row_visible(
                self._scroll, float(row_rect.top), float(row_rect.bottom + 8), prev_scroll_y=self._scroll_y
            )
            sel = entries[self.entry_idx]
            weak_txt = ", ".join(sel.known_weaknesses) if sel.known_weaknesses else "Unknown"
            res_txt = ", ".join(sel.known_resistances) if sel.known_resistances else "None recorded"
            drop_txt = ", ".join(d.replace("_", " ").title() for d in sel.drops) if sel.drops else "None"
            self.last_detail_html = (
                f"<b><font color='#FFE078'>{html.escape(sel.name)}</font></b><br>"
                f"Tribe: {html.escape(sel.tribe.name)} | Tier: {html.escape(sel.tier.name)}<br>"
                f"Seen: {sel.seen_count} | Defeated: {sel.defeated_count}<br><br>"
                f"<b>Weaknesses:</b> {html.escape(weak_txt)}<br>"
                f"<b>Resistances:</b> {html.escape(res_txt)}<br>"
                f"<b>Drops:</b> {html.escape(drop_txt)}<br><br>"
                f"{html.escape(sel.description)}"
            )
        else:
            self.last_detail_html = "No enemies recorded in this category yet."

        self._detail_box = UITextBox(
            html_text=self.last_detail_html,
            relative_rect=r(504, 138, 548, 434),
            manager=mgr,
            container=self._panel,
            object_id=ObjectID(class_id="@rpg_textbox_clean"),
        )

    def _build_recap(self, mgr, r) -> None:
        heading, summary = CodexService.build_story_recap(self.session)
        seen, total = CodexService.get_completion_summary(self.session)
        completed_q = len(self.session.quest_manager.completed_quests)
        bonds = len(self.session.party.astral_bonds) // 2
        self.last_detail_html = (
            f"<b><font color='#FFE078'>{html.escape(heading)}</font></b><br><br>"
            f"{html.escape(summary)}<br><br>"
            f"<b>Chronicle Progress:</b><br>"
            f"• Bestiary: {seen}/{total} enemies<br>"
            f"• Completed Quests: {completed_q}<br>"
            f"• Astral Bonds Sealed: {bonds}"
        )
        self._detail_box = UITextBox(
            html_text=self.last_detail_html,
            relative_rect=r(28, 106, 1024, 466),
            manager=mgr,
            container=self._panel,
            object_id=ObjectID(class_id="@rpg_textbox_clean"),
        )

    def handle_event(self, event: pygame.event.Event) -> None:
        if is_ui_button_hovered(event):
            for idx, btn in enumerate(self._entry_buttons):
                if event.ui_element == btn:
                    self.entry_idx = idx
                    for b_i, b in enumerate(self._entry_buttons):
                        set_button_selected(b, b_i == idx)
                    return
            return

        if is_ui_button_pressed(event):
            if event.ui_element == self._close_btn:
                self.kill()
                self.on_close()
                return
            for idx, btn in enumerate(self._tab_buttons):
                if event.ui_element == btn:
                    self.view_mode = "BESTIARY" if idx == 0 else "RECAP"
                    self._rebuild_ui()
                    return
            for idx, btn in enumerate(self._tribe_buttons):
                if event.ui_element == btn:
                    self.tribe_idx = idx
                    self.entry_idx = 0
                    self._scroll_y = 0.0
                    self._rebuild_ui()
                    return
            for idx, btn in enumerate(self._entry_buttons):
                if event.ui_element == btn:
                    self.entry_idx = idx
                    self._rebuild_ui()
                    return
            return

        wheel = get_mouse_wheel_delta(event)
        entries = self._filtered_entries()
        if wheel != 0 and self.view_mode == "BESTIARY" and entries:
            self.entry_idx = (self.entry_idx - wheel) % len(entries)
            self._rebuild_ui()
            return

        if event.type != pygame.KEYDOWN:
            return
        if event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE, pygame.K_c):
            self.kill()
            self.on_close()
        elif event.key in (pygame.K_q, pygame.K_e):
            self.view_mode = "RECAP" if self.view_mode == "BESTIARY" else "BESTIARY"
            self._rebuild_ui()
        elif self.view_mode == "BESTIARY":
            if event.key in (pygame.K_LEFT, pygame.K_a):
                self.tribe_idx = (self.tribe_idx - 1) % len(self.TRIBE_FILTERS)
                self.entry_idx = 0
                self._scroll_y = 0.0
                self._rebuild_ui()
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                self.tribe_idx = (self.tribe_idx + 1) % len(self.TRIBE_FILTERS)
                self.entry_idx = 0
                self._scroll_y = 0.0
                self._rebuild_ui()
            elif event.key in (pygame.K_UP, pygame.K_w) and entries:
                self.entry_idx = (self.entry_idx - 1) % len(entries)
                self._rebuild_ui()
            elif event.key in (pygame.K_DOWN, pygame.K_s) and entries:
                self.entry_idx = (self.entry_idx + 1) % len(entries)
                self._rebuild_ui()
