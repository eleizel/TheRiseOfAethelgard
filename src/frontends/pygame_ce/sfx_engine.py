"""Reactive tactile SFX engine subscribed to domain EventBus cues."""

from __future__ import annotations

import array
import math
from pathlib import Path
from typing import Any

import pygame

from src.core.events import (
    AudioCue,
    AudioCueEvent,
    DamageDealtEvent,
    EventBus,
    HealthRestoredEvent,
)
from src.core.settings import UserSettingsManager


def _synth_beep_pcm(freq_hz: float, duration_ms: int = 80, sample_rate: int = 22050) -> bytes:
    """Generate a lightweight 16-bit signed mono PCM tone for fallback SFX."""
    n_samples = max(1, int(sample_rate * duration_ms / 1000.0))
    buf = array.array("h")
    for i in range(n_samples):
        env = 1.0 - (i / n_samples)
        val = int(12000 * env * math.sin(2.0 * math.pi * freq_hz * i / sample_rate))
        buf.append(max(-32767, min(32767, val)))
    return buf.tobytes()


_CUE_FREQS: dict[str, tuple[float, int]] = {
    "hit": (180.0, 75),
    "crit": (320.0, 110),
    "heal": (520.0, 120),
    "spell_cast": (420.0, 100),
    "defend": (240.0, 80),
    "click": (660.0, 35),
    "select": (780.0, 45),
    "cancel": (300.0, 50),
    "victory": (587.0, 180),
    "defeat": (140.0, 220),
    "level_up": (659.0, 160),
    "fire": (260.0, 90),
    "frost": (740.0, 90),
    "earth": (150.0, 100),
    "holy": (880.0, 110),
    "dark": (195.0, 110),
}


class SfxEngine:
    """Plays tactile UI and combat SFX with optional disk assets and PCM fallback."""

    def __init__(
        self,
        event_bus: EventBus,
        settings_manager: UserSettingsManager,
        assets_dir: Path | str | None = None,
        enabled: bool = True,
    ) -> None:
        self.event_bus = event_bus
        self.settings_manager = settings_manager
        self.assets_dir = Path(assets_dir) if assets_dir is not None else (
            Path(__file__).resolve().parents[3] / "assets" / "audio" / "sfx"
        )
        self.enabled = enabled
        self.played_cues: list[str] = []
        self._sounds: dict[str, Any] = {}

        self.event_bus.subscribe(AudioCueEvent, self._on_audio_cue)
        self.event_bus.subscribe(DamageDealtEvent, self._on_damage_dealt)
        self.event_bus.subscribe(HealthRestoredEvent, self._on_health_restored)

    def _on_audio_cue(self, event: AudioCueEvent) -> None:
        self.play(event.cue.name.lower())

    def _on_damage_dealt(self, event: DamageDealtEvent) -> None:
        if event.is_crit:
            self.play("crit")
        elif event.element and event.element.lower() in _CUE_FREQS:
            self.play(event.element.lower())
        else:
            self.play("hit")

    def _on_health_restored(self, _event: HealthRestoredEvent) -> None:
        self.play(AudioCue.HEAL.name.lower())

    def _get_sound(self, cue_name: str) -> Any | None:
        if cue_name in self._sounds:
            return self._sounds[cue_name]
        if not pygame.mixer.get_init():
            return None

        for ext in (".ogg", ".wav"):
            candidate = self.assets_dir / f"{cue_name}{ext}"
            if candidate.exists():
                try:
                    snd = pygame.mixer.Sound(str(candidate))
                    self._sounds[cue_name] = snd
                    return snd
                except Exception:
                    pass

        freq, dur = _CUE_FREQS.get(cue_name, (440.0, 60))
        try:
            snd = pygame.mixer.Sound(buffer=_synth_beep_pcm(freq, dur))
            self._sounds[cue_name] = snd
            return snd
        except Exception:
            return None

    def play(self, cue_name: str) -> bool:
        if not self.enabled:
            return False
        vol = self.settings_manager.effective_sfx_volume()
        if vol <= 0.0:
            return False

        self.played_cues.append(cue_name)
        snd = self._get_sound(cue_name)
        if snd is not None:
            try:
                snd.set_volume(vol)
                snd.play()
            except Exception:
                pass
        return True
