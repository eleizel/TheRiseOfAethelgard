"""Pure-domain user settings persistence and v1 audio migration."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Final

from src.core.i18n import SUPPORTED_LANGUAGES, set_language
from src.core.persistence import FileStorageBackend, StorageBackend

USER_SETTINGS_KEY: Final[str] = "the_rise_of_aethelgard_user_settings"
LEGACY_AUDIO_SETTINGS_KEY: Final[str] = "the_rise_of_aethelgard_settings"
USER_SETTINGS_VERSION: Final[int] = 2


def _clamp01(value: Any, default: float = 1.0) -> float:
    try:
        return float(max(0.0, min(1.0, float(value))))
    except (TypeError, ValueError):
        return default


@dataclass
class UserSettingsData:
    version: int = USER_SETTINGS_VERSION
    master_volume: float = 1.0
    music_volume: float = 1.0
    sfx_volume: float = 1.0
    voice_volume: float = 1.0
    music_muted: bool = False
    sfx_muted: bool = False
    language: str = "en"
    text_speed: str = "normal"  # "normal" | "fast" | "instant"
    skip_seen_dialogue: bool = False
    difficulty: str = "classic"  # "story" | "classic" | "tactical"
    combat_speed: float = 1.0  # 1.0 | 2.0
    auto_victory_enabled: bool = True
    screen_shake_enabled: bool = True
    high_contrast_elements: bool = False
    input_bindings: dict[str, int] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": int(self.version),
            "master_volume": _clamp01(self.master_volume),
            "music_volume": _clamp01(self.music_volume),
            "sfx_volume": _clamp01(self.sfx_volume),
            "voice_volume": _clamp01(self.voice_volume),
            "music_muted": bool(self.music_muted),
            "sfx_muted": bool(self.sfx_muted),
            "language": self.language if self.language in SUPPORTED_LANGUAGES else "en",
            "text_speed": self.text_speed if self.text_speed in ("normal", "fast", "instant") else "normal",
            "skip_seen_dialogue": bool(self.skip_seen_dialogue),
            "difficulty": self.difficulty if self.difficulty in ("story", "classic", "tactical") else "classic",
            "combat_speed": 2.0 if float(self.combat_speed) >= 2.0 else 1.0,
            "auto_victory_enabled": bool(self.auto_victory_enabled),
            "screen_shake_enabled": bool(self.screen_shake_enabled),
            "high_contrast_elements": bool(self.high_contrast_elements),
            "input_bindings": {str(k): int(v) for k, v in self.input_bindings.items()},
        }

    @classmethod
    def from_dict(cls, data: Any) -> UserSettingsData:
        if not isinstance(data, dict):
            return cls()
        lang = str(data.get("language", "en")).lower()
        if lang not in SUPPORTED_LANGUAGES:
            lang = "en"
        text_speed = str(data.get("text_speed", "normal")).lower()
        if text_speed not in ("normal", "fast", "instant"):
            text_speed = "normal"
        difficulty = str(data.get("difficulty", "classic")).lower()
        if difficulty not in ("story", "classic", "tactical"):
            difficulty = "classic"
        raw_speed = data.get("combat_speed", 1.0)
        try:
            combat_speed = 2.0 if float(raw_speed) >= 2.0 else 1.0
        except (TypeError, ValueError):
            combat_speed = 1.0
        raw_bindings = data.get("input_bindings", {})
        bindings = (
            {str(k): int(v) for k, v in raw_bindings.items()}
            if isinstance(raw_bindings, dict)
            else {}
        )
        return cls(
            version=USER_SETTINGS_VERSION,
            master_volume=_clamp01(data.get("master_volume", 1.0)),
            music_volume=_clamp01(data.get("music_volume", 1.0)),
            sfx_volume=_clamp01(data.get("sfx_volume", 1.0)),
            voice_volume=_clamp01(data.get("voice_volume", 1.0)),
            music_muted=bool(data.get("music_muted", False)),
            sfx_muted=bool(data.get("sfx_muted", False)),
            language=lang,
            text_speed=text_speed,
            skip_seen_dialogue=bool(data.get("skip_seen_dialogue", False)),
            difficulty=difficulty,
            combat_speed=combat_speed,
            auto_victory_enabled=bool(data.get("auto_victory_enabled", True)),
            screen_shake_enabled=bool(data.get("screen_shake_enabled", True)),
            high_contrast_elements=bool(data.get("high_contrast_elements", False)),
            input_bindings=bindings,
        )


class UserSettingsManager:
    """Manages unified user settings with safe persistence and legacy audio migration."""

    def __init__(self, backend: StorageBackend | None = None) -> None:
        self.backend = backend or FileStorageBackend()
        self.settings: UserSettingsData = UserSettingsData()
        self.load()

    def load(self) -> None:
        raw = self.backend.load(USER_SETTINGS_KEY)
        if raw:
            try:
                data = json.loads(raw)
                self.settings = UserSettingsData.from_dict(data)
                set_language(self.settings.language)
                return
            except Exception:
                self.settings = UserSettingsData()

        # Migrate legacy audio settings if present
        legacy_raw = self.backend.load(LEGACY_AUDIO_SETTINGS_KEY)
        if legacy_raw:
            try:
                legacy = json.loads(legacy_raw)
                if isinstance(legacy, dict):
                    self.settings.music_muted = bool(legacy.get("music_muted", False))
                    self.settings.music_volume = _clamp01(legacy.get("music_volume", 1.0))
                    self.settings.sfx_muted = bool(legacy.get("sfx_muted", False))
                    self.settings.sfx_volume = _clamp01(legacy.get("sfx_volume", 1.0))
            except Exception:
                pass
        set_language(self.settings.language)

    def save(self) -> None:
        payload = json.dumps(self.settings.to_dict(), indent=2)
        self.backend.save(USER_SETTINGS_KEY, payload)

    def effective_music_volume(self) -> float:
        if self.settings.music_muted:
            return 0.0
        return _clamp01(self.settings.master_volume * self.settings.music_volume, 0.0)

    def effective_sfx_volume(self) -> float:
        if self.settings.sfx_muted:
            return 0.0
        return _clamp01(self.settings.master_volume * self.settings.sfx_volume, 0.0)

    def effective_voice_volume(self) -> float:
        if self.settings.sfx_muted:
            return 0.0
        return _clamp01(self.settings.master_volume * self.settings.voice_volume, 0.0)

    def set_language(self, lang: str) -> str:
        resolved = set_language(lang)
        self.settings.language = resolved
        self.save()
        return resolved
