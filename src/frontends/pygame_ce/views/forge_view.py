"""Forge view for upgrading weapons/armor (+1..+3) and crafting/socketing Runes."""

from __future__ import annotations

import html
from typing import TYPE_CHECKING, Any

import pygame
from pygame_gui.core import ObjectID
from pygame_gui.elements import (
    UIButton,
    UILabel,
    UIPanel,
    UIScrollingContainer,
    UITextBox,
)

from src.core.fsm import GameMode
from src.data.items import ITEM_REGISTRY, ItemType
from src.entities.character import UPGRADE_STAT_MULTIPLIERS
from src.frontends.pygame_ce.input_handler import (
    get_mouse_wheel_delta,
    is_ui_button_hovered,
    is_ui_button_pressed,
)
from src.frontends.pygame_ce.music_engine import DynamicMusicEngine
from src.frontends.pygame_ce.ui_manager import (
    GameUIManager,
    attach_ornate_corners,
    ensure_row_visible,
    set_button_selected,
    set_fitted_text,
)
from src.systems.shop.forge_system import (
    MAX_UPGRADE_LEVEL,
    RUNE_CRAFT_RECIPES,
    UPGRADE_TIER_COSTS,
    ForgeSystem,
)

if TYPE_CHECKING:
    from src.core.session import GameSession


