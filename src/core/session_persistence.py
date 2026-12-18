"""Session persistence service coordinating SaveMemento serialization and restoration."""

from __future__ import annotations

import random
from typing import TYPE_CHECKING

from src.core.fsm import GameMode, StateMachine
from src.core.persistence import SaveMemento
from src.core.save_manager import SaveManager
from src.entities.party import Party
from src.systems.progression.progression_service import ProgressionService
from src.systems.quests import QuestManager

if TYPE_CHECKING:
    from src.core.session import GameSession


class SessionPersistenceService:
    """Handles building and applying SaveMementos for GameSession."""

    def __init__(self, save_manager: SaveManager, progression: ProgressionService) -> None:
        self.save_manager = save_manager
        self.progression = progression

    def build_memento(self, session: GameSession, slot_id: int = 1) -> SaveMemento:
        party_dict = session.party.to_dict()
        party_dict["skill_trees"] = {
            cid: tree.to_dict() for cid, tree in session.skill_trees.items()
        }
        party_dict["quests"] = session.quest_manager.to_dict()
        party_dict["discovered_maps"] = sorted(session.navigation.discovered_maps)
        return SaveMemento(
            slot_id=slot_id,
            play_time_seconds=session.play_time_seconds,
            current_mode=session.current_mode.name,
            map_id=session.navigation.map_id,
            player_x=session.navigation.player_x,
            player_y=session.navigation.player_y,
            player_pixel_x=session.navigation.player_pixel_x,
            player_pixel_y=session.navigation.player_pixel_y,
            party=party_dict,
            run_seed=session.seed,
        )

    def apply_memento(self, session: GameSession, memento: SaveMemento) -> None:
        session.party = Party.from_dict(memento.party)
        raw_trees = memento.party.get("skill_trees", {})
        session.skill_trees = self.progression.restore_skill_trees(raw_trees, session.party)

        session.quest_manager = QuestManager(event_bus=session.event_bus, party=session.party)
        session.quest_manager.load_dict(memento.party.get("quests"))
        session.quest_manager.initialize_auto_quests()

        session.navigation.set_location(
            map_id=memento.map_id,
            tile_x=memento.player_x,
            tile_y=memento.player_y,
            pixel_x=memento.player_pixel_x,
            pixel_y=memento.player_pixel_y,
            sync=True,
        )
        raw_discovered = memento.party.get("discovered_maps")
        if isinstance(raw_discovered, list) and raw_discovered:
            session.navigation.discovered_maps = set(raw_discovered)
            session.navigation.record_visited_map(memento.map_id)
        else:
            session.navigation.discovered_maps = {memento.map_id}

        session.navigation.pending_act_intro_id = self.progression.resolve_pending_act_intro(
            session.quest_manager, session.party
        )
        session.play_time_seconds = memento.play_time_seconds
        session.seed = memento.run_seed or session.seed
        session.rng = random.Random(session.seed)

        target_mode = (
            GameMode[memento.current_mode]
            if memento.current_mode in GameMode.__members__
            else GameMode.EXPLORATION
        )
        session.fsm = StateMachine(initial_mode=target_mode)

    def save_slot(self, session: GameSession, slot_id: int = 1) -> bool:
        memento = self.build_memento(session, slot_id=slot_id)
        return session.save_manager.save_game(memento, slot_id=slot_id)

    def load_slot(self, session: GameSession, slot_id: int = 1) -> bool:
        memento = session.save_manager.load_game(slot_id=slot_id)
        if memento is None:
            return False
        self.apply_memento(session, memento)
        return True
