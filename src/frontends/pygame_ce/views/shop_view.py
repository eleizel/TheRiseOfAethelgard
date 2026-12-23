"""Shop & Armory view for buying, selling, and bulk-selling junk materials."""

from __future__ import annotations

import html
from typing import TYPE_CHECKING, Any

import pygame
from pygame_gui.core import ObjectID, UIContainer
from pygame_gui.elements import (
    UIButton,
    UILabel,
    UIPanel,
    UIScrollingContainer,
    UITextBox,
)

from src.core.events import AudioCue
from src.core.fsm import GameMode
from src.data.items import ITEM_REGISTRY, ItemDefinition, ItemType
from src.entities.item_models import format_item_special_effects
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
from src.systems.shop.shop_system import (
    SHOP_REGISTRY,
    ShopType,
    buy_item,
    calculate_junk_summary,
    get_sellable_inventory,
    get_shop_stock,
    party_armory_tier,
    sell_all_junk,
    sell_item,
)

if TYPE_CHECKING:
    from src.core.session import GameSession


class ShopView:
    """Two-panel keyboard-driven Shop & Armory interface."""

    def __init__(
        self,
        session: GameSession,
        music_engine: Any = None,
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

        self.shop_id: str = "oakhaven_shop"
        self.mode: str = "BUY"  # "BUY" | "SELL"
        self.buy_index: int = 0
        self.sell_index: int = 0
        self.quantity: int = 1
        self.status_message: str = ""

        self._root_panel: UIPanel | None = None
        self._list_container: UIContainer | None = None
        self._gold_label: UILabel | None = None
        self._status_label: UILabel | None = None
        self._buy_tab_btn: UIButton | None = None
        self._sell_tab_btn: UIButton | None = None
        self._forge_btn: UIButton | None = None
        self._junk_btn: UIButton | None = None
        self._scroll: UIScrollingContainer | None = None
        self._scroll_y: float = 0.0
        self._row_buttons: list[tuple[UIButton, str]] = []
        self._detail_box: UITextBox | None = None
        self._qty_label: UILabel | None = None
        self._qty_minus_btn: UIButton | None = None
        self._qty_plus_btn: UIButton | None = None
        self._confirm_btn: UIButton | None = None
        self._exit_btn: UIButton | None = None
        self._built_mode: str | None = None
        self._built_sig: tuple | None = None

    def on_enter(self) -> None:
        self.shop_id = getattr(self.session, "pending_shop_id", None) or "oakhaven_shop"
        if self.shop_id not in SHOP_REGISTRY:
            self.shop_id = "oakhaven_shop"
        self.mode = "BUY"
        self.buy_index = 0
        self.sell_index = 0
        self.quantity = 1
        self._scroll_y = 0.0
        shop = SHOP_REGISTRY[self.shop_id]
        self.status_message = shop.greeting
        self._rebuild_ui(force=True)

    def on_exit(self) -> None:
        if self._root_panel is not None:
            self._root_panel.kill()
            self._root_panel = None
        self._list_container = None
        self._gold_label = None
        self._status_label = None
        self._buy_tab_btn = None
        self._sell_tab_btn = None
        self._forge_btn = None
        self._junk_btn = None
        self._scroll = None
        self._row_buttons.clear()
        self._detail_box = None
        self._qty_label = None
        self._qty_minus_btn = None
        self._qty_plus_btn = None
        self._confirm_btn = None
        self._exit_btn = None
        self._built_mode = None
        self._built_sig = None

    def on_resize(self, width: int, height: int) -> None:
        self._rebuild_ui(force=True)

    def _current_stock(self) -> list[ItemDefinition]:
        return get_shop_stock(self.shop_id, self.session.party.average_active_level)

    def _current_sell_rows(self) -> list[tuple[str, int, ItemDefinition, int]]:
        return get_sellable_inventory(self.session.party)

    def handle_event(self, event: pygame.event.Event) -> None:
        if is_ui_button_hovered(event):
            cur_idx = self.buy_index if self.mode == "BUY" else self.sell_index
            for idx, (btn, _label) in enumerate(self._row_buttons):
                if event.ui_element == btn:
                    if idx != cur_idx:
                        if self.mode == "BUY":
                            self.buy_index = idx
                        else:
                            self.sell_index = idx
                        self.quantity = 1
                        self._update_in_place()
                    return
            return

        if is_ui_button_pressed(event):
            if event.ui_element == self._buy_tab_btn:
                if self.mode != "BUY":
                    self.mode = "BUY"
                    self.quantity = 1
                    self._scroll_y = 0.0
                    self.session.event_bus.emit_audio(AudioCue.CLICK)
                    self._rebuild_ui()
                return
            if event.ui_element == self._sell_tab_btn:
                if self.mode != "SELL":
                    self.mode = "SELL"
                    self.quantity = 1
                    self._scroll_y = 0.0
                    self.session.event_bus.emit_audio(AudioCue.CLICK)
                    self._rebuild_ui()
                return
            if self._forge_btn is not None and event.ui_element == self._forge_btn:
                self._dispatch_shop_key(pygame.K_f)
                return
            if event.ui_element == self._junk_btn:
                self._dispatch_shop_key(pygame.K_j)
                return
            if event.ui_element == self._exit_btn:
                self._dispatch_shop_key(pygame.K_ESCAPE)
                return
            if event.ui_element == self._qty_minus_btn:
                self._dispatch_shop_key(pygame.K_LEFT)
                return
            if event.ui_element == self._qty_plus_btn:
                self._dispatch_shop_key(pygame.K_RIGHT)
                return
            if event.ui_element == self._confirm_btn:
                self._dispatch_shop_key(pygame.K_RETURN)
                return
            for idx, (btn, _label) in enumerate(self._row_buttons):
                if event.ui_element == btn:
                    cur_idx = self.buy_index if self.mode == "BUY" else self.sell_index
                    if idx == cur_idx:
                        self._dispatch_shop_key(pygame.K_RETURN)
                    else:
                        if self.mode == "BUY":
                            self.buy_index = idx
                        else:
                            self.sell_index = idx
                        self.quantity = 1
                        self.session.event_bus.emit_audio(AudioCue.CLICK)
                        self._rebuild_ui()
                    return
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            self._dispatch_shop_key(pygame.K_ESCAPE)
            return

        wheel = get_mouse_wheel_delta(event)
        if wheel != 0:
            self._dispatch_shop_key(pygame.K_UP if wheel > 0 else pygame.K_DOWN)
            return

        if event.type != pygame.KEYDOWN:
            return

        self._dispatch_shop_key(event.key)

    def _dispatch_shop_key(self, key: int) -> None:
        event = pygame.event.Event(pygame.KEYDOWN, key=key)

        if event.key == pygame.K_ESCAPE:
            self.session.event_bus.emit_audio(AudioCue.CANCEL)
            self.session.transition_to(GameMode.EXPLORATION)
            return

        shop = SHOP_REGISTRY.get(self.shop_id)
        if event.key == pygame.K_f and shop is not None and shop.shop_type == ShopType.ARMORY:
            self.session.event_bus.emit_audio(AudioCue.SELECT)
            self.session.transition_to(GameMode.FORGE)
            return

        if event.key in (pygame.K_q, pygame.K_e):
            self.mode = "SELL" if self.mode == "BUY" else "BUY"
            self.quantity = 1
            self._scroll_y = 0.0
            self.session.event_bus.emit_audio(AudioCue.CLICK)
            self._rebuild_ui()
            return

        if event.key in (pygame.K_j, pygame.K_t):
            units, gold = sell_all_junk(self.session.party)
            if units > 0:
                self.status_message = f"Sold {units} junk material(s) for +{gold} G!"
                self.session.event_bus.emit_audio(AudioCue.SELECT)
                self.sell_index = 0
                self._scroll_y = 0.0
            else:
                self.status_message = "No junk materials in inventory to sell."
                self.session.event_bus.emit_audio(AudioCue.CANCEL)
            self._rebuild_ui()
            return

        if self.mode == "BUY":
            stock = self._current_stock()
            if not stock:
                return
            if event.key in (pygame.K_UP, pygame.K_w):
                self.buy_index = (self.buy_index - 1) % len(stock)
                self.quantity = 1
                self.session.event_bus.emit_audio(AudioCue.CLICK)
                self._rebuild_ui()
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.buy_index = (self.buy_index + 1) % len(stock)
                self.quantity = 1
                self.session.event_bus.emit_audio(AudioCue.CLICK)
                self._rebuild_ui()
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                self.quantity = max(1, self.quantity - 1)
                self._rebuild_ui()
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                self.quantity = min(99, self.quantity + 1)
                self._rebuild_ui()
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                item = stock[self.buy_index]
                ok, msg = buy_item(self.session.party, item.id, self.quantity)
                self.status_message = msg
                self.session.event_bus.emit_audio(AudioCue.SELECT if ok else AudioCue.CANCEL)
                if ok:
                    self.quantity = 1
                self._rebuild_ui()
        else:
            rows = self._current_sell_rows()
            if not rows:
                return
            self.sell_index = min(self.sell_index, len(rows) - 1)
            if event.key in (pygame.K_UP, pygame.K_w):
                self.sell_index = (self.sell_index - 1) % len(rows)
                self.quantity = 1
                self.session.event_bus.emit_audio(AudioCue.CLICK)
                self._rebuild_ui()
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.sell_index = (self.sell_index + 1) % len(rows)
                self.quantity = 1
                self.session.event_bus.emit_audio(AudioCue.CLICK)
                self._rebuild_ui()
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                self.quantity = max(1, self.quantity - 1)
                self._rebuild_ui()
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                max_qty = rows[self.sell_index][1]
                self.quantity = min(max_qty, self.quantity + 1)
                self._rebuild_ui()
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                item_id, max_qty, _it_def, _price = rows[self.sell_index]
                qty = min(self.quantity, max_qty)
                ok, msg = sell_item(self.session.party, item_id, qty)
                self.status_message = msg
                self.session.event_bus.emit_audio(AudioCue.SELECT if ok else AudioCue.CANCEL)
                if ok:
                    self.quantity = 1
                    new_rows = self._current_sell_rows()
                    if new_rows:
                        self.sell_index = min(self.sell_index, len(new_rows) - 1)
                    else:
                        self.sell_index = 0
                self._rebuild_ui()

    def update(self, dt: float) -> None:
        pass

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill((12, 14, 24))

    def _build_chrome(self, mgr, r) -> None:
        shop = SHOP_REGISTRY[self.shop_id]
        self._root_panel = UIPanel(
            relative_rect=r(0, 0, 1280, 720),
            starting_height=1,
            manager=mgr,
            object_id=ObjectID(class_id="@rpg_panel"),
        )
        attach_ornate_corners(self._root_panel, self.ui_manager)

        tier_txt = ""
        if shop.shop_type == ShopType.ARMORY:
            avg_lvl = round(self.session.party.average_active_level)
            cur_tier = party_armory_tier(self.session.party.average_active_level)
            tier_txt = f"  •  Party Lv.{avg_lvl} (Tier {cur_tier})"

        hdr_lbl = UILabel(
            relative_rect=r(48, 16, 760, 40),
            text="",
            manager=mgr,
            container=self._root_panel,
            object_id=ObjectID(class_id="@header_label"),
        )
        set_fitted_text(hdr_lbl, f"{shop.name} — {shop.city_name}{tier_txt}")
        self._gold_label = UILabel(
            relative_rect=r(1000, 18, 240, 36),
            text=f"Gold: {self.session.party.gold} G",
            manager=mgr,
            container=self._root_panel,
            object_id=ObjectID(class_id="@sub_header_label"),
        )

        # Tabs + Sell All Junk button
        from src.core.i18n import t_or

        self._buy_tab_btn = UIButton(
            relative_rect=r(48, 66, 170, 40),
            text=t_or("shop.buy", "Buy"),
            manager=mgr,
            container=self._root_panel,
            object_id=ObjectID(class_id="@rpg_tab_active" if self.mode == "BUY" else "@rpg_tab"),
        )
        self._sell_tab_btn = UIButton(
            relative_rect=r(228, 66, 170, 40),
            text=t_or("shop.sell", "Sell"),
            manager=mgr,
            container=self._root_panel,
            object_id=ObjectID(class_id="@rpg_tab_active" if self.mode == "SELL" else "@rpg_tab"),
        )
        if shop.shop_type == ShopType.ARMORY:
            self._forge_btn = UIButton(
                relative_rect=r(690, 66, 220, 40),
                text="[F] Blacksmith Forge",
                manager=mgr,
                container=self._root_panel,
                object_id=ObjectID(class_id="@rpg_button_selected"),
            )
        else:
            self._forge_btn = None
        junk_units, junk_gold = calculate_junk_summary(self.session.party)
        junk_text = f"[J] Sell All Junk (+{junk_gold} G)" if junk_units > 0 else "[J] Sell All Junk (0 G)"
        self._junk_btn = UIButton(
            relative_rect=r(920, 66, 320, 40),
            text=junk_text,
            manager=mgr,
            container=self._root_panel,
            object_id=ObjectID(class_id="@rpg_button"),
        )

        # Footer
        footer = UIPanel(
            relative_rect=r(48, 654, 1192, 46),
            starting_height=2,
            manager=mgr,
            container=self._root_panel,
            object_id=ObjectID(class_id="@rpg_panel_gold"),
        )
        self._status_label = UILabel(
            relative_rect=r(16, 8, 560, 28),
            text="",
            manager=mgr,
            container=footer,
            object_id=ObjectID(class_id="@sub_header_label"),
        )
        set_fitted_text(self._status_label, self.status_message)
        forge_hint = "  [F] Forge" if shop.shop_type == ShopType.ARMORY else ""
        UILabel(
            relative_rect=r(580, 8, 596, 28),
            text=f"[Q/E] Buy/Sell  [W/S] Item  [A/D] Qty  [ENTER] Confirm  [J] Junk{forge_hint}  [ESC] Exit",
            manager=mgr,
            container=footer,
            object_id=ObjectID(class_id="@footer_label"),
        )

    def _rebuild_ui(self, force: bool = False) -> None:
        mgr = self.ui_manager.manager
        r = self.ui_manager.rect

        if self._root_panel is None or force:
            if self._root_panel is not None:
                self._root_panel.kill()
                self._root_panel = None
            self._build_chrome(mgr, r)
        else:
            if self._gold_label is not None:
                self._gold_label.set_text(f"Gold: {self.session.party.gold} G")
            if self._status_label is not None:
                set_fitted_text(self._status_label, self.status_message)
            if self._buy_tab_btn is not None:
                set_button_selected(self._buy_tab_btn, self.mode == "BUY", "@rpg_tab", "@rpg_tab_active")
            if self._sell_tab_btn is not None:
                set_button_selected(self._sell_tab_btn, self.mode == "SELL", "@rpg_tab", "@rpg_tab_active")
            if self._junk_btn is not None:
                junk_units, junk_gold = calculate_junk_summary(self.session.party)
                self._junk_btn.set_text(
                    f"[J] Sell All Junk (+{junk_gold} G)" if junk_units > 0 else "[J] Sell All Junk (0 G)"
                )

        if self.mode == "BUY":
            stock = self._current_stock()
            sig = ("BUY", tuple((it.id, self.session.party.inventory.get(it.id, 0)) for it in stock))
        else:
            rows = self._current_sell_rows()
            sig = ("SELL", tuple((iid, qty) for iid, qty, _, _ in rows))

        if not force and self._built_mode == self.mode and self._built_sig == sig and self._list_container is not None:
            self._update_in_place()
            return

        if self._list_container is not None:
            self._list_container.kill()
            self._list_container = None
        self._row_buttons.clear()
        self._scroll = None
        self._detail_box = None
        self._qty_label = None

        self._list_container = UIContainer(
            relative_rect=pygame.Rect((0, 0), self._root_panel.get_container().get_size()),
            manager=mgr,
            container=self._root_panel,
        )
        self._built_mode = self.mode
        self._built_sig = sig

        left_panel = UIPanel(
            relative_rect=r(28, 122, 616, 516),
            starting_height=2,
            manager=mgr,
            container=self._list_container,
            object_id=ObjectID(class_id="@rpg_panel_gold"),
        )
        attach_ornate_corners(left_panel, self.ui_manager)
        right_panel = UIPanel(
            relative_rect=r(660, 122, 592, 516),
            starting_height=2,
            manager=mgr,
            container=self._list_container,
            object_id=ObjectID(class_id="@rpg_panel_gold"),
        )
        attach_ornate_corners(right_panel, self.ui_manager)

        scroll_rect = r(22, 24, 572, 468)
        self._scroll = UIScrollingContainer(
            relative_rect=scroll_rect,
            manager=mgr,
            container=left_panel,
            allow_scroll_x=False,
        )

        row_h = 46
        if self.mode == "BUY":
            stock = self._current_stock()
            if not stock:
                UILabel(
                    relative_rect=r(20, 20, 480, 32),
                    text="No items available.",
                    manager=mgr,
                    container=self._scroll,
                    object_id=ObjectID(class_id="@muted_label"),
                )
                return
            self.buy_index = min(self.buy_index, len(stock) - 1)
            total_h = r(0, 0, 1, max(460, len(stock) * row_h + 12)).height
            self._scroll.set_scrollable_area_dimensions((max(100, scroll_rect.width - 28), total_h))

            for idx, it in enumerate(stock):
                is_sel = idx == self.buy_index
                owned = self.session.party.inventory.get(it.id, 0)
                owned_tag = f" [x{owned}]" if owned > 0 else ""
                base_text = f"{it.name} — {it.value} G{owned_tag}"
                prefix = "> " if is_sel else "  "
                btn = UIButton(
                    relative_rect=r(4, 4 + idx * row_h, 536, 40),
                    text=f"{prefix}{base_text}",
                    manager=mgr,
                    container=self._scroll,
                    object_id=ObjectID(class_id="@rpg_button_selected" if is_sel else "@rpg_button"),
                )
                self._row_buttons.append((btn, base_text))

            row_rect = r(4, 4 + self.buy_index * row_h, 536, 40)
            self._scroll_y = ensure_row_visible(
                self._scroll, float(row_rect.top), float(row_rect.bottom + 8), prev_scroll_y=self._scroll_y
            )
            sel_item = stock[self.buy_index]
            self._build_right_panel(mgr, right_panel, r, sel_item, sel_item.value, is_buy=True)
        else:
            rows = self._current_sell_rows()
            if not rows:
                UILabel(
                    relative_rect=r(20, 20, 480, 32),
                    text="No sellable items in inventory.",
                    manager=mgr,
                    container=self._scroll,
                    object_id=ObjectID(class_id="@muted_label"),
                )
                return
            self.sell_index = min(self.sell_index, len(rows) - 1)
            total_h = r(0, 0, 1, max(460, len(rows) * row_h + 12)).height
            self._scroll.set_scrollable_area_dimensions((max(100, scroll_rect.width - 28), total_h))

            for idx, (_iid, qty, it_def, unit_price) in enumerate(rows):
                is_sel = idx == self.sell_index
                junk_tag = "[Junk] " if it_def.item_type == ItemType.MATERIAL else ""
                base_text = f"{junk_tag}{it_def.name} (x{qty}) — {unit_price} G"
                prefix = "> " if is_sel else "  "
                btn = UIButton(
                    relative_rect=r(4, 4 + idx * row_h, 536, 40),
                    text=f"{prefix}{base_text}",
                    manager=mgr,
                    container=self._scroll,
                    object_id=ObjectID(class_id="@rpg_button_selected" if is_sel else "@rpg_button"),
                )
                self._row_buttons.append((btn, base_text))

            row_rect = r(4, 4 + self.sell_index * row_h, 536, 40)
            self._scroll_y = ensure_row_visible(
                self._scroll, float(row_rect.top), float(row_rect.bottom + 8), prev_scroll_y=self._scroll_y
            )
            _iid, _qty, sel_item, unit_price = rows[self.sell_index]
            self._build_right_panel(mgr, right_panel, r, sel_item, unit_price, is_buy=False)

    def _build_right_panel(self, mgr, right_panel, r, item: ItemDefinition, unit_price: int, is_buy: bool) -> None:
        self._detail_box = UITextBox(
            html_text=self._format_detail_html(item, unit_price, is_buy),
            relative_rect=r(28, 24, 536, 412),
            manager=mgr,
            container=right_panel,
            object_id=ObjectID(class_id="@rpg_textbox_clean"),
        )
        verb = "Buy" if is_buy else "Sell"
        total = unit_price * self.quantity
        self._qty_minus_btn = UIButton(
            relative_rect=r(20, 450, 38, 36),
            text="-",
            manager=mgr,
            container=right_panel,
            object_id=ObjectID(class_id="@hud_btn"),
        )
        self._qty_label = UILabel(
            relative_rect=r(64, 450, 230, 36),
            text=f"{verb} Qty: {self.quantity} ({total} G)",
            manager=mgr,
            container=right_panel,
            object_id=ObjectID(class_id="@sub_header_label"),
        )
        self._qty_plus_btn = UIButton(
            relative_rect=r(298, 450, 38, 36),
            text="+",
            manager=mgr,
            container=right_panel,
            object_id=ObjectID(class_id="@hud_btn"),
        )
        self._confirm_btn = UIButton(
            relative_rect=r(344, 450, 120, 36),
            text=verb,
            manager=mgr,
            container=right_panel,
            object_id=ObjectID(class_id="@hud_btn_selected"),
        )
        self._exit_btn = UIButton(
            relative_rect=r(470, 450, 96, 36),
            text="Exit",
            manager=mgr,
            container=right_panel,
            object_id=ObjectID(class_id="@hud_btn"),
        )

    def _update_in_place(self) -> None:
        r = self.ui_manager.rect
        row_h = 46
        if self.mode == "BUY":
            stock = self._current_stock()
            if not stock:
                return
            self.buy_index = min(self.buy_index, len(stock) - 1)
            sel_idx = self.buy_index
            sel_item = stock[sel_idx]
            unit_price = sel_item.value
            is_buy = True
        else:
            rows = self._current_sell_rows()
            if not rows:
                return
            self.sell_index = min(self.sell_index, len(rows) - 1)
            sel_idx = self.sell_index
            sel_item = rows[sel_idx][2]
            unit_price = rows[sel_idx][3]
            is_buy = False

        for idx, (btn, base_text) in enumerate(self._row_buttons):
            is_sel = idx == sel_idx
            want_cls = "@rpg_button_selected" if is_sel else "@rpg_button"
            if (btn.class_ids or [None])[-1] != want_cls:
                btn.change_object_id(ObjectID(class_id=want_cls))
                btn.set_text(f"{'> ' if is_sel else '  '}{base_text}")

        if self._scroll is not None:
            row_rect = r(4, 4 + sel_idx * row_h, 536, 40)
            self._scroll_y = ensure_row_visible(
                self._scroll, float(row_rect.top), float(row_rect.bottom + 8), prev_scroll_y=self._scroll_y
            )
        if self._detail_box is not None:
            self._detail_box.set_text(self._format_detail_html(sel_item, unit_price, is_buy))
        if self._qty_label is not None:
            verb = "Buy" if is_buy else "Sell"
            set_fitted_text(self._qty_label, f"{verb} Qty: {self.quantity} ({unit_price * self.quantity} G)")

    def _format_detail_html(self, item: ItemDefinition, unit_price: int, is_buy: bool) -> str:
        bonuses: list[str] = []
        sb = item.stat_bonus
        if sb:
            for attr, label in (
                ("attack", "ATK"),
                ("defense", "DEF"),
                ("magic_attack", "MAG"),
                ("magic_defense", "MDEF"),
                ("speed", "SPD"),
                ("max_hp", "HP"),
                ("max_mp", "MP"),
            ):
                val = getattr(sb, attr, 0)
                if val:
                    bonuses.append(f"+{val} {label}")
            if sb.crit_chance:
                bonuses.append(f"+{int(round(sb.crit_chance * 100))}% CRIT")
        bonus_line = f"<br><font color='#8CD8FF'>Bonuses: {', '.join(bonuses)}</font>" if bonuses else ""
        special_effects = format_item_special_effects(item)
        if special_effects:
            bonus_line += f"<br><font color='#FFD573'>Effects: {' | '.join(special_effects)}</font>"
        tier_tag = f"  •  Tier {item.tier}" if item.tier > 0 else ""
        price_label = "Price" if is_buy else "Sell Value"

        comp_html = ""
        if item.item_type in (ItemType.WEAPON, ItemType.ARMOR, ItemType.ACCESSORY):
            comp_lines: list[str] = []
            for member in self.session.party.active_members:
                if item.item_type == ItemType.WEAPON:
                    cur_id = member.equipment.weapon
                elif item.item_type == ItemType.ARMOR:
                    cur_id = member.equipment.armor
                else:
                    cur_id = member.equipment.accessory
                cur_def = ITEM_REGISTRY.get(cur_id) if cur_id else None
                cur_sb = cur_def.stat_bonus if cur_def and cur_def.stat_bonus else None
                new_sb = item.stat_bonus
                deltas: list[str] = []
                for attr, lbl in (("attack", "ATK"), ("defense", "DEF"), ("magic_attack", "MAG"), ("speed", "SPD"), ("max_hp", "HP")):
                    nv = getattr(new_sb, attr, 0) if new_sb else 0
                    cv = getattr(cur_sb, attr, 0) if cur_sb else 0
                    diff = nv - cv
                    if diff > 0:
                        deltas.append(f"<font color='#78F08C'>+{diff} {lbl}</font>")
                    elif diff < 0:
                        deltas.append(f"<font color='#EB7878'>{diff} {lbl}</font>")
                delta_str = ", ".join(deltas) if deltas else "<font color='#A6B0C8'>No change</font>"
                comp_lines.append(f"<b>{html.escape(member.name)}:</b> {delta_str}")
            comp_html = "<br><br><b>Party Comparison:</b><br>" + "<br>".join(comp_lines)

        return (
            f"<b><font color='#FFE078' size=5>{html.escape(item.name)}</font></b><br>"
            f"Type: {html.escape(item.item_type.name.title())}{tier_tag}  •  {price_label}: {unit_price} G"
            f"{bonus_line}<br><br>"
            f"{html.escape(item.description)}"
            f"{comp_html}"
        )
