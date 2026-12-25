"""Interactive Astral Weaving modal for 1-to-1 bonding and 5-SP skill fusion."""

from __future__ import annotations

import html
from collections.abc import Callable
from typing import TYPE_CHECKING

import pygame
from pygame_gui.core import ObjectID
from pygame_gui.elements import UIButton, UILabel, UIPanel, UIScrollingContainer, UITextBox

from src.data.abilities import ABILITY_REGISTRY
from src.data.story.banter_data import build_bond_seal_dialogue
from src.frontends.pygame_ce.input_handler import is_ui_button_hovered, is_ui_button_pressed
from src.frontends.pygame_ce.ui_manager import (
    GameUIManager,
    attach_ornate_corners,
    set_button_selected,
    set_fitted_text,
)
from src.systems.progression.astral_weaving import (
    ASTRAL_RESONANCE_THRESHOLD,
    FUSION_SP_COST,
    AstralWeavingService,
    synthesize_fused_ability,
)

if TYPE_CHECKING:
    from src.core.session import GameSession
    from src.entities.character import Character
    from src.systems.dialogue.dialogue_models import DialogueTree


class AstralWeavingModal:
    """Modal overlay for sealing 1-to-1 Astral Bonds and forging fused abilities."""

    def __init__(
        self,
        session: GameSession,
        ui_manager: GameUIManager,
        char: Character,
        on_close: Callable[[], None],
        on_status: Callable[[str], None],
        on_bond_dialogue: Callable[[DialogueTree], None],
    ) -> None:
        self.session = session
        self.ui_manager = ui_manager
        self.char = char
        self.on_close = on_close
        self.on_status = on_status
        self.on_bond_dialogue = on_bond_dialogue

        self.mode: str = "BOND"
        self.candidates: list[Character] = []
        self.candidate_idx: int = 0

        self.partner: Character | None = None
        self.base_abilities: list[str] = []
        self.donor_abilities: list[str] = []
        self.base_idx: int = 0
        self.donor_idx: int = 0
        self.focus_col: int = 0  # 0 = base, 1 = donor
        self.last_preview_html: str = ""

        self._panel: UIPanel | None = None
        self._bond_buttons: list[UIButton] = []
        self._base_buttons: list[UIButton] = []
        self._donor_buttons: list[UIButton] = []
        self._confirm_btn: UIButton | None = None
        self._close_btn: UIButton | None = None
        self._preview_box: UITextBox | None = None

        self._refresh_data()
        self._rebuild_ui()

    def _refresh_data(self) -> None:
        party = self.session.party
        partner_id = AstralWeavingService.get_partner_id(party, self.char.id)
        if partner_id is None:
            self.mode = "BOND"
            self.candidates = [
                m for m in party.active_members + party.reserve_members if m.id != self.char.id
            ]
            self.candidate_idx = min(self.candidate_idx, max(0, len(self.candidates) - 1))
            self.partner = None
            self.base_abilities = []
            self.donor_abilities = []
        else:
            self.mode = "FUSE"
            self.partner = next(
                (m for m in party.active_members + party.reserve_members if m.id == partner_id),
                None,
            )
            self.base_abilities = AstralWeavingService.get_eligible_abilities(self.char)
            self.donor_abilities = (
                AstralWeavingService.get_eligible_abilities(self.partner)
                if self.partner is not None
                else []
            )
            self.base_idx = min(self.base_idx, max(0, len(self.base_abilities) - 1))
            self.donor_idx = min(self.donor_idx, max(0, len(self.donor_abilities) - 1))

    def kill(self) -> None:
        if self._panel is not None:
            self._panel.kill()
            self._panel = None
        self._bond_buttons.clear()
        self._base_buttons.clear()
        self._donor_buttons.clear()
        self._confirm_btn = None
        self._close_btn = None
        self._preview_box = None

    def _rebuild_ui(self) -> None:
        self.kill()
        self._refresh_data()
        mgr = self.ui_manager.manager
        r = self.ui_manager.rect

        self._panel = UIPanel(
            relative_rect=r(120, 76, 1040, 568),
            starting_height=20,
            manager=mgr,
            object_id=ObjectID(class_id="@rpg_panel_gold"),
        )
        attach_ornate_corners(self._panel, self.ui_manager, starting_height=21)

        res_txt = f"Res: {self.char.astral_resonance}/100 (Min {ASTRAL_RESONANCE_THRESHOLD})"
        if self.mode == "BOND":
            hdr = f"ASTRAL WEAVING — SEAL 1-TO-1 BOND ({self.char.name})  •  {res_txt}"
        else:
            p_name = self.partner.name if self.partner else "?"
            hdr = f"ASTRAL WEAVING — {self.char.name} <-> {p_name}  •  {self.char.skill_points} SP  •  {res_txt}"

        hdr_lbl = UILabel(
            relative_rect=r(28, 16, 984, 34),
            text="",
            manager=mgr,
            container=self._panel,
            object_id=ObjectID(class_id="@header_label"),
        )
        set_fitted_text(hdr_lbl, hdr)

        if self.mode == "BOND":
            self._build_bond_ui(mgr, r)
        else:
            self._build_fuse_ui(mgr, r)

        self._close_btn = UIButton(
            relative_rect=r(860, 508, 150, 38),
            text="[ESC] Back",
            manager=mgr,
            container=self._panel,
            object_id=ObjectID(class_id="@rpg_button"),
        )

    def _build_bond_ui(self, mgr, r) -> None:
        if not self.candidates:
            UILabel(
                relative_rect=r(40, 80, 960, 36),
                text="No other companions in party to bond with.",
                manager=mgr,
                container=self._panel,
                object_id=ObjectID(class_id="@muted_label"),
            )
            return

        scroll = UIScrollingContainer(
            relative_rect=r(32, 66, 520, 420),
            manager=mgr,
            container=self._panel,
            allow_scroll_x=False,
        )
        scroll.set_scrollable_area_dimensions((490, max(410, len(self.candidates) * 48 + 12)))
        for idx, cand in enumerate(self.candidates):
            ok, _reason = AstralWeavingService.can_seal_bond(self.session, self.char.id, cand.id)
            tag = "Ready" if ok else "Locked"
            is_sel = idx == self.candidate_idx
            btn = UIButton(
                relative_rect=r(4, 4 + idx * 46, 480, 40),
                text=f"{'> ' if is_sel else '  '}{cand.name} (Lv.{cand.level}) [{tag}]",
                manager=mgr,
                container=scroll,
                object_id=ObjectID(class_id="@rpg_button_selected" if is_sel else "@rpg_button"),
            )
            self._bond_buttons.append(btn)

        sel = self.candidates[self.candidate_idx]
        ok, reason = AstralWeavingService.can_seal_bond(self.session, self.char.id, sel.id)
        status_col = "#78F08C" if ok else "#EB7878"
        status_txt = "Eligible" if ok else html.escape(reason)
        self.last_preview_html = (
            f"<b><font color='#FFE078'>{html.escape(self.char.name)} &lt;-&gt; "
            f"{html.escape(sel.name)}</font></b><br><br>"
            f"Status: <font color='{status_col}'>{status_txt}</font><br><br>"
            "Sealing an exclusive 1-to-1 Astral Bond unlocks skill fusion (5 SP each) "
            "for this playthrough and disables base-tree respec."
        )
        self._preview_box = UITextBox(
            html_text=self.last_preview_html,
            relative_rect=r(572, 66, 436, 420),
            manager=mgr,
            container=self._panel,
            object_id=ObjectID(class_id="@rpg_textbox_clean"),
        )
        self._confirm_btn = UIButton(
            relative_rect=r(572, 508, 260, 38),
            text="[ENTER] Seal Astral Bond",
            manager=mgr,
            container=self._panel,
            object_id=ObjectID(class_id="@rpg_button_selected" if ok else "@rpg_button"),
        )

    def _build_fuse_ui(self, mgr, r) -> None:
        UILabel(
            relative_rect=r(32, 56, 304, 28),
            text=f"{self.char.name} Base Skill",
            manager=mgr,
            container=self._panel,
            object_id=ObjectID(class_id="@sub_header_label"),
        )
        UILabel(
            relative_rect=r(352, 56, 304, 28),
            text=f"{self.partner.name if self.partner else 'Partner'} Donor Skill",
            manager=mgr,
            container=self._panel,
            object_id=ObjectID(class_id="@sub_header_label"),
        )

        left_scroll = UIScrollingContainer(
            relative_rect=r(32, 88, 304, 400),
            manager=mgr,
            container=self._panel,
            allow_scroll_x=False,
        )
        left_scroll.set_scrollable_area_dimensions((276, max(392, len(self.base_abilities) * 44 + 8)))
        for idx, ab_id in enumerate(self.base_abilities):
            ab = ABILITY_REGISTRY[ab_id]
            fused_tag = " [F]" if ab_id in self.char.fused_abilities else ""
            is_sel = idx == self.base_idx
            btn = UIButton(
                relative_rect=r(4, 4 + idx * 42, 270, 36),
                text="",
                manager=mgr,
                container=left_scroll,
                object_id=ObjectID(
                    class_id="@rpg_button_selected" if (is_sel and self.focus_col == 0) else "@rpg_button"
                ),
            )
            set_fitted_text(btn, f"{'> ' if is_sel else '  '}{ab.name}{fused_tag}")
            self._base_buttons.append(btn)

        right_scroll = UIScrollingContainer(
            relative_rect=r(352, 88, 304, 400),
            manager=mgr,
            container=self._panel,
            allow_scroll_x=False,
        )
        right_scroll.set_scrollable_area_dimensions((276, max(392, len(self.donor_abilities) * 44 + 8)))
        for idx, ab_id in enumerate(self.donor_abilities):
            ab = ABILITY_REGISTRY[ab_id]
            is_sel = idx == self.donor_idx
            btn = UIButton(
                relative_rect=r(4, 4 + idx * 42, 270, 36),
                text="",
                manager=mgr,
                container=right_scroll,
                object_id=ObjectID(
                    class_id="@rpg_button_selected" if (is_sel and self.focus_col == 1) else "@rpg_button"
                ),
            )
            set_fitted_text(btn, f"{'> ' if is_sel else '  '}{ab.name}")
            self._donor_buttons.append(btn)

        if self.base_abilities and self.donor_abilities:
            base_id = self.base_abilities[self.base_idx]
            donor_id = self.donor_abilities[self.donor_idx]
            fused = synthesize_fused_ability(ABILITY_REGISTRY[base_id], ABILITY_REGISTRY[donor_id])
            ok, reason = AstralWeavingService.can_forge_fusion(
                self.session, self.char.id, base_id, donor_id
            )
            status_col = "#78F08C" if ok else "#EB7878"
            self.last_preview_html = (
                f"<b><font color='#FFE078'>{html.escape(fused.name)}</font></b><br>"
                f"Element: {fused.element.name.title()} | MP: {fused.mp_cost}<br>"
                f"Power: {fused.power} | Scope: {fused.scope.name.replace('_', ' ').title()}<br>"
                f"Status: {fused.status_inflict or 'None'}<br><br>"
                f"<font color='{status_col}'>{html.escape(reason)}</font>"
            )
        else:
            ok = False
            self.last_preview_html = "No eligible abilities to weave."

        self._preview_box = UITextBox(
            html_text=self.last_preview_html,
            relative_rect=r(674, 88, 336, 400),
            manager=mgr,
            container=self._panel,
            object_id=ObjectID(class_id="@rpg_textbox_clean"),
        )
        self._confirm_btn = UIButton(
            relative_rect=r(572, 508, 300, 38),
            text=f"[ENTER] Forge Fusion ({FUSION_SP_COST} SP)",
            manager=mgr,
            container=self._panel,
            object_id=ObjectID(class_id="@rpg_button_selected" if ok else "@rpg_button"),
        )

    def _confirm(self) -> None:
        if self.mode == "BOND":
            if not self.candidates:
                return
            cand = self.candidates[self.candidate_idx]
            res = AstralWeavingService.seal_bond(self.session, self.char.id, cand.id)
            self.on_status(res.message)
            if res.success:
                tree = build_bond_seal_dialogue(self.char.id, self.char.name, cand.id, cand.name)
                self.kill()
                self.on_bond_dialogue(tree)
            else:
                self._rebuild_ui()
            return

        if not self.base_abilities or not self.donor_abilities:
            return
        base_id = self.base_abilities[self.base_idx]
        donor_id = self.donor_abilities[self.donor_idx]
        res = AstralWeavingService.forge_fusion(self.session, self.char.id, base_id, donor_id)
        self.on_status(res.message)
        self._rebuild_ui()

    def handle_event(self, event: pygame.event.Event) -> None:
        if is_ui_button_hovered(event):
            for idx, btn in enumerate(self._bond_buttons):
                if event.ui_element == btn:
                    self.candidate_idx = idx
                    for b_i, b in enumerate(self._bond_buttons):
                        set_button_selected(b, b_i == idx)
                    return
            return

        if is_ui_button_pressed(event):
            if event.ui_element == self._close_btn:
                self.kill()
                self.on_close()
                return
            if event.ui_element == self._confirm_btn:
                self._confirm()
                return
            for idx, btn in enumerate(self._bond_buttons):
                if event.ui_element == btn:
                    self.candidate_idx = idx
                    self._rebuild_ui()
                    return
            for idx, btn in enumerate(self._base_buttons):
                if event.ui_element == btn:
                    self.focus_col = 0
                    self.base_idx = idx
                    self._rebuild_ui()
                    return
            for idx, btn in enumerate(self._donor_buttons):
                if event.ui_element == btn:
                    self.focus_col = 1
                    self.donor_idx = idx
                    self._rebuild_ui()
                    return
            return

        if event.type != pygame.KEYDOWN:
            return

        if event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE, pygame.K_f):
            self.kill()
            self.on_close()
            return

        if self.mode == "BOND" and self.candidates:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.candidate_idx = (self.candidate_idx - 1) % len(self.candidates)
                self._rebuild_ui()
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.candidate_idx = (self.candidate_idx + 1) % len(self.candidates)
                self._rebuild_ui()
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self._confirm()
            return

        if self.mode == "FUSE":
            if event.key in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d, pygame.K_TAB):
                self.focus_col = 1 - self.focus_col
                self._rebuild_ui()
            elif event.key in (pygame.K_UP, pygame.K_w):
                if self.focus_col == 0 and self.base_abilities:
                    self.base_idx = (self.base_idx - 1) % len(self.base_abilities)
                elif self.focus_col == 1 and self.donor_abilities:
                    self.donor_idx = (self.donor_idx - 1) % len(self.donor_abilities)
                self._rebuild_ui()
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                if self.focus_col == 0 and self.base_abilities:
                    self.base_idx = (self.base_idx + 1) % len(self.base_abilities)
                elif self.focus_col == 1 and self.donor_abilities:
                    self.donor_idx = (self.donor_idx + 1) % len(self.donor_abilities)
                self._rebuild_ui()
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self._confirm()
