"""Pure-domain Kingdom Codex service: Bestiary with EnemyTribe, drops, and Story Recap."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from src.data.enemies import ENEMY_TEMPLATES, get_enemy_tribe
from src.entities.enemy import EnemyTier, EnemyTribe

if TYPE_CHECKING:
    from src.core.session import GameSession


@dataclass(frozen=True)
class BestiaryEntry:
    template_id: str
    name: str
    tribe: EnemyTribe
    tier: EnemyTier
    seen_count: int
    defeated_count: int
    known_weaknesses: tuple[str, ...]
    known_resistances: tuple[str, ...]
    drops: tuple[str, ...]
    description: str


class CodexService:
    """Tracks discovered enemies and builds narrative recaps on save load."""

    @staticmethod
    def _bestiary_store(session: GameSession) -> dict[str, dict[str, int]]:
        store = session.codex_data.setdefault("bestiary", {})
        if not isinstance(store, dict):
            store = {}
            session.codex_data["bestiary"] = store
        return store

    @classmethod
    def record_enemies_seen(cls, session: GameSession, template_ids: Iterable[str]) -> None:
        store = cls._bestiary_store(session)
        for tid in template_ids:
            if tid not in ENEMY_TEMPLATES:
                continue
            rec: dict[str, Any] = store.setdefault(tid, {"seen": 0, "defeated": 0})
            rec["seen"] = int(rec.get("seen", 0)) + 1

    @classmethod
    def record_enemies_defeated(cls, session: GameSession, template_ids: Iterable[str]) -> None:
        store = cls._bestiary_store(session)
        for tid in template_ids:
            if tid not in ENEMY_TEMPLATES:
                continue
            rec: dict[str, Any] = store.setdefault(tid, {"seen": 0, "defeated": 0})
            rec["seen"] = max(1, int(rec.get("seen", 0)))
            rec["defeated"] = int(rec.get("defeated", 0)) + 1

    @classmethod
    def get_bestiary_entries(cls, session: GameSession) -> list[BestiaryEntry]:
        store = cls._bestiary_store(session)
        entries: list[BestiaryEntry] = []
        for tid, rec in store.items():
            tmpl = ENEMY_TEMPLATES.get(tid)
            if tmpl is None:
                continue
            entries.append(
                BestiaryEntry(
                    template_id=tid,
                    name=str(tmpl["name"]),
                    tribe=get_enemy_tribe(tid),
                    tier=tmpl["tier"],
                    seen_count=int(rec.get("seen", 0)),
                    defeated_count=int(rec.get("defeated", 0)),
                    known_weaknesses=tuple(session.party.discovered_weaknesses.get(tid, [])),
                    known_resistances=tuple(session.party.discovered_resistances.get(tid, [])),
                    drops=tuple(item_id for item_id, _ in tmpl.get("loot_drops", [])),
                    description=str(tmpl.get("description", "")),
                )
            )
        entries.sort(key=lambda e: e.name)
        return entries

    @classmethod
    def get_completion_summary(cls, session: GameSession) -> tuple[int, int]:
        store = cls._bestiary_store(session)
        seen = sum(1 for tid in store if tid in ENEMY_TEMPLATES)
        return seen, len(ENEMY_TEMPLATES)

    @staticmethod
    def build_story_recap(session: GameSession) -> tuple[str, str]:
        flags = session.party.quest_flags
        completed = set(session.quest_manager.completed_quests)
        if flags.get("campaign_complete") or "act5_complete" in flags:
            return (
                "Epilogue — Dawn of Aethelgard",
                "Vaelor Thorne has fallen and the Primal Wellspring is sealed. The High Kingdom enters a new era.",
            )
        if flags.get("aldric_defeated") or "act4_complete" in completed:
            return (
                "Act V — The Astral Nexus",
                "With the Royal Crypts' truth uncovered, Rowan's company storms the blighted capital to unmask Vaelor.",
            )
        if flags.get("rift_warden_defeated") or "act3_complete" in completed:
            return (
                "Act IV — Shadows of the Capital",
                "Having rallied Lindenbrook and Highwatch Spire, the party infiltrates the Capital's aqueducts and crypts.",
            )
        if flags.get("solarius_defeated") or "act2_complete" in completed:
            return (
                "Act III — The Broken Light",
                "The Lyceum archives revealed the Astral Void's terraforming. Next lies Broken Light Priory.",
            )
        if flags.get("varrick_defeated") or "whispers_in_the_roots" in completed:
            return (
                "Act II — The Hidden Terraforming",
                "Breaking the border blockade at Amberfell Pass, Rowan and his companions investigate the Greywood Mire.",
            )
        return (
            "Act I — Ashes on the Frontier",
            "Rowan and Rachel have returned to Oakhaven as the Root Blight stirs in Briarwood Verge.",
        )
