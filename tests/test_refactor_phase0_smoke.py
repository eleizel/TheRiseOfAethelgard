"""Fase 0 (ROADMAP_REFACTOR.md) smoke regression suite and frozen public contract checks.

Covers the 5 critical user flows before architectural refactors begin:
1. Game startup (`PygameApp` headless + view lifecycle)
2. Main menu (`TitleView`) and Camp menu (`MenuView` tabs)
3. Basic combat loop (`RoundCombat` + `CombatView` to victory and return)
4. Session save/load round-trip on disk (`FileStorageBackend` + `SaveManager`)
5. Screen transitions across all 7 active views (`TITLE`, `EXPLORATION`, `DIALOGUE`,
   `MENU`, `PARTY`, `SHOP`, `COMBAT`)
6. Frozen public contracts for core domain services and registries
"""

from __future__ import annotations

import os
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from src.core.fsm import GameMode, StateMachine
from src.core.persistence import FileStorageBackend, SaveMemento
from src.core.save_manager import SaveManager
from src.core.session import GameSession
from src.data.items import ITEM_REGISTRY  # loaded before story modules until Fase 2
from src.frontends.pygame_ce.app import PygameApp
from src.frontends.pygame_ce.music_engine import DynamicMusicEngine
from src.systems.combat.round_combat import ActionType, CombatAction, CombatPhase, RoundCombat
from src.systems.quests.quest_manager import QuestManager


def _new_headless_app(seed: int = 123, save_manager: SaveManager | None = None) -> PygameApp:
    session = GameSession(save_manager=save_manager, seed=seed)
    return PygameApp(session=session, music_engine=DynamicMusicEngine(), headless=True)


def test_phase0_smoke_game_startup_and_view_contracts() -> None:
    """Flow 1: Game boots cleanly in headless mode on TITLE with all 7 views wired."""
    app = _new_headless_app(seed=101)

    assert app.session.current_mode == GameMode.TITLE
    assert app.active_mode == GameMode.TITLE

    expected_view_modes = {
        GameMode.TITLE,
        GameMode.EXPLORATION,
        GameMode.COMBAT,
        GameMode.MENU,
        GameMode.PARTY,
        GameMode.SHOP,
        GameMode.DIALOGUE,
    }
    assert expected_view_modes.issubset(app.views.keys())

    for mode in expected_view_modes:
        view = app.views[mode]
        for method in ("on_enter", "on_exit", "handle_event", "update", "draw"):
            assert callable(getattr(view, method, None)), f"{mode.name} view missing {method}()"

    for _ in range(3):
        app.update(dt=0.016)
        app.draw()


def test_phase0_smoke_title_menu_and_camp_menu_navigation() -> None:
    """Flow 2: Start New Game from TitleView, open MenuView, cycle all tabs, return."""
    app = _new_headless_app(seed=202)
    session = app.session

    # Dismiss Title screen via keyboard on "New Game" (index 0) -> starts prologue_intro dialogue
    title_view = app.views[GameMode.TITLE]
    assert title_view.options[0] == "New Game"
    title_view.selected_index = 0
    title_view.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    app.update(dt=0.016)
    app.draw()

    assert session.current_mode == GameMode.DIALOGUE
    assert session.map_id == "oakhaven_village"
    assert [m.id for m in session.party.active_members] == ["rowan", "rachel"]
    assert session.quest_manager.is_quest_active("shadow_in_briarwood")

    # Complete prologue_intro dialogue -> transitions into EXPLORATION
    dlg_view = app.views[GameMode.DIALOGUE]
    while dlg_view.current_node is not None:
        dlg_view._advance_node()
    app.update(dt=0.016)
    app.draw()
    assert session.current_mode == GameMode.EXPLORATION

    # Dismiss Act I intro parchment if active so ExplorationView handles ESC
    exp_view = app.views[GameMode.EXPLORATION]
    if exp_view.act_intro_overlay.active:
        exp_view.act_intro_overlay.active = False
        exp_view._sync_hud()

    # Open Camp Menu via ESC
    exp_view.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
    app.update(dt=0.016)
    app.draw()
    assert session.current_mode == GameMode.MENU
    assert app.active_mode == GameMode.MENU

    # Cycle through every Camp Menu tab via right-arrow / rebuild and render
    menu_view = app.views[GameMode.MENU]
    for tab_idx in range(len(menu_view.tabs)):
        menu_view.active_tab_idx = tab_idx
        menu_view._rebuild_ui()
        app.update(dt=0.016)
        app.draw()

    # Return cleanly to Exploration
    menu_view.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
    app.update(dt=0.016)
    app.draw()
    assert session.current_mode == GameMode.EXPLORATION
    assert app.active_mode == GameMode.EXPLORATION


