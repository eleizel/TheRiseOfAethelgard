"""Regression tests for unbroken MQ1-MQ22 auto-chaining and save-restore reconciliation."""

from __future__ import annotations

import json
from pathlib import Path

from src.core.session import GameSession
from src.data.dialogues import get_dialogue_tree
from src.data.quests import QUEST_REGISTRY
from src.systems.quests.quest_models import ObjectiveType, QuestCategory, QuestDefinition, QuestStep


def test_all_main_quests_auto_start_in_unbroken_chain() -> None:
    main_quests = [q for q in QUEST_REGISTRY.values() if q.category == QuestCategory.MAIN]
    assert len(main_quests) == 22

    for q in main_quests:
        assert q.auto_start is True, f"Main quest '{q.id}' must have auto_start=True"

    session = GameSession(seed=7)
    session.initialize_new_game()
    qm = session.quest_manager
    assert qm.is_quest_active("shadow_in_briarwood")

    # Walk the full MQ1 -> MQ22 spine by completing each active MAIN quest's steps
    completed_main = []
    for _ in range(22):
        active_main = [
            qid for qid in qm.active_quests if QUEST_REGISTRY[qid].category == QuestCategory.MAIN
        ]
        assert len(active_main) == 1, f"Expected 1 active MAIN quest, got {active_main}"
        qid = active_main[0]
        completed_main.append(qid)

        max_steps = len(QUEST_REGISTRY[qid].steps)
        for _ in range(max_steps + 1):
            if not qm.is_quest_active(qid):
                break
            step = qm.get_current_step(qid)
            assert step is not None
            if step.objective_type == ObjectiveType.DIALOGUE_CHOICE:
                qm.on_dialogue_choice(step.target_id, step.node_id or "", step.choice_index or 0)
            elif step.objective_type == ObjectiveType.REACH_PROXIMITY:
                px, py = step.target_pos if step.target_pos is not None else (0.0, 0.0)
                qm.on_player_moved(step.map_id or "", px, py, target_positions={step.target_id: (px, py)})
            elif step.objective_type == ObjectiveType.KILL_ENEMY:
                qm.on_enemy_defeated(step.target_id, step.required_count)
            elif step.objective_type == ObjectiveType.TALK_TO_NPC:
                qm.on_dialogue_finished(step.target_id)
            elif step.objective_type == ObjectiveType.ENTER_MAP:
                qm.on_player_moved(step.target_id, 0.0, 0.0)
            elif step.objective_type == ObjectiveType.FLAG_SET:
                session.party.quest_flags[step.target_id] = True
                qm.on_flag_set(step.target_id)
            else:
                raise AssertionError(f"Unhandled objective type: {step.objective_type}")
        else:
            raise AssertionError(
                f"Quest '{qid}' did not complete within {max_steps} steps "
                f"(stuck on step {qm.get_current_step(qid)})"
            )

    assert len(completed_main) == 22
    assert completed_main[0] == "shadow_in_briarwood"
    assert completed_main[-1] == "the_terraformed_throne"


def test_mq1_to_mq2_auto_starts_and_tracks_main_over_sidequest() -> None:
    session = GameSession(seed=11)
    session.initialize_new_game()
    qm = session.quest_manager

    qm.start_quest("find_lyra")
    qm.set_tracked_quest("shadow_in_briarwood")

    qm.on_dialogue_choice("elder_tomas", "elder_choices", 2)
    step = qm.get_current_step("shadow_in_briarwood")
    px, py = step.target_pos if step is not None and step.target_pos is not None else (0.0, 0.0)
    qm.on_player_moved("briarwood_verge", px, py, target_positions={"talk_treant_boss": (px, py)})
    qm.on_enemy_defeated("corrupted_treant", 1)
    qm.on_dialogue_finished("elder_tomas")

    assert qm.is_quest_completed("shadow_in_briarwood")
    assert qm.is_quest_active("whispers_in_the_roots")
    assert qm.tracked_quest_id == "whispers_in_the_roots"


