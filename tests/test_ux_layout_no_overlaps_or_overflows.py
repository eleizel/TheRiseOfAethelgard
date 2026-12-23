"""Automated UX layout audit: zero overlaps, zero text overflows, zero horizontal scrollbars."""

from __future__ import annotations

import os
import warnings

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest
from pygame_gui.elements import (
    UIButton,
    UIImage,
    UILabel,
    UIPanel,
    UIProgressBar,
    UIScrollingContainer,
    UITextBox,
)

from src.core import i18n
from src.core.events import AchievementUnlockedEvent
from src.core.fsm import GameMode
from src.core.session import GameSession
from src.data.characters import create_character
from src.data.dialogues import DIALOGUE_REGISTRY
from src.data.enemies import ENEMY_TEMPLATES, create_enemy
from src.data.items import CONSUMABLE_ITEMS, EQUIPMENT_ITEMS, MATERIAL_ITEMS, RUNE_ITEMS
from src.data.quests import QUEST_REGISTRY
from src.frontends.pygame_ce.app import PygameApp
from src.frontends.pygame_ce.ui_manager import GameUIManager
from src.frontends.pygame_ce.views.astral_weaving_modal import AstralWeavingModal
from src.frontends.pygame_ce.views.codex_modal import CodexModal
from src.frontends.pygame_ce.views.combat_view import CombatView
from src.frontends.pygame_ce.views.dialogue_view import DialogueView
from src.frontends.pygame_ce.views.exploration_view import ExplorationView
from src.frontends.pygame_ce.views.forge_view import ForgeView
from src.frontends.pygame_ce.views.menu_view import MenuView
from src.frontends.pygame_ce.views.party_view import PartyView
from src.frontends.pygame_ce.views.settings_view import SettingsView
from src.frontends.pygame_ce.views.shop_view import ShopView
from src.frontends.pygame_ce.views.title_view import TitleView
from src.systems.codex.codex_service import CodexService
from src.systems.combat.round_combat import CombatPhase, RoundCombat
from src.systems.exploration.fast_travel import FAST_TRAVEL_HUBS
from src.systems.progression.astral_weaving import FusedAbilityRecord


def _make_rich_session(lang: str = "en") -> GameSession:
    i18n.set_language(lang)
    s = GameSession(seed=42)
    s.initialize_new_game()
    s.pending_act_intro_id = None
    existing = {c.id for c in s.party.active_members + s.party.reserve_members}
    for cid in (
        "rowan",
        "rachel",
        "valora",
        "thaddeus",
        "kael",
        "elara",
        "brennan",
        "lyra",
        "garrett",
        "zephyr",
    ):
        if cid not in existing:
            try:
                c = create_character(cid)
                if len(s.party.active_members) < 4:
                    s.party.active_members.append(c)
                else:
                    s.party.reserve_members.append(c)
            except Exception:
                pass
    for c in list(s.party.active_members) + list(s.party.reserve_members):
        c.level = 30
        c.skill_points = 10
        c.astral_resonance = 100
    s.party.gold = 99999
    for iid in list(CONSUMABLE_ITEMS.keys())[:10]:
        s.party.add_item(iid, 5)
    for iid in list(MATERIAL_ITEMS.keys())[:6]:
        s.party.add_item(iid, 10)
    for iid in list(RUNE_ITEMS.keys())[:6]:
        s.party.add_item(iid, 3)
    for eid in list(EQUIPMENT_ITEMS.keys())[:10]:
        s.party.add_item(eid, 2)
    qids = sorted(QUEST_REGISTRY.keys(), key=lambda q: len(QUEST_REGISTRY[q].title), reverse=True)
    for qid in qids[:3]:
        s.quest_manager.start_quest(qid)
    s.quest_manager.tracked_quest_id = qids[0]
    for hub in FAST_TRAVEL_HUBS:
        s.navigation.discovered_maps.add(hub.map_id)
    s.party.quest_flags["campaign_complete"] = True
    return s