def test_phase0_smoke_basic_combat_loop_to_victory() -> None:
    """Flow 3: Basic combat runs rounds to victory, grants rewards, and returns to exploration."""
    from src.data.enemies import create_enemy

    app = _new_headless_app(seed=303)
    session = app.session
    session.initialize_new_game()
    app.update(dt=0.016)

    gold_before = session.party.gold
    enemy = create_enemy("thornvein_creeper", "smoke_creeper_1", level=1)
    enemy.current_hp = 1  # deterministic 1-turn finish for smoke test

    combat = RoundCombat(
        party=session.party,
        enemies=[enemy],
        event_bus=session.event_bus,
        seed=303,
    )
    session.combat = combat
    assert session.transition_to(GameMode.COMBAT) is True
    app.update(dt=0.016)
    app.draw()

    assert app.active_mode == GameMode.COMBAT
    assert combat.phase == CombatPhase.COMMAND_INPUT

    # Queue basic attacks for all active party members
    for member in list(combat.living_party):
        combat.queue_player_action(
            CombatAction(
                actor_id=member.id,
                is_player=True,
                action_type=ActionType.ATTACK,
                target_id=enemy.id,
                ability_id="basic_attack",
            )
        )

    # Step actions to victory
    steps = 0
    while combat.phase == CombatPhase.ACTION_EXECUTION and steps < 20:
        combat.step_next_action()
        steps += 1

    assert combat.phase == CombatPhase.VICTORY
    assert session.party.gold > gold_before

    # Render victory state and confirm via keyboard -> returns to EXPLORATION
    combat_view = app.views[GameMode.COMBAT]
    app.update(dt=0.016)
    app.draw()

    combat_view.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    app.update(dt=0.016)
    app.draw()
    assert session.current_mode == GameMode.EXPLORATION
    assert app.active_mode == GameMode.EXPLORATION


def test_phase0_smoke_session_save_and_load_on_disk(tmp_path: Path) -> None:
    """Flow 4: File-backed SaveManager persists and restores full session state & corrupt recovery."""
    backend = FileStorageBackend(base_dir=tmp_path)
    save_mgr = SaveManager(backend=backend)

    session = GameSession(save_manager=save_mgr, seed=404)
    session.initialize_new_game()
    session.map_id = "oakhaven_village_main"
    session.player_x = 15
    session.player_y = 9
    session.player_pixel_x = 480.5
    session.player_pixel_y = 304.25
    session.party.gold = 915
    session.party.add_item("mana_draught", 4)
    session.party.quest_flags["phase0_smoke_flag"] = True
    session.quest_manager.start_quest("bramble_hound_cull")
    session.quest_manager.on_enemy_defeated("bramble_hound", 3)

    assert session.save_game(slot_id=1) is True
    assert (tmp_path / "save_slot_1.json").exists()

    summary = save_mgr.get_slot_summary(slot_id=1)
    assert summary.exists is True
    assert summary.map_id == "oakhaven_village_main"
    assert summary.party_leader_name == "Rowan"
    assert summary.party_count == 2

    restored = GameSession(save_manager=save_mgr, seed=1)
    assert restored.load_game(slot_id=1) is True
    assert restored.map_id == "oakhaven_village_main"
    assert (restored.player_x, restored.player_y) == (15, 9)
    assert (restored.player_pixel_x, restored.player_pixel_y) == (480.5, 304.25)
    assert restored.party.gold == 915
    assert restored.party.quest_flags.get("phase0_smoke_flag") is True
    assert restored.quest_manager.is_quest_active("bramble_hound_cull")
    assert restored.quest_manager.active_quests["bramble_hound_cull"].current_count == 3

    # Corrupt file is safely quarantined to .corrupt.json
    corrupt_target = tmp_path / "save_slot_2.json"
    corrupt_target.write_text("{corrupt", encoding="utf-8")
    assert save_mgr.load_game(slot_id=2) is None
    assert save_mgr.last_load_error is not None
    assert (tmp_path / "save_slot_2.corrupt.json").exists()