def test_legacy_save_at_act1_end_recovers_act2_intro_and_mq4_to_mq6_flow() -> None:
    session = GameSession(seed=19)
    session.initialize_new_game()
    memento = session.create_memento(slot_id=1)
    memento.map_id = "amberfell_pass_north"
    memento.party["quest_flags"] = {
        "met_elder": True,
        "lyra_rescued": True,
        "prologue_complete": True,
        "root_font_sealed": True,
        "whispers_in_the_roots_completed": True,
        "oakhaven_north_unlocked": True,
        "varrick_defeated": True,
        "act1_complete": True,
        "amberfell_route_open": True,
    }
    memento.party["quests"] = {
        "active_quests": {},
        "completed_quests": [
            "briarwood_monolith",
            "find_lyra",
            "shadow_in_briarwood",
            "whispers_in_the_roots",
            "the_seal_in_the_ashes",
        ],
        "tracked_quest_id": None,
    }

    restored = GameSession(seed=19)
    restored.restore_from_memento(memento)

    qm = restored.quest_manager
    assert restored.pending_act_intro_id == "act2"
    assert qm.is_quest_active("gates_of_amberfell")
    assert qm.tracked_quest_id == "gates_of_amberfell"

    # Play through MQ4 -> MQ5 -> MQ6 start
    qm.on_player_moved("amberfell_town", 1180.0, 360.0)
    qm.on_dialogue_finished("jack_amberfell_intro")
    assert qm.is_quest_completed("gates_of_amberfell")
    assert qm.is_quest_active("tracks_in_greywood")

    qm.on_player_moved("greywood_mire_west", 640.0, 90.0)
    qm.on_player_moved("greywood_spore_hollow", 90.0, 360.0)
    qm.on_enemy_defeated("verdant_abomination", 1)
    qm.on_dialogue_finished("jack_join_dialogue")

    assert qm.is_quest_completed("tracks_in_greywood")
    assert restored.party.quest_flags.get("mq5_complete") is True
    assert qm.is_quest_active("lyceum_archive")


def test_presatisfied_flag_set_step_auto_advances() -> None:
    from src.systems.quests.quest_manager import QuestManager

    reg = {
        "q_flag_test": QuestDefinition(
            id="q_flag_test",
            title="Flag Test",
            category=QuestCategory.MAIN,
            description="Test pre-satisfied flag",
            auto_start=True,
            steps=(
                QuestStep(
                    id="wait_flag",
                    description="Flag already set",
                    objective_type=ObjectiveType.FLAG_SET,
                    target_id="already_done",
                ),
            ),
        )
    }
    session = GameSession(seed=5)
    session.initialize_new_game()
    session.party.quest_flags["already_done"] = True
    qm = QuestManager(registry=reg, event_bus=session.event_bus, party=session.party)
    qm.start_quest("q_flag_test")

    assert qm.is_quest_completed("q_flag_test")


def test_capital_aqueducts_cistern_exit_is_gated_by_mq15_complete() -> None:
    map_path = Path("assets/maps/capital_aqueducts_cistern/map.json")
    data = json.loads(map_path.read_text(encoding="utf-8"))
    exit_trigger = next(t for t in data["triggers"] if t["id"] == "exit_to_royal_crypts")
    assert exit_trigger["required_flag"] == "mq15_complete"
    assert exit_trigger["locked_dialogue_id"] == "aqueduct_crypts_locked"
    tree = get_dialogue_tree("aqueduct_crypts_locked")
    assert tree.id == "aqueduct_crypts_locked"


def test_no_boss_or_quest_target_spawns_in_random_encounters() -> None:
    import random

    from src.data.enemies import MAP_LEVEL_BANDS, generate_encounter_for_map
    from src.entities.enemy import EnemyTier

    quest_targets = {
        step.target_id
        for q in QUEST_REGISTRY.values()
        for step in q.steps
        if step.objective_type == ObjectiveType.KILL_ENEMY and step.required_count == 1
    }
    rng = random.Random(123)
    for map_id in MAP_LEVEL_BANDS:
        for _ in range(50):
            enemies = generate_encounter_for_map(map_id, rng=rng)
            for enemy in enemies:
                assert enemy.tier != EnemyTier.BOSS, f"Boss '{enemy.sprite_id}' spawned in {map_id}"
                assert enemy.sprite_id not in quest_targets, (
                    f"Quest target '{enemy.sprite_id}' spawned randomly in {map_id}"
                )


def test_verdant_abomination_outside_greywood_does_not_trigger_jack_dialogue() -> None:
    import os

    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    import pygame

    from src.data.enemies import create_enemy
    from src.frontends.pygame_ce.views.combat_view import CombatView
    from src.systems.combat.round_combat import CombatPhase, RoundCombat

    pygame.init()
    if pygame.display.get_surface() is None:
        pygame.display.set_mode((640, 360))

    session = GameSession(seed=99)
    session.initialize_new_game()
    session.map_id = "amberfell_pass_south"

    abom = create_enemy("verdant_abomination", "verdant_abomination_1")
    abom.current_hp = 0
    combat = RoundCombat(party=session.party, enemies=[abom], event_bus=session.event_bus, seed=1)
    combat.phase = CombatPhase.VICTORY
    session.combat = combat

    cv = CombatView(session)
    cv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    assert getattr(session, "pending_dialogue_id", None) is None
    assert not session.party.quest_flags.get("verdant_abomination_defeated")

    # Inside greywood_spore_hollow it triggers jack_join_dialogue
    session.map_id = "greywood_spore_hollow"
    session.combat = combat
    cv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    assert session.pending_dialogue_id == "jack_join_dialogue"
    assert session.party.quest_flags.get("verdant_abomination_defeated") is True
