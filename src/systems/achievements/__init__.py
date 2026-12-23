"""Pure-domain achievements system and optional platform adapters."""

from src.systems.achievements.achievement_manager import (
    ACHIEVEMENT_REGISTRY,
    AchievementBackend,
    AchievementDefinition,
    AchievementManager,
    NullAchievementBackend,
    SteamworksAchievementAdapter,
)

__all__ = [
    "ACHIEVEMENT_REGISTRY",
    "AchievementBackend",
    "AchievementDefinition",
    "AchievementManager",
    "NullAchievementBackend",
    "SteamworksAchievementAdapter",
]