class ForgeView:
    """Interactive blacksmith forge overlay supporting Gear Upgrades, Rune Crafting, and Socketing."""

    MODES = ("UPGRADE", "CRAFT", "SOCKET")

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

        self.mode_idx = 0
        self.selected_idx = 0
        self.status_message = ""
        self.rune_picking = False
        self.rune_picker_index = 0
        self._rune_picker_target: tuple[str, str] | None = None

        self._root_panel: UIPanel | None = None
        self._scroll: UIScrollingContainer | None = None
        self._scroll_y: float = 0.0
        self._detail_box: UITextBox | None = None
        self._status_label: UILabel | None = None
        self._tab_buttons: list[UIButton] = []
        self._list_buttons: list[tuple[UIButton, str]] = []
        self._picker_panel: UIPanel | None = None
        self._rune_picker_buttons: list[tuple[UIButton, str | None]] = []

    def on_enter(self) -> None:
        self.mode_idx = 0
        self.selected_idx = 0
        self._scroll_y = 0.0
        self.rune_picking = False
        self.rune_picker_index = 0
        self._rune_picker_target = None
        self.status_message = "[Q/E] Switch Tab  •  [ENTER] Forge  •  [ESC] Back"
        self._build_ui()

    def on_exit(self) -> None:
        if self._picker_panel is not None:
            self._picker_panel.kill()
            self._picker_panel = None
        if self._root_panel is not None:
            self._root_panel.kill()
            self._root_panel = None
        self._scroll = None
        self._detail_box = None
        self._status_label = None
        self._tab_buttons.clear()
        self._list_buttons.clear()
        self._rune_picker_buttons.clear()

    def _get_entries(self) -> list[tuple[str, str]]:
        mode = self.MODES[self.mode_idx]
        party = self.session.party
        if mode == "UPGRADE":
            seen: set[str] = set()
            entries: list[tuple[str, str]] = []
            for m in party.active_members + party.reserve_members:
                for eq_id in (m.equipment.weapon, m.equipment.armor):
                    if eq_id and eq_id not in seen and eq_id in ITEM_REGISTRY:
                        seen.add(eq_id)
                        lvl = party.equipment_upgrades.get(eq_id, 0)
                        name = ITEM_REGISTRY[eq_id].name
                        tag = f"+{lvl}" if lvl < MAX_UPGRADE_LEVEL else "MAX"
                        entries.append((eq_id, f"{name} [{tag}]"))
            for it_id, qty in party.inventory.items():
                if qty > 0 and it_id not in seen and it_id in ITEM_REGISTRY:
                    it_def = ITEM_REGISTRY[it_id]
                    if it_def.item_type in (ItemType.WEAPON, ItemType.ARMOR):
                        seen.add(it_id)
                        lvl = party.equipment_upgrades.get(it_id, 0)
                        tag = f"+{lvl}" if lvl < MAX_UPGRADE_LEVEL else "MAX"
                        entries.append((it_id, f"{it_def.name} [{tag}]"))
            return entries

        if mode == "CRAFT":
            out: list[tuple[str, str]] = []
            for rune_id, (gold, mats) in RUNE_CRAFT_RECIPES.items():
                name = ITEM_REGISTRY[rune_id].name
                mat_txt = ", ".join(f"{q}x {k.replace('_', ' ').title()}" for k, q in mats.items())
                out.append((rune_id, f"{name} — {gold}G ({mat_txt})"))
            return out

        out_sock: list[tuple[str, str]] = []
        for m in party.active_members + party.reserve_members:
            wr = ITEM_REGISTRY[m.equipment.weapon_rune].name if m.equipment.weapon_rune in ITEM_REGISTRY else "None"
            ar = ITEM_REGISTRY[m.equipment.armor_rune].name if m.equipment.armor_rune in ITEM_REGISTRY else "None"
            out_sock.append((f"{m.id}:weapon", f"{m.name} Weapon: {wr}"))
            out_sock.append((f"{m.id}:armor", f"{m.name} Armor: {ar}"))
        return out_sock

    def _format_detail_html(self, eid: str) -> str:
        mode = self.MODES[self.mode_idx]
        party = self.session.party
        if mode == "UPGRADE":
            it_def = ITEM_REGISTRY.get(eid)
            if not it_def:
                return ""
            lvl = int(party.equipment_upgrades.get(eid, 0))
            if lvl >= MAX_UPGRADE_LEVEL:
                return f"<b><font color='#FFE078'>{html.escape(it_def.name)}</font></b><br><br>Already at MAX rank (+{MAX_UPGRADE_LEVEL})."
            next_lvl = lvl + 1
            gold_cost, mat_pool, mat_qty = UPGRADE_TIER_COSTS[next_lvl]
            pct = int(round((UPGRADE_STAT_MULTIPLIERS[next_lvl] - 1.0) * 100))
            ok, reason = ForgeSystem.can_upgrade_equipment(party, eid)
            mat_lines = "<br>".join(
                f"• {ITEM_REGISTRY[m].name if m in ITEM_REGISTRY else m}: {party.inventory.get(m, 0)}"
                for m in mat_pool
            )
            col = "#78F08C" if ok else "#EB7878"
            return (
                f"<b><font color='#FFE078'>{html.escape(it_def.name)}</font></b> (+{lvl} → +{next_lvl})<br>"
                f"Stat Bonus: +{pct}%<br>"
                f"Cost: {gold_cost} G + {mat_qty} tier-{next_lvl} materials<br><br>"
                f"<b>Accepted Materials:</b><br>{mat_lines}<br><br>"
                f"<font color='{col}'>{html.escape(reason)}</font>"
            )
        if mode == "CRAFT":
            it_def = ITEM_REGISTRY.get(eid)
            gold_cost, mats = RUNE_CRAFT_RECIPES[eid]
            ok, reason = ForgeSystem.can_craft_rune(party, eid)
            mat_lines = "<br>".join(
                f"• {ITEM_REGISTRY[m].name if m in ITEM_REGISTRY else m}: {party.inventory.get(m, 0)}/{q}"
                for m, q in mats.items()
            )
            col = "#78F08C" if ok else "#EB7878"
            return (
                f"<b><font color='#FFE078'>{html.escape(it_def.name if it_def else eid)}</font></b><br>"
                f"Slot: {html.escape((it_def.rune_slot or 'any').title() if it_def else '')}<br>"
                f"Cost: {gold_cost} G<br><br>{mat_lines}<br><br>"
                f"<font color='{col}'>{html.escape(reason)}</font>"
            )
        cid, slot = eid.split(":", 1)
        char = next((m for m in party.active_members + party.reserve_members if m.id == cid), None)
        cur_id = getattr(char.equipment, f"{slot}_rune", None) if char else None
        cur_name = ITEM_REGISTRY[cur_id].name if cur_id in ITEM_REGISTRY else "None"
        return (
            f"<b><font color='#FFE078'>{html.escape(char.name if char else cid)} — {slot.title()} Rune</font></b><br><br>"
            f"Equipped: {html.escape(cur_name)}<br><br>"
            "Press [ENTER] to choose a compatible rune from inventory or unequip."
        )

    def _build_ui(self) -> None:
        self.on_exit()
        mgr = self.ui_manager.manager
        r = self.ui_manager.rect

        self._root_panel = UIPanel(
            relative_rect=r(60, 40, 1160, 640),
            starting_height=5,
            manager=mgr,
            object_id=ObjectID(class_id="@rpg_panel_gold"),
        )
        attach_ornate_corners(self._root_panel, self.ui_manager)

        mode_name = self.MODES[self.mode_idx]
        UILabel(
            relative_rect=r(36, 16, 720, 38),
            text=f"BLACKSMITH FORGE — {mode_name}  ({self.session.party.gold} G)",
            manager=mgr,
            container=self._root_panel,
            object_id=ObjectID(class_id="@header_label"),
        )

        from src.core.i18n import t_or

        tab_labels = (
            t_or("forge.tab.upgrade", "Upgrade"),
            t_or("forge.tab.craft", "Craft Rune"),
            t_or("forge.tab.socket", "Socket Rune"),
        )
        for t_idx, t_lbl in enumerate(tab_labels):
            btn = UIButton(
                relative_rect=r(36 + t_idx * 170, 62, 160, 36),
                text=t_lbl,
                manager=mgr,
                container=self._root_panel,
                object_id=ObjectID(class_id="@rpg_tab_active" if t_idx == self.mode_idx else "@rpg_tab"),
            )
            self._tab_buttons.append(btn)

        entries = self._get_entries()
        scroll_rect = r(36, 110, 640, 456)
        self._scroll = UIScrollingContainer(
            relative_rect=scroll_rect,
            manager=mgr,
            container=self._root_panel,
            allow_scroll_x=False,
        )
        row_h = 44
        if entries:
            self.selected_idx = min(self.selected_idx, len(entries) - 1)
            total_h = r(0, 0, 1, max(448, len(entries) * row_h + 12)).height
            self._scroll.set_scrollable_area_dimensions((max(100, scroll_rect.width - 28), total_h))
            for idx, (eid, label) in enumerate(entries):
                is_sel = idx == self.selected_idx
                btn = UIButton(
                    relative_rect=r(4, 4 + idx * row_h, 600, 38),
                    text="",
                    manager=mgr,
                    container=self._scroll,
                    object_id=ObjectID(class_id="@rpg_button_selected" if is_sel else "@rpg_button"),
                )
                set_fitted_text(btn, f"{'> ' if is_sel else '  '}{label}")
                self._list_buttons.append((btn, eid))
            row_rect = r(4, 4 + self.selected_idx * row_h, 600, 38)
            self._scroll_y = ensure_row_visible(
                self._scroll, float(row_rect.top), float(row_rect.bottom + 8), prev_scroll_y=self._scroll_y
            )
            detail_html = self._format_detail_html(entries[self.selected_idx][0])
        else:
            detail_html = "No entries available."

        self._detail_box = UITextBox(
            html_text=detail_html,
            relative_rect=r(692, 110, 432, 456),
            manager=mgr,
            container=self._root_panel,
            object_id=ObjectID(class_id="@rpg_textbox_clean"),
        )

        self._status_label = UILabel(
            relative_rect=r(36, 580, 1088, 38),
            text="",
            manager=mgr,
            container=self._root_panel,
            object_id=ObjectID(class_id="@centered_sub_header_label"),
        )
        set_fitted_text(self._status_label, self.status_message)

        if self.rune_picking and self._rune_picker_target is not None:
            self._build_rune_picker(mgr, r)

    def _build_rune_picker(self, mgr, r) -> None:
        assert self._rune_picker_target is not None
        cid, slot = self._rune_picker_target
        party = self.session.party
        avail: list[str | None] = [None] + [
            it_id
            for it_id, qty in party.inventory.items()
            if qty > 0
            and it_id in ITEM_REGISTRY
            and ITEM_REGISTRY[it_id].item_type == ItemType.RUNE
            and ITEM_REGISTRY[it_id].rune_slot == slot
        ]
        self.rune_picker_index = min(self.rune_picker_index, len(avail) - 1)
        self._picker_panel = UIPanel(
            relative_rect=r(340, 160, 600, 380),
            starting_height=20,
            manager=mgr,
            object_id=ObjectID(class_id="@rpg_panel_gold"),
        )
        attach_ornate_corners(self._picker_panel, self.ui_manager, starting_height=21)
        UILabel(
            relative_rect=r(24, 14, 552, 32),
            text=f"Select {slot.title()} Rune ({cid.title()})",
            manager=mgr,
            container=self._picker_panel,
            object_id=ObjectID(class_id="@header_label"),
        )
        for idx, rid in enumerate(avail[:6]):
            lbl = "[Unequip Rune]" if rid is None else f"{ITEM_REGISTRY[rid].name} (x{party.inventory.get(rid, 0)})"
            is_sel = idx == self.rune_picker_index
            btn = UIButton(
                relative_rect=r(32, 60 + idx * 46, 536, 40),
                text=f"{'> ' if is_sel else '  '}{lbl}",
                manager=mgr,
                container=self._picker_panel,
                object_id=ObjectID(class_id="@rpg_button_selected" if is_sel else "@rpg_button"),
            )
            self._rune_picker_buttons.append((btn, rid))

    def _execute_selection(self) -> None:
        entries = self._get_entries()
        if not entries:
            return
        eid = entries[self.selected_idx % len(entries)][0]
        mode = self.MODES[self.mode_idx]
        party = self.session.party

        if mode == "UPGRADE":
            res = ForgeSystem.upgrade_equipment(party, eid)
            self.session.equipment_upgrades = dict(party.equipment_upgrades)
            self.status_message = res.message
        elif mode == "CRAFT":
            res = ForgeSystem.craft_rune(party, eid)
            self.status_message = res.message
        else:
            cid, slot = eid.split(":", 1)
            self._rune_picker_target = (cid, slot)
            self.rune_picking = True
            self.rune_picker_index = 0
            self._build_ui()
            return
        from src.systems.achievements import AchievementManager

        AchievementManager.evaluate_session(self.session)
        self._build_ui()

    def _confirm_rune_pick(self) -> None:
        if not self._rune_picker_buttons or self._rune_picker_target is None:
            self.rune_picking = False
            self._build_ui()
            return
        cid, slot = self._rune_picker_target
        party = self.session.party
        char = next((m for m in party.active_members + party.reserve_members if m.id == cid), None)
        chosen = self._rune_picker_buttons[self.rune_picker_index][1]
        if char is not None:
            res = ForgeSystem.socket_rune(party, char, slot, chosen)
            self.status_message = res.message
            from src.systems.achievements import AchievementManager

            AchievementManager.evaluate_session(self.session)
        self.rune_picking = False
        self._rune_picker_target = None
        self._build_ui()

    def _close(self) -> None:
        prev = self.session.fsm.previous_mode
        target = prev if prev in (GameMode.SHOP, GameMode.EXPLORATION) else GameMode.EXPLORATION
        self.session.transition_to(target)

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.rune_picking:
            if is_ui_button_pressed(event):
                for idx, (btn, _rid) in enumerate(self._rune_picker_buttons):
                    if event.ui_element == btn:
                        self.rune_picker_index = idx
                        self._confirm_rune_pick()
                        return
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    self.rune_picking = False
                    self._rune_picker_target = None
                    self._build_ui()
                elif event.key in (pygame.K_UP, pygame.K_w) and self._rune_picker_buttons:
                    self.rune_picker_index = (self.rune_picker_index - 1) % len(self._rune_picker_buttons)
                    self._build_ui()
                elif event.key in (pygame.K_DOWN, pygame.K_s) and self._rune_picker_buttons:
                    self.rune_picker_index = (self.rune_picker_index + 1) % len(self._rune_picker_buttons)
                    self._build_ui()
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self._confirm_rune_pick()
            return

        entries = self._get_entries()
        if is_ui_button_hovered(event):
            for idx, (btn, _eid) in enumerate(self._list_buttons):
                if event.ui_element == btn:
                    self.selected_idx = idx
                    for b_idx, (b, _) in enumerate(self._list_buttons):
                        set_button_selected(b, b_idx == idx)
                    return

        if is_ui_button_pressed(event):
            for t_idx, btn in enumerate(self._tab_buttons):
                if event.ui_element == btn:
                    self.mode_idx = t_idx
                    self.selected_idx = 0
                    self._scroll_y = 0.0
                    self._build_ui()
                    return
            for idx, (btn, _eid) in enumerate(self._list_buttons):
                if event.ui_element == btn:
                    self.selected_idx = idx
                    self._execute_selection()
                    return

        wheel = get_mouse_wheel_delta(event)
        if wheel != 0 and entries:
            self.selected_idx = (self.selected_idx - wheel) % len(entries)
            self._build_ui()
            return

        if event.type != pygame.KEYDOWN:
            return
        if event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            self._close()
        elif event.key == pygame.K_q:
            self.mode_idx = (self.mode_idx - 1) % len(self.MODES)
            self.selected_idx = 0
            self._scroll_y = 0.0
            self._build_ui()
        elif event.key == pygame.K_e:
            self.mode_idx = (self.mode_idx + 1) % len(self.MODES)
            self.selected_idx = 0
            self._scroll_y = 0.0
            self._build_ui()
        elif event.key in (pygame.K_UP, pygame.K_w) and entries:
            self.selected_idx = (self.selected_idx - 1) % len(entries)
            self._build_ui()
        elif event.key in (pygame.K_DOWN, pygame.K_s) and entries:
            self.selected_idx = (self.selected_idx + 1) % len(entries)
            self._build_ui()
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            self._execute_selection()

    def update(self, dt: float) -> None:
        _ = dt

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill((12, 14, 24))
