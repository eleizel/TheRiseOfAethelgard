"""Tests for Astral Resonance meter, ASTRAL_VOID multipliers, KO/inn persistence, and encounter injection."""

from __future__ import annotations

import random

from src.core.session import GameSession
from src.data.enemies import create_enemy, generate_encounter_for_map
from src.entities.enemy import EnemyTribe
from src.systems.combat.action import ActionType, CombatAction
from src.systems.combat.round_combat import RoundCombat
from src.systems.progression.astral_weaving import (
    ASTRAL_RESONANCE_DRAIN,
    ASTRAL_RESONANCE_GAIN,
    AstralWeavingService,
    is_astrally_resonant,
    party_has_astral_resonance,
)


def test_resonance_gain_drain_and_persistence() -> None:
    session = GameSession(seed=10)
    session.initialize_new_game()
    rowan = session.party.active_members[0]
    rachel = session.party.active_members[1]
    # Unlock both trees and bond
    for cid in ("rowan", "rachel"):
        tree = session.skill_trees[cid]
        ch = next(m for m in session.party.active_members if m.id == cid)
        for nid in tree.nodes:
            tree.unlocked_nodes.add(nid)
            ab = tree.nodes[nid].unlocked_ability_id
            if ab and ab not in ch.learned_abilities:
                ch.learned_abilities.append(ab)

    assert AstralWeavingService.seal_bond(session, "rowan", "rachel").success is True
    rowan.skill_points = 5
    assert AstralWeavingService.forge_fusion(session, "rowan", "radiant_slash", "orchid_mist").success is True
    rowan.current_mp = 999
    rachel.current_mp = 999

    enemy = create_enemy("stareater_wisp", "void_1", level=5)
    enemy.stats.max_hp = 500
    enemy.current_hp = 500
    combat = RoundCombat(session.party, [enemy], event_bus=session.event_bus, seed=10)
    combat.queue_player_action(CombatAction("rowan", True, ActionType.ABILITY, "void_1", "radiant_slash"))
    combat.queue_player_action(CombatAction("rachel", True, ActionType.DEFEND))
    while combat.phase.name == "ACTION_EXECUTION":
        combat.step_next_action()
    assert rowan.astral_resonance == ASTRAL_RESONANCE_GAIN

    # Switch to normal -> drains by 4 (2:1 ratio)
    AstralWeavingService.toggle_fused_ability(rowan, "radiant_slash")
    combat.queue_player_action(CombatAction("rowan", True, ActionType.ABILITY, "void_1", "radiant_slash"))
    combat.queue_player_action(CombatAction("rachel", True, ActionType.DEFEND))
    while combat.phase.name == "ACTION_EXECUTION":
        combat.step_next_action()
    assert rowan.astral_resonance == ASTRAL_RESONANCE_GAIN - ASTRAL_RESONANCE_DRAIN

    # Inn rest does NOT clear Astral Resonance
    rowan.astral_resonance = 64
    assert is_astrally_resonant(rowan) is True
    assert party_has_astral_resonance(session.party) is True
    session.party.gold = 200
    assert session.rest_at_inn(50) is True
    assert rowan.astral_resonance == 64

    # KO does NOT clear Astral Resonance
    rowan.take_damage(9999)
    assert rowan.is_alive is False
    assert rowan.astral_resonance == 64


def test_resonance_injects_scaled_astral_void_in_non_safe_zones_only() -> None:
    rng = random.Random(123)
    saw_injected = False
    for _ in range(30):
        enemies = generate_encounter_for_map(
            "briarwood_verge",
            party_avg_level=15.0,
            rng=rng,
            astral_resonance_active=True,
        )
        for e in enemies:
            if e.is_astral_injection:
                assert e.tribe == EnemyTribe.ASTRAL_VOID
                assert e.level == 15
                saw_injected = True
    assert saw_injected is True

    # Safe zone never injects astral void
    safe = generate_encounter_for_map(
        "oakhaven_village_main",
        party_avg_level=15.0,
        rng=rng,
        astral_resonance_active=True,
    )
    assert all(not e.is_astral_injection for e in safe)


def test_resonant_character_deals_and_takes_1_5x_vs_astral_void() -> None:
    def _run_exchange(resonance: int) -> tuple[int, int]:
        session = GameSession(seed=77)
        session.initialize_new_game()
        rowan = session.party.active_members[0]
        rachel = session.party.active_members[1]
        rowan.astral_resonance = resonance
        rowan.current_hp = 500
        rowan.base_stats.max_hp = 500
        rachel.current_hp = 500
        rachel.base_stats.max_hp = 500

        void_foe = create_enemy("stareater_wisp", "void_test", level=5)
        void_foe.stats.max_hp = 500
        void_foe.current_hp = 500
        void_foe.abilities = ["basic_attack"]
        combat = RoundCombat(session.party, [void_foe], event_bus=session.event_bus, seed=77)
        combat._execute_action(CombatAction("rowan", True, ActionType.ATTACK, "void_test", "basic_attack"))
        combat._execute_action(CombatAction("void_test", False, ActionType.ATTACK, "rowan", "basic_attack"))
        dmg_dealt = 500 - void_foe.current_hp
        dmg_taken = 500 - rowan.current_hp
        return dmg_dealt, dmg_taken

    dealt_norm, taken_norm = _run_exchange(0)
    dealt_res, taken_res = _run_exchange(60)
    assert dealt_res > dealt_norm
    assert taken_res > taken_norm
