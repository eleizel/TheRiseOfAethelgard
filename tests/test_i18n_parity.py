"""Tests for V2-4.1: Complete EN/ES i18n parity, placeholders, and catalog coverage."""

from __future__ import annotations

import json
import string
from pathlib import Path

import pytest

from src.core.i18n import (
    get_localization_manager,
    set_language,
    t,
    t_ability_name,
    t_achievement_desc,
    t_achievement_title,
    t_enemy_name,
    t_item_name,
    t_or,
    t_quest_title,
)
from src.data.abilities import ABILITY_REGISTRY
from src.data.enemies import ENEMY_TEMPLATES
from src.data.items import ITEM_REGISTRY
from src.data.quests import QUEST_REGISTRY
from src.systems.achievements import ACHIEVEMENT_REGISTRY

_LOCALES_DIR = Path(__file__).resolve().parents[1] / "assets" / "locales"


def _load_locale(lang: str) -> dict[str, str]:
    raw = json.loads((_LOCALES_DIR / f"{lang}.json").read_text(encoding="utf-8"))
    assert isinstance(raw, dict)
    return {str(k): str(v) for k, v in raw.items()}


def _placeholders(template: str) -> set[str]:
    return {
        field_name
        for _, field_name, _, _ in string.Formatter().parse(template)
        if field_name is not None
    }


@pytest.fixture(autouse=True)
def _restore_default_language():
    yield
    set_language("en")


def test_en_and_es_have_exact_key_parity_and_non_empty_values() -> None:
    en = _load_locale("en")
    es = _load_locale("es")

    assert set(en.keys()) == set(es.keys())
    for key in en:
        assert en[key].strip(), f"Empty EN value for {key}"
        assert es[key].strip(), f"Empty ES value for {key}"
        assert _placeholders(en[key]) == _placeholders(es[key]), (
            f"Placeholder mismatch for {key}: {en[key]!r} vs {es[key]!r}"
        )


def test_catalog_keys_100_percent_covered_in_both_locales() -> None:
    en = _load_locale("en")
    es = _load_locale("es")

    for item_id in ITEM_REGISTRY:
        key = f"item.{item_id}.name"
        assert key in en and key in es, f"Missing item key {key}"
    for ab_id in ABILITY_REGISTRY:
        key = f"ability.{ab_id}.name"
        assert key in en and key in es, f"Missing ability key {key}"
    for enemy_id in ENEMY_TEMPLATES:
        key = f"enemy.{enemy_id}.name"
        assert key in en and key in es, f"Missing enemy key {key}"
    for quest_id in QUEST_REGISTRY:
        key = f"quest.{quest_id}.title"
        assert key in en and key in es, f"Missing quest key {key}"
    for ach_id in ACHIEVEMENT_REGISTRY:
        assert f"achievement.{ach_id}.title" in en and f"achievement.{ach_id}.title" in es
        assert f"achievement.{ach_id}.desc" in en and f"achievement.{ach_id}.desc" in es


def test_i18n_helpers_switch_between_en_and_es() -> None:
    get_localization_manager().reload()
    set_language("en")
    assert t("achievement.unlocked_banner") == "ACHIEVEMENT UNLOCKED"
    assert t_or("missing.key.xyz", "Fallback {n}", n=3) == "Fallback 3"
    assert t_achievement_title("first_victory") == ACHIEVEMENT_REGISTRY["first_victory"].title
    assert t_achievement_desc("first_victory") == ACHIEVEMENT_REGISTRY["first_victory"].description

    set_language("es")
    assert t("achievement.unlocked_banner") == "LOGRO DESBLOQUEADO"
    assert t_item_name("potion")
    assert t_ability_name("basic_attack")
    assert t_enemy_name("blighted_wolf")
    assert t_quest_title("oakhaven_prologue")


def test_views_render_localized_spanish_labels() -> None:
    import pygame

    from src.core.i18n import t_dialogue_text
    from src.core.session import GameSession
    from src.data.enemies import create_enemy
    from src.frontends.pygame_ce.views.combat_view import CombatView
    from src.frontends.pygame_ce.views.dialogue_view import DialogueView
    from src.frontends.pygame_ce.views.exploration_view import ExplorationView
    from src.frontends.pygame_ce.views.forge_view import ForgeView
    from src.frontends.pygame_ce.views.menu_view import MenuView
    from src.frontends.pygame_ce.views.shop_view import ShopView
    from src.frontends.pygame_ce.views.title_view import TitleView
    from src.systems.combat.round_combat import RoundCombat

    pygame.init()
    session = GameSession(seed=88)
    session.initialize_new_game()
    set_language("es")

    tv = TitleView(session)
    tv.on_enter()
    assert any("Nueva Partida" in b.text for b in tv._buttons)

    mv = MenuView(session)
    mv.on_enter()
    assert any("Inventario" in b.text for b in mv._tab_buttons)

    session.combat = RoundCombat(session.party, [create_enemy("bramble_hound", "e1")], seed=88)
    cv = CombatView(session)
    cv.on_enter()
    assert any("Atacar" in b.text for b in cv._main_buttons)

    sv = ShopView(session)
    sv.on_enter()
    assert sv._buy_tab_btn is not None and "Comprar" in sv._buy_tab_btn.text
    assert sv._sell_tab_btn is not None and "Vender" in sv._sell_tab_btn.text

    fv = ForgeView(session)
    fv.on_enter()
    assert any("Mejorar" in b.text for b in fv._tab_buttons)

    ev = ExplorationView(session)
    ev.on_enter()
    assert ev._btn_travel is not None and "Viaje" in ev._btn_travel.text
    assert ev._btn_map is not None and "Mapa" in ev._btn_map.text

    dv = DialogueView(session)
    dv.start_dialogue("prologue_intro")
    assert dv._text_box is not None
    assert "Oakhaven" in t_dialogue_text("prologue_intro", "intro_1", "fallback")
    assert "tres estaciones" in dv._text_box.html_text