def _btn_avail(el: UIButton) -> tuple[int, int]:
    r = el.rect
    th = getattr(getattr(el, "drawable_shape", None), "theming", {}) or {}
    bw = th.get("border_width", {"left": 2, "right": 2, "top": 2, "bottom": 2})
    if isinstance(bw, dict):
        bwx = int(bw.get("left", 2)) + int(bw.get("right", 2))
        bwy = int(bw.get("top", 2)) + int(bw.get("bottom", 2))
    else:
        bwx = bwy = int(bw or 2) * 2
    align = th.get("text_horiz_alignment", "center")
    hpad = int(th.get("text_horiz_alignment_padding", 0) or 0) if align != "center" else 0
    return (r.width - bwx - hpad - 2, r.height - bwy)


def _collect_ui_issues(label: str, ui_mgr: GameUIManager, extra_warnings: list[warnings.WarningMessage]) -> list[str]:
    issues: list[str] = []
    for w in extra_warnings:
        msg = str(w.message)
        if "too small" in msg or "overflow" in msg:
            issues.append(f"[{label}] WARNING: {msg}")

    root = ui_mgr.manager.get_root_container()
    w_scr, h_scr = ui_mgr.window_width, ui_mgr.window_height
    visited_containers: set[int] = set()

    def inspect_container(container: object, depth: int = 0, in_scroll: bool = False) -> None:
        cid = id(container)
        if cid in visited_containers:
            return
        visited_containers.add(cid)
        elems = list(getattr(container, "elements", []))
        seen_e: set[int] = set()
        unique_elems = []
        for el in elems:
            if id(el) not in seen_e:
                seen_e.add(id(el))
                unique_elems.append(el)

        leaves = []
        for el in unique_elems:
            if not getattr(el, "visible", True):
                continue
            if isinstance(el, UIImage):
                continue
            if isinstance(el, UIScrollingContainer):
                leaves.append(el)
                if getattr(el, "horiz_scroll_bar", None) is not None and el.horiz_scroll_bar.visible:
                    issues.append(f"[{label}] UNEXPECTED_H_SCROLLBAR rect={tuple(el.rect)}")
                if getattr(el, "scrollable_container", None):
                    inspect_container(el.scrollable_container, depth + 1, in_scroll=True)
                continue
            if isinstance(el, UIPanel):
                leaves.append(el)
                inspect_container(el.get_container(), depth + 1, in_scroll=in_scroll)
                continue
            if hasattr(el, "elements") and not isinstance(el, (UIButton, UILabel, UITextBox, UIProgressBar)):
                inspect_container(el, depth + 1, in_scroll=in_scroll)
                continue
            leaves.append(el)

            r = el.rect
            if isinstance(el, (UIButton, UILabel)):
                txt = getattr(el, "text", "") or ""
                if txt in ("◀", "▶", "▲", "▼"):
                    continue
                font = getattr(el, "font", None)
                if font and txt:
                    frect = font.get_rect(txt)
                    tw, th_px = frect.width, frect.height
                    if isinstance(el, UIButton):
                        avail_w, avail_h = _btn_avail(el)
                    else:
                        avail_w, avail_h = r.width, r.height
                    if tw > avail_w:
                        issues.append(
                            f"[{label}] TEXT_W_OVERFLOW {type(el).__name__}{tuple(r)} tw={tw}px > avail={avail_w}px text={txt!r}"
                        )
                    if th_px > avail_h:
                        issues.append(
                            f"[{label}] TEXT_H_OVERFLOW {type(el).__name__}{tuple(r)} th={th_px}px > avail={avail_h}px text={txt!r}"
                        )

        for i in range(len(leaves)):
            a = leaves[i]
            ar = a.rect
            if ar.width <= 1 or ar.height <= 1:
                continue
            if type(a).__name__ in ("UIVerticalScrollBar", "UIHorizontalScrollBar"):
                continue
            for j in range(i + 1, len(leaves)):
                b = leaves[j]
                br = b.rect
                if br.width <= 1 or br.height <= 1:
                    continue
                if type(b).__name__ in ("UIVerticalScrollBar", "UIHorizontalScrollBar"):
                    continue
                inter = ar.clip(br)
                if inter.width > 2 and inter.height > 2:
                    a_h = getattr(a, "starting_height", 1)
                    b_h = getattr(b, "starting_height", 1)
                    if (isinstance(a, UIPanel) or isinstance(b, UIPanel)) and a_h != b_h:
                        continue
                    issues.append(
                        f"[{label}] SIBLING_OVERLAP {type(a).__name__}{tuple(ar)} vs {type(b).__name__}{tuple(br)} inter={tuple(inter)}"
                    )

        if not in_scroll:
            for el in leaves:
                r = el.rect
                if r.left < 0 or r.top < 0 or r.right > w_scr or r.bottom > h_scr:
                    issues.append(f"[{label}] OFFSCREEN {type(el).__name__}{tuple(r)}")

    inspect_container(root, 0)
    return issues


