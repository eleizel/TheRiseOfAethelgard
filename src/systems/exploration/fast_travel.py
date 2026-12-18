"""Pure domain helpers for Fast Travel hubs and minimap marker classification."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass


@dataclass(frozen=True)
class FastTravelHub:
    """A major hub destination reachable via Fast Travel once discovered."""

    map_id: str
    name: str
    act_label: str
    spawn_x: float
    spawn_y: float


FAST_TRAVEL_HUBS: tuple[FastTravelHub, ...] = (
    FastTravelHub(
        map_id="oakhaven_village_main",
        name="Oakhaven Village",
        act_label="Act 1",
        spawn_x=560.0,
        spawn_y=520.0,
    ),
    FastTravelHub(
        map_id="amberfell_town",
        name="Amberfell Town",
        act_label="Act 2",
        spawn_x=640.0,
        spawn_y=360.0,
    ),
    FastTravelHub(
        map_id="lyceum_courtyard",
        name="The Lyceum",
        act_label="Act 2",
        spawn_x=640.0,
        spawn_y=360.0,
    ),
    FastTravelHub(
        map_id="broken_light_priory",
        name="Broken Light Priory",
        act_label="Act 3",
        spawn_x=640.0,
        spawn_y=360.0,
    ),
    FastTravelHub(
        map_id="lindenbrook_village",
        name="Lindenbrook Village",
        act_label="Act 3",
        spawn_x=640.0,
        spawn_y=360.0,
    ),
    FastTravelHub(
        map_id="capital_lower_district",
        name="Aethelgard Capital",
        act_label="Act 4",
        spawn_x=400.0,
        spawn_y=340.0,
    ),
)


def is_hub_unlocked(hub: FastTravelHub, discovered_maps: Iterable[str]) -> bool:
    """Return True if the hub's map_id has been discovered by the player."""
    return hub.map_id in set(discovered_maps)


def get_unlocked_hubs(discovered_maps: Iterable[str]) -> list[FastTravelHub]:
    """Return all Fast Travel hubs unlocked by the player's discovered maps."""
    discovered = set(discovered_maps)
    return [hub for hub in FAST_TRAVEL_HUBS if hub.map_id in discovered]


def classify_minimap_marker(trigger_type: str, dialogue_id: str | None = None) -> str:
    """Classify a map trigger into a minimap marker category.

    Returns one of: 'portal', 'shop', 'inn', 'npc', 'event'.
    """
    ttype = (trigger_type or "").lower()
    if ttype in ("portal", "map_transition", "exit"):
        return "portal"
    if ttype == "npc_dialogue":
        did = (dialogue_id or "").lower()
        if any(k in did for k in ("shop", "armory", "merchant", "blacksmith", "vendor")):
            return "shop"
        if any(k in did for k in ("inn", "tavern", "rest", "innkeeper")):
            return "inn"
        return "npc"
    return "event"
