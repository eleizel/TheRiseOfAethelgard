"""Pure-domain Travel Banter availability & persistence manager."""

from __future__ import annotations

from typing import TYPE_CHECKING

from src.data.story.banter_data import TRAVEL_BANTERS, BanterDefinition

if TYPE_CHECKING:
    from src.core.session import GameSession


class BanterManager:
    """Evaluates available optional Travel Banter skits and tracks seen IDs."""

    @staticmethod
    def get_seen_ids(session: GameSession) -> set[str]:
        raw = session.party.quest_flags.get("seen_banters", [])
        if isinstance(raw, list):
            return {str(x) for x in raw}
        return set()

    @classmethod
    def mark_seen(cls, session: GameSession, banter_id: str) -> None:
        seen = cls.get_seen_ids(session)
        seen.add(banter_id)
        session.party.quest_flags["seen_banters"] = sorted(seen)

    @classmethod
    def get_available_banters(cls, session: GameSession) -> list[BanterDefinition]:
        seen = cls.get_seen_ids(session)
        party_ids = {m.id for m in session.party.active_members + session.party.reserve_members}
        available: list[BanterDefinition] = []
        for banter in TRAVEL_BANTERS.values():
            if banter.id in seen:
                continue
            if not all(cid in party_ids for cid in banter.required_characters):
                continue
            if banter.map_ids and session.map_id not in banter.map_ids:
                continue
            if banter.required_flags and not all(
                bool(session.party.quest_flags.get(f)) for f in banter.required_flags
            ):
                continue
            available.append(banter)
        return available

    @classmethod
    def get_next_banter(cls, session: GameSession) -> BanterDefinition | None:
        avail = cls.get_available_banters(session)
        return avail[0] if avail else None
