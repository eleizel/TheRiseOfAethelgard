"""Tests for Astral Weaving (1-to-1 exclusive bonds, Opción A fusion rules, toggle, VFX, Save v2)."""

from __future__ import annotations

from src.core.persistence import MemoryStorageBackend
from src.core.save_manager import SaveManager
from src.core.session import GameSession
from src.data.abilities import ABILITY_REGISTRY
from src.entities.ability_models import AbilityElement, TargetScope
from src.frontends.pygame_ce.skill_vfx import get_skill_vfx_config
from src.systems.menu.menu_controller import CampMenuController
from src.systems.progression.astral_weaving import (
    FUSION_SP_COST,
    AstralWeavingService,
    resolve_ability_for_character,
    synthesize_fused_ability,
)


def _unlock_all(session: GameSession, char_id: str) -> None:
    tree = session.skill_trees[char_id]
    char = next(m for m in session.party.active_members + session.party.reserve_members if m.id == char_id)
    for nid in list(tree.nodes.keys()):
        tree.unlocked_nodes.add(nid)
        node = tree.nodes[nid]
        if node.unlocked_ability_id and node.unlocked_ability_id not in char.learned_abilities:
            char.learned_abilities.append(node.unlocked_ability_id)


def test_synthesize_fused_ability_all_three_rules() -> None:
    # Rule 1: Attack + Attack (Radiant Slash + Orchid Mist -> Radiant Mist AoE Holy+Poison)
    rad = ABILITY_REGISTRY["radiant_slash"]
    orc = ABILITY_REGISTRY["orchid_mist"]
    fused_rm = synthesize_fused_ability(rad, orc)
    assert fused_rm.name == "Radiant Mist"
    assert fused_rm.element == AbilityElement.HOLY
    assert fused_rm.scope == orc.scope
    assert fused_rm.is_fused is True
    assert fused_rm.mp_cost == max(1, int(round(max(rad.mp_cost, orc.mp_cost) * 1.25)))

    # Reverse: Orchid Mist + Radiant Slash -> Orchid Slash
    fused_os = synthesize_fused_ability(orc, rad)
    assert fused_os.name == "Orchid Slash"
    assert fused_os.element == orc.element
    assert fused_os.scope == TargetScope.SINGLE_ENEMY

    # Rule 2: Support + Support (Herbal Salve + Soothing Bloom -> AoE heal)
    salve = ABILITY_REGISTRY["herbal_salve"]
    bloom = ABILITY_REGISTRY["soothing_bloom"]
    fused_sup = synthesize_fused_ability(salve, bloom)
    assert fused_sup.scope == TargetScope.ALL_ALLIES
    assert fused_sup.power == int(round(salve.power * 0.75))

    # Rule 3a: Attack Base + Support Donor -> keeps offense + self heal/buff
    fused_as = synthesize_fused_ability(rad, salve)
    assert fused_as.element == AbilityElement.HOLY
    assert fused_as.self_heal_power > 0
    assert fused_as.self_status_inflict == salve.status_inflict

    # Rule 3b: Support Base + Attack Donor -> keeps support + adds retaliation aura
    fused_sa = synthesize_fused_ability(salve, rad)
    assert fused_sa.element == AbilityElement.HEAL
    assert any(st == "THORNS" for st, _ in fused_sa.extra_statuses)


