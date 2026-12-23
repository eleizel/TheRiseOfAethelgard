"""Lightweight pure-domain internationalization (i18n) manager."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

SUPPORTED_LANGUAGES: tuple[str, ...] = ("en", "es")
DEFAULT_LANGUAGE = "en"


def _default_locales_dir() -> Path:
    return Path(__file__).resolve().parents[2] / "assets" / "locales"


class LocalizationManager:
    """Loads JSON translation tables and resolves localized strings with safe fallback."""

    def __init__(self, locales_dir: Path | str | None = None, language: str = DEFAULT_LANGUAGE) -> None:
        self.locales_dir = Path(locales_dir) if locales_dir is not None else _default_locales_dir()
        self._translations: dict[str, dict[str, str]] = {}
        self._language: str = DEFAULT_LANGUAGE
        self.reload()
        self.set_language(language)

    def reload(self) -> None:
        self._translations.clear()
        for lang in SUPPORTED_LANGUAGES:
            path = self.locales_dir / f"{lang}.json"
            if path.exists():
                try:
                    raw = json.loads(path.read_text(encoding="utf-8"))
                    if isinstance(raw, dict):
                        self._translations[lang] = {str(k): str(v) for k, v in raw.items()}
                except Exception:
                    self._translations[lang] = {}
            else:
                self._translations[lang] = {}

    def set_language(self, lang: str) -> str:
        normalized = str(lang).strip().lower()
        if normalized in SUPPORTED_LANGUAGES:
            self._language = normalized
        else:
            self._language = DEFAULT_LANGUAGE
        return self._language

    def get_language(self) -> str:
        return self._language

    def get_table(self, lang: str) -> dict[str, str]:
        return dict(self._translations.get(lang, {}))

    def t(self, key: str, **kwargs: Any) -> str:
        table = self._translations.get(self._language, {})
        template = table.get(key)
        if template is None:
            template = self._translations.get(DEFAULT_LANGUAGE, {}).get(key, key)
        if kwargs:
            try:
                return template.format(**kwargs)
            except Exception:
                return template
        return template

    def t_or(self, key: str, default: str, **kwargs: Any) -> str:
        table = self._translations.get(self._language, {})
        template = table.get(key)
        if template is None:
            template = self._translations.get(DEFAULT_LANGUAGE, {}).get(key)
        if template is None:
            template = default
        if kwargs:
            try:
                return template.format(**kwargs)
            except Exception:
                return template
        return template


_default_manager = LocalizationManager()


def get_localization_manager() -> LocalizationManager:
    return _default_manager


def set_language(lang: str) -> str:
    return _default_manager.set_language(lang)


def get_language() -> str:
    return _default_manager.get_language()


def t(key: str, **kwargs: Any) -> str:
    return _default_manager.t(key, **kwargs)


def t_or(key: str, default: str, **kwargs: Any) -> str:
    return _default_manager.t_or(key, default, **kwargs)


def t_item_name(item_id: str, default: str = "") -> str:
    return _default_manager.t_or(f"item.{item_id}.name", default or item_id)


def t_ability_name(ability_id: str, default: str = "") -> str:
    return _default_manager.t_or(f"ability.{ability_id}.name", default or ability_id)


def t_enemy_name(template_id: str, default: str = "") -> str:
    return _default_manager.t_or(f"enemy.{template_id}.name", default or template_id)


def t_quest_title(quest_id: str, default: str = "") -> str:
    return _default_manager.t_or(f"quest.{quest_id}.title", default or quest_id)


def t_achievement_title(achievement_id: str, default: str = "") -> str:
    return _default_manager.t_or(f"achievement.{achievement_id}.title", default or achievement_id)


def t_achievement_desc(achievement_id: str, default: str = "") -> str:
    return _default_manager.t_or(f"achievement.{achievement_id}.desc", default or achievement_id)


def t_dialogue_text(tree_id: str, node_id: str, default: str = "") -> str:
    return _default_manager.t_or(f"dialogue.{tree_id}.{node_id}", default)
