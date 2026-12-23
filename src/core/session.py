"""GameSession orchestrating domain state, event bus, FSM, and specialized services."""

from __future__ import annotations

import random
from typing import Any

from src.core.events import EventBus, StateChangedEvent
from src.core.fsm import GameMode, StateMachine
from src.core.persistence import SaveMemento
from src.core.save_manager import SaveManager
from src.core.session_persistence import SessionPersistenceService
from src.core.settings import UserSettingsManager
from src.entities.party import Party
from src.systems.exploration.navigation_state import WorldNavigationState
from src.systems.progression.progression_service import ProgressionService
from src.systems.progression.skill_tree import CharacterSkillTree
from src.systems.quests import QuestManager


class GameSession:
    """Central domain session orchestrating party, progression, navigation, and persistence."""

    def __init__(
        self,
        event_bus: EventBus | None = None,
        save_manager: SaveManager | None = None,
        seed: int | None = None,
        settings_manager: UserSettingsManager | None = None,
    ) -> None:
        self.seed = seed if seed is not None else random.randint(1, 1_000_000)
        self.rng = random.Random(self.seed)
        self.event_bus = event_bus or EventBus()
        self.save_manager = save_manager or SaveManager()
        self.settings_manager = settings_manager or UserSettingsManager()
        self.fsm = StateMachine(initial_mode=GameMode.TITLE)

        self.navigation = WorldNavigationState()
        self.progression = ProgressionService()
        self.persistence = SessionPersistenceService(self.save_manager, self.progression)

        self.party = Party()
        self.skill_trees: dict[str, CharacterSkillTree] = {}
        self.quest_manager = QuestManager(event_bus=self.event_bus, party=self.party)
        self.play_time_seconds = 0.0
        self.combat: Any = None  # Populated when entering COMBAT mode
        self.difficulty: str = self.settings_manager.settings.difficulty
        self.settings_return_mode: GameMode = GameMode.TITLE
        self.pre_combat_snapshot: Any = None
        self.pending_combat_retry_return: bool = False
        self.ng_plus_cycle: int = 0
        self.opened_chests: list[str] = []
        self.codex_data: dict[str, Any] = {}
        self.astral_bonds: list[list[str]] = []
        self.equipment_upgrades: dict[str, int] = {}
        self.achievements: list[str] = []

    # ------------------------------------------------------------------
    # Navigation state delegation (preserves frozen public attributes)
    # ------------------------------------------------------------------
    @property
    def map_id(self) -> str:
        return self.navigation.map_id

    @map_id.setter
    def map_id(self, value: str) -> None:
        self.navigation.map_id = value
        self.navigation.record_visited_map(value)

    @property
    def player_x(self) -> int:
        return self.navigation.player_x

    @player_x.setter
    def player_x(self, value: int) -> None:
        self.navigation.player_x = value

    @property
    def player_y(self) -> int:
        return self.navigation.player_y

    @player_y.setter
    def player_y(self, value: int) -> None:
        self.navigation.player_y = value

    @property
    def player_pixel_x(self) -> float | None:
        return self.navigation.player_pixel_x

    @player_pixel_x.setter
    def player_pixel_x(self, value: float | None) -> None:
        self.navigation.player_pixel_x = value

    @property
    def player_pixel_y(self) -> float | None:
        return self.navigation.player_pixel_y

    @player_pixel_y.setter
    def player_pixel_y(self, value: float | None) -> None:
        self.navigation.player_pixel_y = value

    @property
    def _needs_exploration_sync(self) -> bool:
        return self.navigation.needs_exploration_sync

    @_needs_exploration_sync.setter
    def _needs_exploration_sync(self, value: bool) -> None:
        self.navigation.needs_exploration_sync = value

    @property
    def pending_act_intro_id(self) -> str | None:
        return self.navigation.pending_act_intro_id

    @pending_act_intro_id.setter
    def pending_act_intro_id(self, value: str | None) -> None:
        self.navigation.pending_act_intro_id = value

    @property
    def pending_shop_id(self) -> str | None:
        return self.navigation.pending_shop_id

    @pending_shop_id.setter
    def pending_shop_id(self, value: str | None) -> None:
        self.navigation.pending_shop_id = value

    @property
    def pending_dialogue_id(self) -> str | None:
        return self.navigation.pending_dialogue_id

    @pending_dialogue_id.setter
    def pending_dialogue_id(self, value: str | None) -> None:
        self.navigation.pending_dialogue_id = value

    @property
    def pending_map_transition(self) -> tuple[str, float, float] | None:
        return self.navigation.pending_map_transition

    @pending_map_transition.setter
    def pending_map_transition(self, value: tuple[str, float, float] | None) -> None:
        self.navigation.pending_map_transition = value

    # ------------------------------------------------------------------
    # FSM & Orchestration
    # ------------------------------------------------------------------
    @property
    def current_mode(self) -> GameMode:
        return self.fsm.current_mode

    def transition_to(self, target_mode: GameMode) -> bool:
        """Attempt to transition modes and emit domain event if successful."""
        old_mode = self.fsm.current_mode
        if self.fsm.transition_to(target_mode, self):
            self.event_bus.emit(
                StateChangedEvent(
                    previous_mode=old_mode.name,
                    new_mode=target_mode.name,
                )
            )
            return True
        return False

    def rest_at_inn(self, cost: int = 50) -> bool:
        """Attempt to rest at an inn, deducting cost and fully restoring party HP/MP and cleansing status."""
        return self.progression.rest_at_inn(self.party, cost=cost)

    def has_character(self, char_id: str) -> bool:
        """Return True if char_id is already unlocked in active or reserve party."""
        return self.progression.has_character(self.party, char_id)

    def unlock_character(self, char_id: str, skill_points_bonus: int = 0) -> Any | None:
        """Unlock a new companion at Rowan's current level (or restore NG+ inherited companion)."""
        inherited = self.codex_data.get("ng_plus_inherited_companions", {})
        if isinstance(inherited, dict) and char_id in inherited and not self.has_character(char_id):
            from src.data.skill_trees import CHARACTER_TREES
            from src.entities.character import Character
            from src.systems.progression.skill_tree import CharacterSkillTree

            payload = inherited.pop(char_id)
            char = Character.from_dict(payload["character"])
            self.party.add_character(char)
            if payload.get("skill_tree"):
                self.skill_trees[char_id] = CharacterSkillTree.from_dict(
                    payload["skill_tree"], CHARACTER_TREES.get(char_id, {})
                )
            else:
                self.progression.ensure_party_skill_trees(self.party, self.skill_trees)
            self.party.sync_equipment_upgrades()
            return char
        return self.progression.unlock_character(
            self.party, self.skill_trees, char_id, skill_points_bonus=skill_points_bonus
        )

    def initialize_new_game(self) -> None:
        """Create new game state starting in Oakhaven with Rowan and Rachel."""
        self.party, self.skill_trees = self.progression.create_starting_party_and_trees()
        self.navigation.reset_for_new_game()
        self.play_time_seconds = 0.0
        self.quest_manager = QuestManager(event_bus=self.event_bus, party=self.party)
        self.quest_manager.initialize_auto_quests()
        self.transition_to(GameMode.EXPLORATION)

    def create_memento(self, slot_id: int = 1) -> SaveMemento:
        """Create a serializable snapshot of current session state."""
        return self.persistence.build_memento(self, slot_id=slot_id)

    def restore_from_memento(self, memento: SaveMemento) -> None:
        """Restore session state from a verified memento."""
        self.persistence.apply_memento(self, memento)

    def save_game(self, slot_id: int = 1) -> bool:
        """Persist current session to designated slot."""
        return self.persistence.save_slot(self, slot_id=slot_id)

    def load_game(self, slot_id: int = 1) -> bool:
        """Load session from designated slot."""
        return self.persistence.load_slot(self, slot_id=slot_id)

    def capture_combat_snapshot(self, enemies: list[Any] | None = None) -> None:
        """Capture a pre-combat snapshot for instant Retry / Re-equip & Retry."""
        from src.systems.combat.combat_service import CombatRetryService

        target_enemies = enemies if enemies is not None else (
            getattr(self.combat, "enemies", []) if self.combat is not None else []
        )
        self.pre_combat_snapshot = CombatRetryService.capture_snapshot(
            self, target_enemies, difficulty=self.difficulty
        )

    def retry_combat(self, keep_current_equipment: bool = False) -> bool:
        """Restore pre-combat snapshot and restart combat."""
        if self.pre_combat_snapshot is None:
            return False
        from src.systems.combat.combat_service import CombatRetryService

        CombatRetryService.restore_and_build_combat(
            self,
            self.pre_combat_snapshot,
            keep_current_equipment=keep_current_equipment,
        )
        self.pending_combat_retry_return = False
        return self.transition_to(GameMode.COMBAT)
