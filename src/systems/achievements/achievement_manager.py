"""Pure-domain AchievementManager, registry, and optional Steamworks adapter."""

from __future__ import annotations

import importlib
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Final, Protocol

from src.core.events import AchievementUnlockedEvent, AudioCue
from src.systems.progression.astral_weaving import party_has_astral_resonance

if TYPE_CHECKING:
    from src.core.session import GameSession


@dataclass(frozen=True)
class AchievementDefinition:
    """Immutable definition of an in-game achievement."""

    id: str
    title: str
    description: str
    hidden: bool = False


ACHIEVEMENT_REGISTRY: Final[dict[str, AchievementDefinition]] = {
    "first_victory": AchievementDefinition(
        id="first_victory",
        title="First Blood of Oakhaven",
        description="Win your first combat encounter.",
    ),
    "act1_complete": AchievementDefinition(
        id="act1_complete",
        title="Breaker of the Pass",
        description="Defeat Council Captain Varrick and complete Act I.",
    ),
    "first_astral_bond": AchievementDefinition(
        id="first_astral_bond",
        title="Threads of Two Stars",
        description="Seal an exclusive 1-to-1 Astral Weaving bond.",
    ),
    "first_fusion": AchievementDefinition(
        id="first_fusion",
        title="Astral Weaver",
        description="Forge your first fused skill.",
    ),
    "astral_resonant_victory": AchievementDefinition(
        id="astral_resonant_victory",
        title="Touched by the Void",
        description="Reach Astral Resonance on an active party member.",
    ),
    "master_forger": AchievementDefinition(
        id="master_forger",
        title="Master of the Anvil",
        description="Upgrade equipment to +3 or socket a Rune.",
    ),
    "full_company": AchievementDefinition(
        id="full_company",
        title="The Ten of Aethelgard",
        description="Recruit all 10 playable heroes.",
    ),
    "bounty_hunter": AchievementDefinition(
        id="bounty_hunter",
        title="Frontier Bounty Hunter",
        description="Claim a completed Inn Bounty Contract.",
    ),
    "sanctum_champion": AchievementDefinition(
        id="sanctum_champion",
        title="Sanctum Champion",
        description="Conquer the Sanctum Arena Boss Rush.",
    ),
    "first_star_silenced": AchievementDefinition(
        id="first_star_silenced",
        title="First Star Silenced",
        description="Defeat the Echo of the First Star.",
        hidden=True,
    ),
    "campaign_complete": AchievementDefinition(
        id="campaign_complete",
        title="Dawn Over Aethelgard",
        description="Complete the main campaign.",
    ),
    "astral_mastery_ngp": AchievementDefinition(
        id="astral_mastery_ngp",
        title="Astral Mastery",
        description="Begin a New Game+ cycle.",
    ),
}


class AchievementBackend(Protocol):
    """Optional external platform achievement backend."""

    def unlock_achievement(self, achievement_id: str) -> bool: ...


class NullAchievementBackend:
    """Default no-op achievement backend for offline/cartridge play."""

    def unlock_achievement(self, achievement_id: str) -> bool:
        return True


class SteamworksAchievementAdapter:
    """Optional Steamworks wrapper that degrades gracefully when Steamworks SDK is absent."""

    def __init__(self, steam_client: Any | None = None) -> None:
        self._client = steam_client
        self.available = steam_client is not None
        if self._client is None:
            for mod_name in ("steamworks", "STEAMWORKS"):
                try:
                    mod = importlib.import_module(mod_name)
                    client_cls = getattr(mod, "STEAMWORKS", None)
                    if client_cls is not None:
                        client = client_cls()
                        if hasattr(client, "initialize"):
                            client.initialize()
                        self._client = client
                        self.available = True
                        break
                except Exception:
                    continue

    def unlock_achievement(self, achievement_id: str) -> bool:
        if not self.available or self._client is None:
            return False
        try:
            user_stats = getattr(self._client, "UserStats", None)
            if user_stats is None:
                return False
            set_fn = getattr(user_stats, "SetAchievement", None)
            store_fn = getattr(user_stats, "StoreStats", None)
            if callable(set_fn):
                set_fn(achievement_id)
                if callable(store_fn):
                    store_fn()
                return True
        except Exception:
            return False
        return False


class AchievementManager:
    """Evaluates and unlocks achievements idempotently on GameSession."""

    @staticmethod
    def unlock(
        session: GameSession,
        achievement_id: str,
        backend: AchievementBackend | None = None,
    ) -> bool:
        defn = ACHIEVEMENT_REGISTRY.get(achievement_id)
        if defn is None:
            return False
        if achievement_id in session.achievements:
            return False
        session.achievements.append(achievement_id)
        if backend is not None:
            backend.unlock_achievement(achievement_id)
        session.event_bus.emit(
            AchievementUnlockedEvent(
                achievement_id=defn.id,
                title=defn.title,
                description=defn.description,
            )
        )
        session.event_bus.emit_audio(AudioCue.LEVEL_UP)
        return True

    @classmethod
    def evaluate_session(
        cls,
        session: GameSession,
        *,
        combat_won: bool = False,
        backend: AchievementBackend | None = None,
    ) -> list[str]:
        party = session.party
        flags = party.quest_flags
        all_members = party.active_members + party.reserve_members
        bounties = flags.get("bounties", {})
        completed_bounties = bounties.get("completed", []) if isinstance(bounties, dict) else []

        checks: dict[str, bool] = {
            "first_victory": combat_won,
            "act1_complete": bool(flags.get("varrick_defeated")),
            "first_astral_bond": len(party.astral_bonds) >= 2 or len(session.astral_bonds) >= 1,
            "first_fusion": any(bool(m.fused_abilities) for m in all_members),
            "astral_resonant_victory": party_has_astral_resonance(party),
            "master_forger": (
                any(int(v) >= 3 for v in party.equipment_upgrades.values())
                or any(bool(m.equipment.weapon_rune or m.equipment.armor_rune) for m in all_members)
            ),
            "full_company": len(all_members) >= 10,
            "bounty_hunter": len(completed_bounties) >= 1,
            "sanctum_champion": bool(flags.get("boss_rush_cleared")),
            "first_star_silenced": bool(flags.get("echo_first_star_defeated")),
            "campaign_complete": bool(flags.get("campaign_complete") or flags.get("act5_complete")),
            "astral_mastery_ngp": int(getattr(session, "ng_plus_cycle", 0)) >= 1,
        }

        newly_unlocked: list[str] = []
        for ach_id, satisfied in checks.items():
            if satisfied and cls.unlock(session, ach_id, backend=backend):
                newly_unlocked.append(ach_id)
        return newly_unlocked

    @staticmethod
    def get_progress_summary(session: GameSession) -> tuple[int, int]:
        valid = {aid for aid in session.achievements if aid in ACHIEVEMENT_REGISTRY}
        return len(valid), len(ACHIEVEMENT_REGISTRY)