@pytest.mark.parametrize("lang", ["en", "es"])
def test_title_and_exploration_ux_no_overlaps_or_overflows(lang: str) -> None:
    ui = GameUIManager((1280, 720))
    s = _make_rich_session(lang)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        tv = TitleView(s, ui_manager=ui)
        tv.on_enter()
        assert not _collect_ui_issues(f"TitleView[{lang}]", ui, w)
        tv._open_load_modal()
        assert not _collect_ui_issues(f"TitleViewLoadModal[{lang}]", ui, w)

    # ExplorationView with longest map name, tracked quest, toast, danger pill, recap overlay, fast travel
    ui = GameUIManager((1280, 720))
    s = _make_rich_session(lang)
    s.map_id = "sunken_observatory_entry"
    s.pending_load_recap = (
        "Act V: The Shattered Spire of Eternity",
        "After uniting the Astral Vanguard against the Void Architect, the heroes march into the final sanctum.",
    )
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        ev = ExplorationView(s, ui_manager=ui)
        ev.on_enter()
        ev._show_toast("Quest Completed: Shadows of Aethelgard! (+500 EXP, +300 G)")
        assert not _collect_ui_issues(f"ExplorationView[{lang}]", ui, w)

        screen = pygame.Surface((1280, 720))
        ev.draw_screen_overlay(screen)

        # Danger pill must exist and not overlap any HUD panel or minimap or recap
        assert ev._danger_pill_rect is not None
        assert ev._minimap_rect is not None
        assert ev._recap_rect is not None
        hud_rects = [
            ev._area_panel.get_abs_rect(),
            ev._quest_panel.get_abs_rect(),
            ev._toast_panel.get_abs_rect(),
            ev._bottom_panel.get_abs_rect(),
            ev._minimap_rect,
            ev._recap_rect,
        ]
        for hr in hud_rects:
            assert not ev._danger_pill_rect.colliderect(hr), (
                f"Danger pill {ev._danger_pill_rect} overlaps {hr}"
            )
        for hr in hud_rects[:-1]:
            assert not ev._recap_rect.colliderect(hr), f"Recap {ev._recap_rect} overlaps {hr}"

        ev._open_fast_travel()
        assert not _collect_ui_issues(f"ExplorationFastTravel[{lang}]", ui, w)


