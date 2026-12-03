"""Unit tests for DynamicMusicEngine, AudioSettingsManager, and context resolution."""

from src.core.fsm import GameMode
from src.core.persistence import MemoryStorageBackend
from src.entities.enemy import EnemyTier
from src.frontends.pygame_ce.audio_track_loader import AudioTrackLoader
from src.frontends.pygame_ce.music_engine import (
    CONTEXT_TRACKS,
    AudioSettingsManager,
    DynamicMusicEngine,
    MusicContext,
    resolve_music_context,
)


def test_audio_settings_manager_persistence():
    backend = MemoryStorageBackend()
    mgr = AudioSettingsManager(backend=backend)

    assert mgr.is_music_muted() is False
    mgr.set_music_muted(True)
    assert mgr.is_music_muted() is True

    # Re-instantiate from same backend
    mgr2 = AudioSettingsManager(backend=backend)
    assert mgr2.is_music_muted() is True


def test_resolve_music_context():
    assert resolve_music_context(GameMode.TITLE) == MusicContext.WELCOME
    assert resolve_music_context(GameMode.EXPLORATION) == MusicContext.EXPLORATION
    assert resolve_music_context(GameMode.COMBAT, EnemyTier.MINION) == MusicContext.COMBAT
    assert resolve_music_context(GameMode.COMBAT, EnemyTier.BOSS) == MusicContext.BOSS
    assert resolve_music_context(GameMode.COMBAT, EnemyTier.ELITE) == MusicContext.BOSS


def test_dynamic_music_engine_context_change():
    backend = MemoryStorageBackend()
    settings = AudioSettingsManager(backend=backend)
    engine = DynamicMusicEngine(settings_manager=settings)

    engine.set_context(MusicContext.EXPLORATION)
    assert engine.current_context == MusicContext.EXPLORATION
    assert engine.current_track in ("exploration_01", "exploration_02")

    engine.set_context(MusicContext.COMBAT)
    assert engine.current_context == MusicContext.COMBAT
    assert engine.current_track in ("combat_01", "combat_02")

    engine.set_context(MusicContext.TOWN)
    assert engine.current_context == MusicContext.TOWN
    assert engine.current_track in ("town_01", "town_02")

    engine.set_context(MusicContext.DUNGEON)
    assert engine.current_context == MusicContext.DUNGEON
    assert engine.current_track in ("dungeon_01", "dungeon_02")


def test_resolve_music_context_by_map_id():
    assert resolve_music_context(GameMode.EXPLORATION, map_id="oakhaven_village_main") == MusicContext.TOWN
    assert resolve_music_context(GameMode.EXPLORATION, map_id="briarwood_verge") == MusicContext.EXPLORATION
    assert resolve_music_context(GameMode.EXPLORATION, map_id="rooted_hollows") == MusicContext.DUNGEON


def test_all_context_tracks_resolve_on_disk():
    loader = AudioTrackLoader(auto_init_mixer=False)
    for tracks in CONTEXT_TRACKS.values():
        for track_name in tracks:
            resolved = loader.resolve_track(track_name)
            assert resolved is not None, f"Missing soundtrack file for {track_name}"
            assert resolved.suffix == ".ogg"
