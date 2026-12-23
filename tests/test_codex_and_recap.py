"""Tests for Kingdom Codex (Bestiary with EnemyTribe) and Story Recap."""

from __future__ import annotations

from src.core.persistence import MemoryStorageBackend
from src.core.save_manager import SaveManager
from src.core.session import GameSession
from src.data.enemies import ENEMY_TEMPLATES
from src.entities.enemy import EnemyTribe
from src.systems.codex.codex_service import CodexService


def test_codex_bestiary_tracking_and_persistence() -> None:
    backend = MemoryStorageBackend()
    sm = SaveManager(backend=backend)
    session = GameSession(save_manager=sm, seed=10)
    session.initialize_new_game()

    CodexService.record_enemies_seen(session, ["stareater_wisp", "bramble_hound"])
    CodexService.record_enemies_defeated(session, ["stareater_wisp"])
    session.party.record_enemy_affinity("stareater_wisp", "HOLY", is_weakness=True)

    seen, total = CodexService.get_completion_summary(session)
    assert seen == 2
    assert total == len(ENEMY_TEMPLATES)

    entries = {e.template_id: e for e in CodexService.get_bestiary_entries(session)}
    assert entries["stareater_wisp"].tribe == EnemyTribe.ASTRAL_VOID
    assert entries["stareater_wisp"].defeated_count == 1
    assert "HOLY" in entries["stareater_wisp"].known_weaknesses

    assert session.save_game(slot_id=1) is True
    s2 = GameSession(save_manager=sm, seed=1)
    assert s2.load_game(slot_id=1) is True
    assert CodexService.get_completion_summary(s2) == (2, len(ENEMY_TEMPLATES))


def test_story_recap_advances_with_flags() -> None:
    session = GameSession(seed=11)
    session.initialize_new_game()
    h1, _ = CodexService.build_story_recap(session)
    assert "Act I" in h1

    session.party.quest_flags["varrick_defeated"] = True
    h2, _ = CodexService.build_story_recap(session)
    assert "Act II" in h2

    session.party.quest_flags["campaign_complete"] = True
    h_ep, _ = CodexService.build_story_recap(session)
    assert "Epilogue" in h_ep


def test_codex_modal_bestiary_filter_and_recap_ui() -> None:
    import pygame

    from src.frontends.pygame_ce.views.menu_view import MenuView

    pygame.init()
    session = GameSession(seed=12)
    session.initialize_new_game()
    CodexService.record_enemies_seen(session, ["stareater_wisp", "bramble_hound"])
    CodexService.record_enemies_defeated(session, ["stareater_wisp"])
    session.party.record_enemy_affinity("stareater_wisp", "HOLY", is_weakness=True)

    mv = MenuView(session)
    mv.on_enter()
    mv.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_c))
    assert mv.codex_open is True
    assert mv._codex_modal is not None
    assert len(mv._codex_modal._entry_buttons) == 2

    # Filter by ASTRAL_VOID
    mv._codex_modal.tribe_idx = mv._codex_modal.TRIBE_FILTERS.index("ASTRAL_VOID")
    mv._codex_modal._rebuild_ui()
    assert len(mv._codex_modal._entry_buttons) == 1
    assert "ASTRAL_VOID" in mv._codex_modal.last_detail_html
    assert "HOLY" in mv._codex_modal.last_detail_html

    # Switch to RECAP tab
    mv._codex_modal.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_e))
    assert mv._codex_modal.view_mode == "RECAP"
    assert "Act I" in mv._codex_modal.last_detail_html

    mv._codex_modal.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
    assert mv.codex_open is False


def test_exploration_view_displays_and_dismisses_load_recap_overlay() -> None:
    import pygame

    from src.frontends.pygame_ce.views.exploration_view import ExplorationView

    pygame.init()
    backend = MemoryStorageBackend()
    sm = SaveManager(backend=backend)
    s1 = GameSession(save_manager=sm, seed=13)
    s1.initialize_new_game()
    assert s1.save_game(slot_id=1) is True

    s2 = GameSession(save_manager=sm, seed=14)
    assert s2.load_game(slot_id=1) is True
    assert getattr(s2, "pending_load_recap", None) is not None

    ev = ExplorationView(s2)
    ev.on_enter()
    ev.act_intro_overlay.active = False
    assert ev._recap_overlay is not None
    assert s2.pending_load_recap is None

    screen = pygame.Surface((1280, 720))
    ev.draw_screen_overlay(screen)

    ev.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
    assert ev._recap_overlay is None
