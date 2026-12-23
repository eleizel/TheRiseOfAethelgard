"""Tests for EnemyTribe coverage across all 65 enemy templates."""

from __future__ import annotations

from src.data.enemies import (
    ASTRAL_VOID_MINION_POOL,
    ENEMY_TEMPLATES,
    ENEMY_TRIBE_MAP,
    create_enemy,
)
from src.entities.enemy import Enemy, EnemyTier, EnemyTribe


def test_all_enemy_templates_have_explicit_tribe() -> None:
    missing = set(ENEMY_TEMPLATES.keys()) - set(ENEMY_TRIBE_MAP.keys())
    assert not missing, f"Missing tribes for enemies: {sorted(missing)}"
    assert len(ENEMY_TEMPLATES) >= 65


def test_enemy_tribe_assignment_and_serialization() -> None:
    void_enemy = create_enemy("stareater_wisp", "w1")
    assert void_enemy.tribe == EnemyTribe.ASTRAL_VOID
    void_enemy.is_astral_injection = True

    restored = Enemy.from_dict(void_enemy.to_dict())
    assert restored.tribe == EnemyTribe.ASTRAL_VOID
    assert restored.is_astral_injection is True

    varrick = create_enemy("council_captain_varrick", "v1")
    assert varrick.tribe == EnemyTribe.HUMAN

    hound = create_enemy("bramble_hound", "h1")
    assert hound.tribe == EnemyTribe.BEAST


def test_astral_void_minion_pool_valid() -> None:
    assert len(ASTRAL_VOID_MINION_POOL) >= 3
    for eid in ASTRAL_VOID_MINION_POOL:
        assert ENEMY_TEMPLATES[eid]["tier"] == EnemyTier.MINION
        assert ENEMY_TRIBE_MAP[eid] == EnemyTribe.ASTRAL_VOID