def test_bond_exclusivity_fusion_toggle_respec_and_save_v2() -> None:
    backend = MemoryStorageBackend()
    sm = SaveManager(backend=backend)
    session = GameSession(save_manager=sm, seed=42)
    session.initialize_new_game()
    session.unlock_character("lyra")
    session.map_id = "oakhaven_village_main"

    _unlock_all(session, "rowan")
    _unlock_all(session, "rachel")
    _unlock_all(session, "lyra")

    # Seal exclusive 1-to-1 bond Rowan <-> Rachel
    res = AstralWeavingService.seal_bond(session, "rowan", "rachel")
    assert res.success is True
    assert AstralWeavingService.seal_bond(session, "rowan", "lyra").success is False
    assert AstralWeavingService.seal_bond(session, "rachel", "lyra").success is False

    # Respec blocked after bond
    rowan = session.party.active_members[0]
    assert CampMenuController(session).respec_character_tree(rowan).success is False

    # Forge fusion costs 5 SP
    rowan.skill_points = FUSION_SP_COST
    donor_id = AstralWeavingService.get_eligible_abilities(session.party.active_members[1])[0]
    forge_res = AstralWeavingService.forge_fusion(session, "rowan", "radiant_slash", donor_id)
    assert forge_res.success is True
    assert rowan.skill_points == 0

    # Resolve toggle fused <-> normal
    ab_f, is_f, has_f = resolve_ability_for_character(rowan, "radiant_slash")
    assert ab_f is not None and is_f is True and has_f is True
    AstralWeavingService.toggle_fused_ability(rowan, "radiant_slash")
    ab_n, is_f2, has_f2 = resolve_ability_for_character(rowan, "radiant_slash")
    assert ab_n is not None and is_f2 is False and has_f2 is True

    # Dynamic VFX composition
    vfx_cfg = get_skill_vfx_config(ab_f.id)
    assert vfx_cfg is not None

    # Save v2 round-trip preserves bond & fusion
    assert session.save_game(slot_id=1) is True
    s2 = GameSession(save_manager=sm, seed=1)
    assert s2.load_game(slot_id=1) is True
    assert s2.party.astral_bonds.get("rowan") == "rachel"
    assert "radiant_slash" in s2.party.active_members[0].fused_abilities


def test_astral_weaving_modal_bond_and_fusion_and_combat_tab_toggle() -> None:
    import pygame

    from src.core.fsm import GameMode
    from src.data.enemies import create_enemy
    from src.frontends.pygame_ce.views.combat_view import CombatView
    from src.frontends.pygame_ce.views.menu_view import MenuView
    from src.systems.combat.round_combat import RoundCombat

    pygame.init()
    session = GameSession(seed=43)
    session.initialize_new_game()
    _unlock_all(session, "rowan")
    _unlock_all(session, "rachel")
    rowan = session.party.active_members[0]
    rowan.skill_points = FUSION_SP_COST

    session.transition_to(GameMode.MENU)
    mv = MenuView(session)
    mv.on_enter()
    mv.active_tab_idx = mv.tabs.index("Skill Trees")
    mv._on_tab_switched()
    mv._rebuild_ui()

    # Open Astral Weaving modal with [F] -> BOND mode
    mv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_f))
    assert mv.astral_weaving_open is True
    assert mv._astral_modal is not None
    assert mv._astral_modal.mode == "BOND"

    # Confirm bond with Rachel -> transitions to DIALOGUE with bond ritual tree
    mv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    assert session.party.astral_bonds.get("rowan") == "rachel"
    assert session.pending_banter_tree is not None
    assert session.current_mode == GameMode.DIALOGUE

    # Return to MENU and open modal again -> FUSE mode
    session.pending_banter_tree = None
    session.transition_to(GameMode.EXPLORATION)
    session.transition_to(GameMode.MENU)
    mv.on_enter()
    mv.active_tab_idx = mv.tabs.index("Skill Trees")
    mv._on_tab_switched()
    mv._rebuild_ui()
    mv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_f))
    assert mv._astral_modal is not None
    assert mv._astral_modal.mode == "FUSE"

    # Select radiant_slash + orchid_mist and forge fusion
    modal = mv._astral_modal
    modal.base_idx = modal.base_abilities.index("radiant_slash")
    modal.donor_idx = modal.donor_abilities.index("orchid_mist")
    modal._rebuild_ui()
    assert "Radiant Mist" in modal.last_preview_html
    mv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    assert rowan.skill_points == 0
    assert "radiant_slash" in rowan.fused_abilities

    # CombatView [TAB] toggle between [FUSED] and [NORM]
    enemies = [create_enemy("bramble_hound", "h1")]
    session.combat = RoundCombat(session.party, enemies, event_bus=session.event_bus, seed=7)
    cv = CombatView(session)
    cv.on_enter()
    cv.menu_mode = "SKILLS"
    cv.skill_index = rowan.learned_abilities.index("radiant_slash")
    cv._sync_ui(force=True)
    assert any("Radiant Mist" in btn.text for btn, _ in cv._skill_buttons)

    cv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_TAB))
    assert rowan.fused_abilities["radiant_slash"]["use_fused"] is False
    cv._sync_ui()
    assert any("Radiant Slash" in btn.text for btn, _ in cv._skill_buttons)

    cv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_TAB))
    assert rowan.fused_abilities["radiant_slash"]["use_fused"] is True
