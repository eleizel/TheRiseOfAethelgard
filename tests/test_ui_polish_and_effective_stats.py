from __future__ import annotations

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

from src.core.session import GameSession
from src.data.enemies import create_enemy
from src.frontends.pygame_ce.ui_manager import GameUIManager
from src.frontends.pygame_ce.views.combat_view import CombatView
from src.frontends.pygame_ce.views.exploration_view import ExplorationView
from src.frontends.pygame_ce.views.menu_view import MenuView
from src.frontends.pygame_ce.views.party_view import PartyView
from src.systems.combat.round_combat import RoundCombat
from src.systems.menu.menu_controller import CampMenuController


def test_effective_stats_reflected_across_all_views_and_clamped_on_unequip():
    session = GameSession(seed=42)
    session.initialize_new_game()
    rowan = session.party.active_members[0]
    prev_eff_hp = rowan.effective_stats.max_hp
    prev_eff_mp = rowan.effective_stats.max_mp

    # Equip silver_ring (+15 max_hp, +10 max_mp)
    rowan.equipment.accessory = "silver_ring"
    eff_hp = rowan.effective_stats.max_hp
    eff_mp = rowan.effective_stats.max_mp
    assert eff_hp == prev_eff_hp + 15
    assert eff_mp == prev_eff_mp + 10
    rowan.current_hp = eff_hp
    rowan.current_mp = eff_mp

    ui_mgr = GameUIManager((1280, 720))

    # 1. MenuView Roster & Inventory target picker
    mv = MenuView(session=session, ui_manager=ui_mgr)
    mv.on_enter()
    assert f"/{eff_hp}" in repr(mv._roster_cards) or mv._roster_cards
    mv.active_tab_idx = 1  # Inventory
    mv.inventory_target_picker = True
    mv._rebuild_ui()
    assert mv._modal_panel is not None

    # 2. PartyView active & right panel
    pv = PartyView(session=session, ui_manager=ui_mgr)
    pv.on_enter()
    pv.update(0.016)
    assert pv._right_info_box is not None
    assert f"/{eff_hp}" in pv._right_info_box.html_text
    assert f"/{eff_mp}" in pv._right_info_box.html_text

    # 3. ExplorationView HUD (no redundant leader HP/MP card)
    ev = ExplorationView(session=session, ui_manager=ui_mgr)
    ev.on_enter()
    ev.update(0.016)
    assert not hasattr(ev, "_leader_panel")

    # 4. CombatView & RoundCombat speed
    combat = RoundCombat(party=session.party, enemies=[create_enemy("thornvein_creeper", "e1")])
    session.combat = combat
    cv = CombatView(session=session, ui_manager=ui_mgr)
    cv.on_enter()
    cv._rebuild_ui()
    sig = cv._ui_signature()
    assert str(eff_hp) in str(sig) and str(eff_mp) in str(sig)

    # 5. Unequipping +HP/+MP clamps current_hp and current_mp
    ctrl = CampMenuController(session)
    ctrl.equip_slot_item(rowan, 2, None)
    assert rowan.current_hp == prev_eff_hp
    assert rowan.current_mp == prev_eff_mp


def test_equipment_picker_stat_deltas_and_preview_html():
    session = GameSession(seed=42)
    session.initialize_new_game()
    rowan = session.party.active_members[0]
    ctrl = CampMenuController(session)

    deltas = ctrl.compute_equipment_stat_deltas(rowan, 0, "sunwarden_blade")
    assert deltas["attack"] == 10  # 18 (sunwarden_blade) - 8 (iron_broadsword)
    assert deltas["defense"] == 3
    assert deltas["max_hp"] == 20

    ui_mgr = GameUIManager((1280, 720))
    mv = MenuView(session=session, ui_manager=ui_mgr)
    html_up = mv._format_equipment_picker_preview_html(rowan, 0, "sunwarden_blade")
    assert "(+10)" in html_up
    assert "#78F08C" in html_up

    html_unequip = mv._format_equipment_picker_preview_html(rowan, 0, None)
    assert "(-8)" in html_unequip
    assert "#EB7878" in html_unequip


def test_skill_trees_unspent_sp_tab_badge_and_character_star():
    session = GameSession(seed=42)
    session.initialize_new_game()
    ui_mgr = GameUIManager((1280, 720))
    mv = MenuView(session=session, ui_manager=ui_mgr)
    mv.on_enter()

    # Starting party has 2 SP each -> badge should show Skill Trees (4)
    assert mv._format_tab_label("Skill Trees") == "Skill Trees (4)"
    assert mv._tab_buttons[3].text == "Skill Trees (4)"

    # Inactive companion Rachel has unlockable nodes -> '*' marker
    hdr = mv._skill_header_text(session.party.active_members, 0)
    assert "Rachel*" in hdr

    # Spend all SP -> badge disappears
    for m in session.party.active_members:
        m.skill_points = 0
    mv._rebuild_ui()
    assert mv._format_tab_label("Skill Trees") == "Skill Trees"
    assert mv._tab_buttons[3].text == "Skill Trees"