@pytest.mark.parametrize("lang", ["en", "es"])
def test_combat_ux_no_overlaps_or_overflows(lang: str) -> None:
    for submode in ("MAIN", "SKILLS", "ITEMS", "SWAP", "TARGET", "VICTORY", "DEFEAT"):
        ui = GameUIManager((1280, 720))
        s = _make_rich_session(lang)
        rowan = s.party.active_members[0]
        rachel = s.party.active_members[1]
        s.party.active_members[2].astral_resonance = 100
        s.party.active_members[2].current_hp = 0
        if rowan.learned_abilities and rachel.learned_abilities:
            ab0 = rowan.learned_abilities[0]
            dab0 = rachel.learned_abilities[0]
            rec = FusedAbilityRecord(
                base_ability_id=ab0,
                donor_ability_id=dab0,
                partner_id=rachel.id,
                fused_id=f"fused_{ab0}_{dab0}",
                use_fused=True,
            )
            rowan.fused_abilities[ab0] = rec.to_dict()
        e_keys = list(ENEMY_TEMPLATES.keys())
        enemies = [create_enemy(e_keys[-1]), create_enemy(e_keys[0]), create_enemy(e_keys[1])]
        s.combat = RoundCombat(party=s.party, enemies=enemies, event_bus=s.event_bus, seed=42)
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            cv = CombatView(s, ui_manager=ui)
            cv.on_enter()
            if submode == "VICTORY":
                s.combat.phase = CombatPhase.VICTORY
                s.combat.victory_rewards = {
                    "total_exp": 12500,
                    "exp_per_member": 3125,
                    "reserve_exp": 1560,
                    "total_gold": 4800,
                    "dropped_items": [
                        "astral_blade_fragment",
                        "phoenix_feather",
                        "greater_healing_potion",
                        "void_crystal_shard",
                    ],
                }
            elif submode == "DEFEAT":
                s.combat.phase = CombatPhase.DEFEAT
            else:
                cv.menu_mode = submode
            cv._rebuild_ui()
            issues = _collect_ui_issues(f"CombatView({submode})[{lang}]", ui, w)
            assert not issues, "\n".join(issues)

        # Check custom-drawn action banner + boss intro card vs turn order strip
        screen = pygame.Surface((1280, 720))
        cv._active_action_anim = {
            "label": "Astral Cataclysm",
            "elapsed": 0.5,
            "fade_in": 0.1,
            "fade_out": 0.2,
            "total_duration": 1.5,
        }
        cv.boss_intro_card = ("THE VOID ARCHITECT", "Sovereign of the Shattered Spire")
        cv.boss_intro_timer = 2.0
        cv.draw_screen_overlay(screen)
        assert cv._turn_strip_rect is not None
        assert cv._action_banner_rect is not None
        assert cv._boss_intro_rect is not None
        assert not cv._action_banner_rect.colliderect(cv._turn_strip_rect)
        assert not cv._action_banner_rect.colliderect(cv._boss_intro_rect)


@pytest.mark.parametrize("lang", ["en", "es"])
def test_menu_and_modals_ux_no_overlaps_or_overflows(lang: str) -> None:
    for tab_idx, tab_name in enumerate(
        ("Roster", "Inventory", "Equipment", "Skill Trees", "Quests", "Save Game", "Return")
    ):
        ui = GameUIManager((1280, 720))
        s = _make_rich_session(lang)
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            mv = MenuView(s, ui_manager=ui)
            mv.on_enter()
            mv.active_tab_idx = tab_idx
            mv._rebuild_ui()
            issues = _collect_ui_issues(f"MenuView({tab_name})[{lang}]", ui, w)
            assert not issues, "\n".join(issues)

    # AstralWeavingModal (BOND & FUSE)
    ui = GameUIManager((1280, 720))
    s = _make_rich_session(lang)
    all_m = list(s.party.active_members) + list(s.party.reserve_members)
    valora = next(c for c in all_m if c.id == "valora")
    thaddeus = next(c for c in all_m if c.id == "thaddeus")
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        aw = AstralWeavingModal(
            s, ui, valora, on_close=lambda: None, on_status=lambda m: None, on_bond_dialogue=lambda d: None
        )
        assert not _collect_ui_issues(f"AstralWeavingModal(BOND)[{lang}]", ui, w)
        aw.kill()

        s.party.astral_bonds[valora.id] = thaddeus.id
        s.party.astral_bonds[thaddeus.id] = valora.id
        aw2 = AstralWeavingModal(
            s, ui, valora, on_close=lambda: None, on_status=lambda m: None, on_bond_dialogue=lambda d: None
        )
        assert not _collect_ui_issues(f"AstralWeavingModal(FUSE)[{lang}]", ui, w)
        aw2.kill()

    # CodexModal (BESTIARY & RECAP)
    ui = GameUIManager((1280, 720))
    s = _make_rich_session(lang)
    CodexService.record_enemies_seen(s, list(ENEMY_TEMPLATES.keys())[:25])
    CodexService.record_enemies_defeated(s, list(ENEMY_TEMPLATES.keys())[:25])
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        cm = CodexModal(s, ui, on_close=lambda: None)
        assert not _collect_ui_issues(f"CodexModal(BESTIARY)[{lang}]", ui, w)
        cm.view_mode = "RECAP"
        cm._rebuild_ui()
        assert not _collect_ui_issues(f"CodexModal(RECAP)[{lang}]", ui, w)
        cm.kill()