def test_phase0_smoke_all_screen_transitions_and_resize() -> None:
    """Flow 5: Full screen transition matrix across all 7 PygameApp views + resize handling."""
    from src.data.enemies import create_enemy

    app = _new_headless_app(seed=505)
    session = app.session
    session.initialize_new_game()
    app.update(dt=0.016)
    app.draw()

    exp_view = app.views[GameMode.EXPLORATION]
    exp_view.act_intro_overlay.active = False

    def _step(target: GameMode) -> None:
        assert session.transition_to(target) is True, f"Transition to {target.name} failed"
        app.update(dt=0.016)
        app.draw()
        assert app.active_mode == target

    # EXPLORATION -> DIALOGUE -> EXPLORATION
    session.pending_dialogue_id = "oakhaven_inn_watcher"
    _step(GameMode.DIALOGUE)
    _step(GameMode.EXPLORATION)

    # EXPLORATION -> MENU -> EXPLORATION
    _step(GameMode.MENU)
    _step(GameMode.EXPLORATION)

    # EXPLORATION -> PARTY -> EXPLORATION
    _step(GameMode.PARTY)
    _step(GameMode.EXPLORATION)

    # EXPLORATION -> SHOP -> EXPLORATION
    session.pending_shop_id = "oakhaven_shop"
    _step(GameMode.SHOP)
    _step(GameMode.EXPLORATION)

    # EXPLORATION -> COMBAT -> EXPLORATION
    session.combat = RoundCombat(
        party=session.party,
        enemies=[create_enemy("bramble_hound", "trans_hound_1")],
        event_bus=session.event_bus,
        seed=505,
    )
    _step(GameMode.COMBAT)
    _step(GameMode.EXPLORATION)

    # Resize active view cleanly
    app.ui_manager.set_window_size(1600, 900)
    active_view = app._get_active_view()
    if hasattr(active_view, "on_resize"):
        active_view.on_resize(1600, 900)
    app.update(dt=0.016)
    app.draw()

    # EXPLORATION -> MENU -> TITLE
    _step(GameMode.MENU)
    _step(GameMode.TITLE)


def test_phase0_frozen_public_contracts() -> None:
    """Contract freeze: key domain classes, FSM modes, and registries keep their public API."""
    from src.data.abilities import ABILITY_REGISTRY
    from src.data.classes import CLASS_REGISTRY
    from src.data.dialogues import DIALOGUE_REGISTRY, get_dialogue_tree
    from src.data.enemies import ENEMY_TEMPLATES, create_enemy, generate_encounter_for_map
    from src.data.quests import QUEST_REGISTRY
    from src.data.skill_trees import CHARACTER_TREES

    # GameSession public methods
    for method in (
        "initialize_new_game",
        "transition_to",
        "rest_at_inn",
        "has_character",
        "unlock_character",
        "create_memento",
        "restore_from_memento",
        "save_game",
        "load_game",
    ):
        assert callable(getattr(GameSession, method, None)), f"GameSession missing {method}"

    # StateMachine / GameMode contract
    fsm = StateMachine(GameMode.TITLE)
    for mode_name in (
        "TITLE",
        "EXPLORATION",
        "COMBAT",
        "DIALOGUE",
        "MENU",
        "PARTY",
        "SHOP",
        "GAME_OVER",
        "VICTORY",
    ):
        assert hasattr(GameMode, mode_name)
    assert fsm.current_mode == GameMode.TITLE

    # SaveManager & SaveMemento contract
    for method in ("save_game", "load_game", "get_slot_summary", "delete_slot"):
        assert callable(getattr(SaveManager, method, None))
    assert callable(getattr(SaveMemento, "to_dict", None))
    assert callable(getattr(SaveMemento, "from_dict", None))

    # QuestManager & RoundCombat contracts
    for method in (
        "start_quest",
        "initialize_auto_quests",
        "is_quest_active",
        "is_quest_completed",
        "is_step_active",
        "is_step_completed",
        "on_dialogue_started",
        "on_dialogue_choice",
        "on_dialogue_finished",
        "on_player_moved",
        "on_enemy_defeated",
        "on_inventory_changed",
        "on_flag_set",
        "to_dict",
        "load_dict",
    ):
        assert callable(getattr(QuestManager, method, None))

    for method in ("queue_player_action", "cancel_last_player_action", "step_next_action"):
        assert callable(getattr(RoundCombat, method, None))

    # Registries & factories
    assert ITEM_REGISTRY and ABILITY_REGISTRY and CLASS_REGISTRY and CHARACTER_TREES
    assert ENEMY_TEMPLATES and QUEST_REGISTRY and DIALOGUE_REGISTRY
    assert callable(get_dialogue_tree)
    assert callable(create_enemy)
    assert callable(generate_encounter_for_map)
