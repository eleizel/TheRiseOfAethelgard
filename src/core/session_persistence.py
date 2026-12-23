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
        # Keep party & session v2 containers mirrored
        synced_upgrades = dict(session.party.equipment_upgrades) or dict(getattr(session, "equipment_upgrades", {}))
        synced_chests = sorted(set(session.party.opened_chests) | set(getattr(session, "opened_chests", [])))
        synced_bonds = [list(p) for p in getattr(session, "astral_bonds", [])]
        if session.party.astral_bonds and not synced_bonds:
            seen_pairs: set[tuple[str, str]] = set()
            for a_id, b_id in session.party.astral_bonds.items():
                pair = tuple(sorted((a_id, b_id)))
                if pair not in seen_pairs:
                    seen_pairs.add(pair)
                    synced_bonds.append(list(pair))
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
            difficulty=getattr(session, "difficulty", "classic"),
            ng_plus_cycle=int(getattr(session, "ng_plus_cycle", 0)),
            opened_chests=synced_chests,
            codex=dict(getattr(session, "codex_data", {})),
            astral_bonds=synced_bonds,
            equipment_upgrades=synced_upgrades,
            achievements=list(getattr(session, "achievements", [])),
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
        session.difficulty = memento.difficulty
        session.ng_plus_cycle = memento.ng_plus_cycle
        session.opened_chests = list(set(memento.opened_chests) | set(session.party.opened_chests))
        session.party.opened_chests = list(session.opened_chests)
        session.codex_data = dict(memento.codex)
        session.astral_bonds = [list(p) for p in memento.astral_bonds]
        for pair in session.astral_bonds:
            if len(pair) == 2:
                session.party.astral_bonds[pair[0]] = pair[1]
                session.party.astral_bonds[pair[1]] = pair[0]
        merged_upgrades = dict(session.party.equipment_upgrades)
        merged_upgrades.update(memento.equipment_upgrades)
        session.equipment_upgrades = dict(merged_upgrades)
        session.party.equipment_upgrades = dict(merged_upgrades)
        session.party.sync_equipment_upgrades()
        session.achievements = list(memento.achievements)
        from src.systems.codex.codex_service import CodexService

        session.pending_load_recap = CodexService.build_story_recap(session)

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