@pytest.mark.parametrize("lang", ["en", "es"])
def test_shop_forge_dialogue_party_settings_ux_no_overlaps_or_overflows(lang: str) -> None:
    # ShopView
    for shop_id in ("oakhaven_armory", "oakhaven_shop"):
        for mode in ("BUY", "SELL"):
            ui = GameUIManager((1280, 720))
            s = _make_rich_session(lang)
            s.pending_shop_id = shop_id
            with warnings.catch_warnings(record=True) as w:
                warnings.simplefilter("always")
                sv = ShopView(s, ui_manager=ui)
                sv.on_enter()
                sv.mode = mode
                sv._rebuild_ui()
                sv._update_in_place()
                issues = _collect_ui_issues(f"ShopView({shop_id},{mode})[{lang}]", ui, w)
                assert not issues, "\n".join(issues)

    # ForgeView
    for m_idx, m_name in enumerate(("UPGRADE", "CRAFT", "SOCKET")):
        ui = GameUIManager((1280, 720))
        s = _make_rich_session(lang)
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            fv = ForgeView(s, ui_manager=ui)
            fv.on_enter()
            fv.mode_idx = m_idx
            fv._build_ui()
            issues = _collect_ui_issues(f"ForgeView({m_name})[{lang}]", ui, w)
            assert not issues, "\n".join(issues)

    # DialogueView (longest choice)
    ui = GameUIManager((1280, 720))
    s = _make_rich_session(lang)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        dv = DialogueView(s, ui_manager=ui)
        dv.start_dialogue("elder_tomas_whispers")
        dv.current_node = DIALOGUE_REGISTRY["elder_tomas_whispers"].get_node("elder_whispers_choices")
        dv._rebuild_node_ui()
        dv.displayed_chars = 9999
        dv._build_choices_ui()
        issues = _collect_ui_issues(f"DialogueView(Choices)[{lang}]", ui, w)
        assert not issues, "\n".join(issues)

    # SettingsView
    ui = GameUIManager((1280, 720))
    s = _make_rich_session(lang)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        stv = SettingsView(s, ui_manager=ui)
        stv.on_enter()
        issues = _collect_ui_issues(f"SettingsView[{lang}]", ui, w)
        assert not issues, "\n".join(issues)

    # PartyView (with reserve & submenu)
    ui = GameUIManager((1280, 720))
    s = _make_rich_session(lang)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        pv = PartyView(s, ui_manager=ui)
        pv.on_enter()
        pv.update(0.016)
        pv.cursor_idx = 1
        pv._open_sub_menu()
        pv.update(0.016)
        issues = _collect_ui_issues(f"PartyView[{lang}]", ui, w)
        assert not issues, "\n".join(issues)


def test_achievement_toast_does_not_overlap_minimap_or_combat_banner() -> None:
    s = _make_rich_session("en")
    app = PygameApp(session=s, headless=True)
    app._on_achievement_unlocked(
        AchievementUnlockedEvent(achievement_id="test_ach", title="Astral Sovereign", description="")
    )
    app.update(0.016)
    app.draw()
    ev = app.views[GameMode.EXPLORATION]
    assert app._achievement_toast_rect is not None
    assert ev._minimap_rect is not None
    assert not app._achievement_toast_rect.colliderect(ev._minimap_rect)
    assert not app._achievement_toast_rect.colliderect(ev._area_panel.get_abs_rect())
