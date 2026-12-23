"""Tests for Bounty Contracts lifecycle and Sanctum Boss Rush Arena."""

from __future__ import annotations

from src.core.session import GameSession
from src.data.story.bounty_and_arena_data import BOSS_RUSH_STAGES
from src.systems.combat.boss_rush import BossRushManager, BountyManager


def test_bounty_contract_accept_kill_and_claim() -> None:
    session = GameSession(seed=30)
    session.initialize_new_game()
    gold_before = session.party.gold

    ok, _ = BountyManager.accept_contract(session, "bounty_briar_hounds")
    assert ok is True
    assert BountyManager.claim_contract(session, "bounty_briar_hounds")[0] is False

    ready = BountyManager.record_kills(session, ["bramble_hound"] * 4)
    assert "bounty_briar_hounds" in ready

    claimed, _ = BountyManager.claim_contract(session, "bounty_briar_hounds")
    assert claimed is True
    assert session.party.gold > gold_before
    assert session.party.has_item("frontier_scrap_iron", 2)


def test_boss_rush_sequential_stages_and_completion_reward() -> None:
    session = GameSession(seed=31)
    session.initialize_new_game()

    stage0 = BossRushManager.start_rush(session)
    assert len(stage0) == 1
    assert stage0[0].sprite_id == BOSS_RUSH_STAGES[0][0]

    for _ in range(len(BOSS_RUSH_STAGES) - 1):
        ok, next_enemies, _ = BossRushManager.advance_stage(session)
        assert ok is True and next_enemies is not None

    done, final_enemies, _ = BossRushManager.advance_stage(session)
    assert done is True and final_enemies is None
    assert session.party.quest_flags.get("boss_rush_cleared") is True
    assert session.party.has_item("rune_starlight_ward", 1)


def test_bounty_board_dialogue_accept_progress_and_claim_via_controller() -> None:
    from src.systems.dialogue.dialogue_controller import DialogueController
    from src.systems.exploration.map_data import load_map

    expected_triggers = {
        "inn_interior_oakhaven": "bounty_board_oakhaven",
        "amberfell_inn_interior": "bounty_board_amberfell",
        "broken_light_priory": "bounty_board_priory",
        "capital_safehouse_tavern": "bounty_board_capital",
        "void_nexus_core_gate": "sanctum_boss_rush_altar",
    }
    for map_id, dlg_id in expected_triggers.items():
        tm = load_map(map_id)
        assert any(t.dialogue_id == dlg_id for t in tm.triggers), f"Missing {dlg_id} in {map_id}"

    session = GameSession(seed=32)
    session.initialize_new_game()
    ctrl = DialogueController(session)

    outcome = ctrl.prepare_dialogue("bounty_board_oakhaven")
    start_node = outcome.tree.get_node(outcome.tree.start_node_id)
    accept_choice = next(c for c in start_node.choices if "Pack of Briarwood" in c.text)
    accept_node = outcome.tree.get_node(accept_choice.target_node_id)
    assert accept_node.action_trigger == "ACCEPT_BOUNTY:bounty_briar_hounds"
    ctrl.execute_action_trigger(accept_node.action_trigger)

    BountyManager.record_kills(session, ["bramble_hound"] * 4)
    gold_before = session.party.gold
    outcome2 = ctrl.prepare_dialogue("bounty_board_oakhaven")
    start2 = outcome2.tree.get_node(outcome2.tree.start_node_id)
    claim_choice = next(c for c in start2.choices if "[CLAIM]" in c.text)
    claim_node = outcome2.tree.get_node(claim_choice.target_node_id)
    assert claim_node.action_trigger == "CLAIM_BOUNTY:bounty_briar_hounds"
    ctrl.execute_action_trigger(claim_node.action_trigger)
    assert session.party.gold > gold_before
    assert session.party.has_item("frontier_scrap_iron", 2)


def test_boss_rush_dialogue_and_combat_view_chains_all_stages() -> None:
    import pygame

    from src.core.fsm import GameMode
    from src.frontends.pygame_ce.views.combat_view import CombatView
    from src.systems.combat.round_combat import CombatPhase
    from src.systems.dialogue.dialogue_controller import DialogueController

    pygame.init()
    session = GameSession(seed=33)
    session.initialize_new_game()
    ctrl = DialogueController(session)

    locked = ctrl.prepare_dialogue("sanctum_boss_rush_altar")
    assert locked.tree.get_node(locked.tree.start_node_id).choices == []

    session.party.quest_flags["singularity_defeated"] = True
    unlocked = ctrl.prepare_dialogue("sanctum_boss_rush_altar")
    start_node = unlocked.tree.get_node(unlocked.tree.start_node_id)
    rush_choice = next(c for c in start_node.choices if "Challenge" in c.text)
    rush_node = unlocked.tree.get_node(rush_choice.target_node_id)
    assert rush_node.action_trigger == "START_BOSS_RUSH"

    session.party.active_members[0].astral_resonance = 44
    ctrl.execute_action_trigger("START_BOSS_RUSH")
    assert session.current_mode == GameMode.COMBAT
    assert session.boss_rush_state["active"] is True
    assert session.boss_rush_state["stage"] == 0

    cv = CombatView(session)
    cv.on_enter()
    for stage_idx in range(len(BOSS_RUSH_STAGES)):
        assert session.combat.enemies[0].sprite_id == BOSS_RUSH_STAGES[stage_idx][0]
        session.combat.phase = CombatPhase.VICTORY
        cv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
        if stage_idx < len(BOSS_RUSH_STAGES) - 1:
            assert session.current_mode == GameMode.COMBAT
            assert session.boss_rush_state["stage"] == stage_idx + 1
            assert session.party.active_members[0].astral_resonance == 44

    assert session.current_mode == GameMode.EXPLORATION
    assert session.party.quest_flags.get("boss_rush_cleared") is True
    assert "sanctum_champion" in session.achievements
