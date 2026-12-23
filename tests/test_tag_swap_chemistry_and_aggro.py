"""Tests for Tag-Swap, Elemental Chemistry reactions, and Threat/Aggro + Enemy Intents."""

from __future__ import annotations

from src.core.session import GameSession
from src.data.enemies import create_enemy
from src.entities.ability_models import AbilityElement
from src.entities.actor import ActiveStatus, StatusType
from src.systems.combat.elemental_chemistry import evaluate_chemistry
from src.systems.combat.round_combat import RoundCombat


def test_elemental_chemistry_all_four_reactions() -> None:
    # 1. EARTH + BURN -> Detonation
    det = evaluate_chemistry(
        AbilityElement.EARTH, [ActiveStatus(StatusType.BURN, 2)], base_damage=20
    )
    assert det is not None and det.name == "Detonation"
    assert det.consume_status == StatusType.BURN and det.bonus_damage >= 8

    # 2. POISON + BLEED -> Virulent Blight
    vb = evaluate_chemistry(
        AbilityElement.EARTH,
        [ActiveStatus(StatusType.BLEED, 2)],
        base_damage=10,
        applied_status=StatusType.POISON,
    )
    assert vb is not None and vb.name == "Virulent Blight"
    assert vb.inflict_status == StatusType.WEAKEN

    # 3. FROST + VULNERABLE -> Shatter
    sh = evaluate_chemistry(
        AbilityElement.FROST, [ActiveStatus(StatusType.VULNERABLE, 2)], base_damage=20
    )
    assert sh is not None and sh.name == "Shatter"
    assert sh.inflict_status == StatusType.STUN

    # 4. HOLY + negative status -> Solar Purge
    sp = evaluate_chemistry(
        AbilityElement.HOLY, [ActiveStatus(StatusType.POISON, 2)], base_damage=20
    )
    assert sp is not None and sp.name == "Solar Purge" and sp.bonus_damage >= 6


def test_tag_swap_rules_and_enemy_intents() -> None:
    session = GameSession(seed=5)
    session.initialize_new_game()
    session.unlock_character("lyra")
    session.unlock_character("caelen")
    session.unlock_character("jack")  # goes to reserve_members

    enemies = [create_enemy("bramble_hound", "h1")]
    combat = RoundCombat(session.party, enemies, event_bus=session.event_bus, seed=5)

    # Slot 0 is locked
    assert combat.can_swap_member(0, 0)[0] is False
    # Living swap in slot 1 succeeds once per round
    ok, _ = combat.swap_active_member(1, 0)
    assert ok is True
    assert session.party.active_members[1].id == "jack"
    assert combat.can_swap_member(2, 0)[0] is False

    # Intents generated for living enemies
    intents = combat.get_enemy_intents()
    assert "h1" in intents
    assert intents["h1"]["intent"] in ("ATTACK", "MAGIC", "SUPPORT", "CHARGE")
    assert intents["h1"]["target_name"] == "Rowan"  # vanguard bonus threat


def test_combat_view_tag_swap_ui_flow() -> None:
    import pygame

    from src.frontends.pygame_ce.views.combat_view import CombatView

    pygame.init()
    session = GameSession(seed=6)
    session.initialize_new_game()
    session.unlock_character("lyra")
    session.unlock_character("caelen")
    session.unlock_character("jack")  # reserve_members[0]

    enemies = [create_enemy("bramble_hound", "h1")]
    session.combat = RoundCombat(session.party, enemies, event_bus=session.event_bus, seed=6)
    cv = CombatView(session)
    cv.on_enter()
    assert "Swap" in cv.main_options

    # Slot 0 (Rowan) cannot swap
    cv.main_index = cv.main_options.index("Swap")
    cv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    assert cv.menu_mode == "MAIN"

    # Rowan defends -> Slot 1 (Rachel) active
    cv.main_index = cv.main_options.index("Defend")
    cv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))

    # Rachel swaps with Jack
    cv.main_index = cv.main_options.index("Swap")
    cv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    assert cv.menu_mode == "SWAP"
    cv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    assert cv.menu_mode == "MAIN"
    assert session.party.active_members[1].id == "jack"
    assert "jack" in cv.party_anim_states
    assert session.combat.swaps_used_this_round == 1

    # Second swap in same round is blocked
    cv.main_index = cv.main_options.index("Swap")
    cv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    assert cv.menu_mode == "MAIN"


def test_virulent_blight_extends_status_duration_in_round_combat() -> None:
    from src.data.abilities import ABILITY_REGISTRY
    from src.entities.ability_models import AbilityDefinition, AbilityElement, TargetScope
    from src.entities.actor import ActiveStatus, StatusType
    from src.systems.combat.round_combat import ActionType, CombatAction, CombatPhase

    session = GameSession(seed=7)
    session.initialize_new_game()
    rowan = session.party.active_members[0]
    enemy = create_enemy("bramble_hound", "h1")
    enemy.stats.max_hp = 500
    enemy.current_hp = 500
    enemy.statuses.append(ActiveStatus(status=StatusType.POISON, duration=2, magnitude=5))

    combat = RoundCombat(session.party, [enemy], event_bus=session.event_bus, seed=7)
    test_ab_id = "_test_bleed_strike"
    ABILITY_REGISTRY[test_ab_id] = AbilityDefinition(
        id=test_ab_id,
        name="Test Bleed Strike",
        description="",
        mp_cost=0,
        power=20,
        element=AbilityElement.PHYSICAL,
        scope=TargetScope.SINGLE_ENEMY,
        status_inflict="BLEED",
        status_chance=1.0,
    )
    try:
        combat.action_queue = [
            CombatAction(
                actor_id=rowan.id,
                is_player=True,
                action_type=ActionType.ABILITY,
                ability_id=test_ab_id,
                target_id=enemy.id,
            )
        ]
        combat.phase = CombatPhase.ACTION_EXECUTION
        res = combat.step_next_action()
        assert res is not None
        poison_st = next(s for s in enemy.statuses if s.status == StatusType.POISON)
        bleed_st = next(s for s in enemy.statuses if s.status == StatusType.BLEED)
        weaken_st = next(s for s in enemy.statuses if s.status == StatusType.WEAKEN)
        assert poison_st.duration == 4
        assert bleed_st.duration == 5
        assert weaken_st.duration == 2
        assert any("Virulent Blight" in msg for msg in combat.combat_log)
    finally:
        ABILITY_REGISTRY.pop(test_ab_id, None)
