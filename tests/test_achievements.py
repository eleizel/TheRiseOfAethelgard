"""Tests for V2-4.2: AchievementManager, EventBus notifications, Steamworks adapter, and persistence."""

from __future__ import annotations

from typing import Any

from src.core.events import AchievementUnlockedEvent
from src.core.new_game_plus import initialize_new_game_plus
from src.core.save_manager import SaveManager
from src.core.session import GameSession
from src.systems.achievements import (
    ACHIEVEMENT_REGISTRY,
    AchievementManager,
    NullAchievementBackend,
    SteamworksAchievementAdapter,
)


def test_achievement_registry_has_12_unique_entries() -> None:
    assert len(ACHIEVEMENT_REGISTRY) >= 12
    for ach_id, defn in ACHIEVEMENT_REGISTRY.items():
        assert defn.id == ach_id
        assert defn.title.strip()
        assert defn.description.strip()


def test_unlock_is_idempotent_and_emits_event() -> None:
    session = GameSession(seed=7)
    events: list[AchievementUnlockedEvent] = []
    session.event_bus.subscribe(AchievementUnlockedEvent, events.append)

    assert AchievementManager.unlock(session, "first_victory", backend=NullAchievementBackend()) is True
    assert AchievementManager.unlock(session, "first_victory", backend=NullAchievementBackend()) is False
    assert AchievementManager.unlock(session, "nonexistent_ach") is False

    assert session.achievements == ["first_victory"]
    assert len(events) == 1
    assert events[0].achievement_id == "first_victory"


def test_steamworks_adapter_graceful_fallback_and_stub_client() -> None:
    adapter = SteamworksAchievementAdapter()
    assert adapter.available is False
    assert adapter.unlock_achievement("first_victory") is False

    class _FakeUserStats:
        def __init__(self) -> None:
            self.unlocked: list[str] = []
            self.stored = False

        def SetAchievement(self, ach_id: str) -> None:  # noqa: N802
            self.unlocked.append(ach_id)

        def StoreStats(self) -> None:  # noqa: N802
            self.stored = True

    class _FakeSteam:
        def __init__(self) -> None:
            self.UserStats = _FakeUserStats()

    fake = _FakeSteam()
    stub_adapter = SteamworksAchievementAdapter(steam_client=fake)
    assert stub_adapter.available is True
    assert stub_adapter.unlock_achievement("act1_complete") is True
    assert fake.UserStats.unlocked == ["act1_complete"]
    assert fake.UserStats.stored is True


def test_evaluate_session_unlocks_campaign_and_v2_milestones() -> None:
    session = GameSession(seed=11)
    session.initialize_new_game()

    rowan = session.party.active_members[0]
    rowan.astral_resonance = 65
    rowan.fused_abilities["radiant_slash"] = {"base_ability_id": "radiant_slash", "use_fused": True}
    session.party.astral_bonds = {"rowan": "rachel", "rachel": "rowan"}
    session.party.equipment_upgrades["iron_sword"] = 3
    session.party.quest_flags["varrick_defeated"] = True
    session.party.quest_flags["boss_rush_cleared"] = True
    session.party.quest_flags["echo_first_star_defeated"] = True
    session.party.quest_flags["campaign_complete"] = True
    session.party.quest_flags["bounties"] = {"active": [], "completed": ["bounty_01"], "progress": {}}
    session.ng_plus_cycle = 1

    unlocked = AchievementManager.evaluate_session(session, combat_won=True)
    expected = {
        "first_victory",
        "act1_complete",
        "first_astral_bond",
        "first_fusion",
        "astral_resonant_victory",
        "master_forger",
        "bounty_hunter",
        "sanctum_champion",
        "first_star_silenced",
        "campaign_complete",
        "astral_mastery_ngp",
    }
    assert expected.issubset(set(unlocked))


def test_achievements_persist_across_save_and_ng_plus() -> None:
    save_mgr = SaveManager()
    session = GameSession(save_manager=save_mgr, seed=42)
    session.initialize_new_game()
    AchievementManager.unlock(session, "first_victory")
    session.party.quest_flags["campaign_complete"] = True
    AchievementManager.evaluate_session(session)

    assert session.save_game(slot_id=1) is True

    reloaded = GameSession(save_manager=save_mgr, seed=42)
    assert reloaded.load_game(slot_id=1) is True
    assert "first_victory" in reloaded.achievements
    assert "campaign_complete" in reloaded.achievements

    memento: Any = save_mgr.load_game(1)
    ngp = GameSession(save_manager=save_mgr, seed=42)
    assert initialize_new_game_plus(ngp, memento) is True
    assert "first_victory" in ngp.achievements
    assert "astral_mastery_ngp" in ngp.achievements
