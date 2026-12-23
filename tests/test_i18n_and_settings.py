"""Tests for LocalizationManager (i18n) and UserSettingsManager."""

from __future__ import annotations

import json

from src.core.i18n import LocalizationManager, get_language, set_language, t
from src.core.persistence import MemoryStorageBackend
from src.core.settings import (
    LEGACY_AUDIO_SETTINGS_KEY,
    UserSettingsManager,
)


def test_i18n_lookup_placeholders_and_parity() -> None:
    mgr = LocalizationManager()
    en_table = mgr.get_table("en")
    es_table = mgr.get_table("es")

    assert set(en_table.keys()) == set(es_table.keys())
    assert len(en_table) > 10

    mgr.set_language("en")
    assert mgr.t("combat.hud.speed", speed=2) == "Speed: 2x [R]"
    mgr.set_language("es")
    assert mgr.t("combat.hud.speed", speed=2) == "Vel: 2x [R]"
    # Missing key falls back to key itself
    assert mgr.t("nonexistent.key") == "nonexistent.key"

    prev = get_language()
    try:
        set_language("es")
        assert t("settings.title") == "AJUSTES"
        set_language("fr")  # unsupported -> defaults to en
        assert get_language() == "en"
    finally:
        set_language(prev)


def test_user_settings_persistence_and_legacy_migration() -> None:
    backend = MemoryStorageBackend()
    backend.save(
        LEGACY_AUDIO_SETTINGS_KEY,
        json.dumps({"music_muted": True, "music_volume": 0.4, "sfx_muted": False, "sfx_volume": 0.7}),
    )

    mgr = UserSettingsManager(backend=backend)
    assert mgr.settings.music_muted is True
    assert mgr.settings.music_volume == 0.4
    assert mgr.settings.sfx_volume == 0.7
    assert mgr.effective_music_volume() == 0.0

    mgr.settings.music_muted = False
    mgr.settings.master_volume = 0.5
    mgr.settings.language = "es"
    mgr.settings.difficulty = "tactical"
    mgr.save()

    mgr2 = UserSettingsManager(backend=backend)
    assert mgr2.settings.language == "es"
    assert mgr2.settings.difficulty == "tactical"
    assert abs(mgr2.effective_music_volume() - 0.2) < 1e-6
    assert abs(mgr2.effective_sfx_volume() - 0.35) < 1e-6
