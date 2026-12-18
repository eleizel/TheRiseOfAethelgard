"""Explicit world navigation and pending-transition state container."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class WorldNavigationState:
    """Tracks current map, player coordinates, discovered maps, and pending transitions."""

    map_id: str = "oakhaven_village"
    player_x: int = 10
    player_y: int = 10
    player_pixel_x: float | None = None
    player_pixel_y: float | None = None
    needs_exploration_sync: bool = False
    pending_map_transition: tuple[str, float, float] | None = None
    pending_dialogue_id: str | None = None
    pending_shop_id: str | None = None
    pending_act_intro_id: str | None = None
    discovered_maps: set[str] = field(default_factory=lambda: {"oakhaven_village"})

    def reset_for_new_game(self) -> None:
        self.map_id = "oakhaven_village"
        self.player_x = 10
        self.player_y = 10
        self.player_pixel_x = None
        self.player_pixel_y = None
        self.needs_exploration_sync = True
        self.pending_map_transition = None
        self.pending_dialogue_id = None
        self.pending_shop_id = None
        self.pending_act_intro_id = "act1"
        self.discovered_maps = {"oakhaven_village"}

    def record_visited_map(self, map_id: str) -> None:
        if map_id:
            self.discovered_maps.add(map_id)

    def set_location(
        self,
        map_id: str,
        tile_x: int,
        tile_y: int,
        pixel_x: float | None = None,
        pixel_y: float | None = None,
        sync: bool = True,
    ) -> None:
        self.map_id = map_id
        self.player_x = tile_x
        self.player_y = tile_y
        self.player_pixel_x = pixel_x
        self.player_pixel_y = pixel_y
        self.needs_exploration_sync = sync
        self.record_visited_map(map_id)

    def queue_transition(self, map_id: str, target_x: float, target_y: float) -> None:
        self.pending_map_transition = (map_id, target_x, target_y)

    def consume_transition(self) -> tuple[str, float, float] | None:
        pending = self.pending_map_transition
        self.pending_map_transition = None
        return pending
