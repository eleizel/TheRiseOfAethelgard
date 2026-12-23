# Service Contracts & Shared Domain Types

This document summarizes the explicit input/output contracts between domain services (`src/core/`, `src/entities/`, `src/systems/`) and frontend presentation views (`src/frontends/pygame_ce/`).

All shared protocols and typed data contracts live in [src/core/contracts.py](../src/core/contracts.py) and are pure domain (zero `pygame` imports, enforced by [tests/test_architecture_boundary.py](../tests/test_architecture_boundary.py)).

---

## 1. Shared Protocols (`src/core/contracts.py`)

| Protocol | Purpose | Implemented By |
| :--- | :--- | :--- |
| `CombatantProtocol` | Common combat actor interface (`id`, `name`, `current_hp`, `statuses`, `is_alive`, `effective_stats`, `take_damage()`, `heal()`) | `Character`, `Enemy` |
| `SerializableProtocol` | Save-payload serialization (`to_dict() -> dict[str, Any]`) | `Character`, `Enemy`, `Party`, `Equipment`, `CharacterSkillTree`, `QuestProgress`, `SaveMemento` |
| `ViewProtocol` | Standard frontend screen lifecycle (`on_enter`, `on_exit`, `handle_event`, `update`, `draw`) | All views in `src/frontends/pygame_ce/views/` |

---

## 2. Service Input / Output Contracts

### `RoundCombat` (`src/systems/combat/round_combat.py`)
- **Inputs:** `party: Party`, `enemies: list[Enemy]`, `event_bus: EventBus | None`, `seed: int | None`
- **Outputs:**
  - `victory_rewards: VictoryRewards` (typed dataclass with `total_exp`, `exp_per_member`, `reserve_exp`, `reserve_level_ups`, `total_gold`, `level_ups`, `dropped_items`; supports dict-like `.get()` / `[]` / `in` access).
  - `last_action_result: ActionResult | None`

### `CombatCommandService` (`src/systems/combat/combat_service.py`)
- **Methods:** `get_combat_consumables(party)`, `can_use_ability(char, ability_id)`, `get_valid_targets(combat, action_type, ability_id)`, `is_fixed_scope(action_type, ability_id)`, `build_player_action(...) -> CombatAction`.

### `CampMenuController` (`src/systems/menu/menu_controller.py`)
- **Inputs:** `session: GameSession`
- **Outputs:**
  - `get_manageable_members() -> list[Character]` (active + reserve members)
  - `can_start_reorder(char_index) -> MenuActionResult`
  - `activate_inventory_item(item_id) -> tuple[bool, MenuActionResult]`
  - `apply_inventory_item_to_target(item_id, target) -> MenuActionResult`
  - `equip_slot_item(char, slot_idx, item_id) -> MenuActionResult`
  - `compute_equipment_stat_deltas(char, slot_idx, candidate_id) -> EquipmentStatDeltas`

### `QuestManager` (`src/systems/quests/quest_manager.py`)
- **Outputs:**
  - `get_tracked_quest() -> TrackedQuestSummary | None` (typed dataclass with `definition`, `progress`, `step`, `step_label`, `title`, `is_main`; supports tuple unpacking `defn, prog, step = tracked`).

### `ShopSystem` (`src/systems/shop/shop_system.py`)
- **Outputs:**
  - `buy_item(party, item_id, qty) -> ShopTransactionResult`
  - `sell_item(party, item_id, qty) -> ShopTransactionResult`
  - `sell_all_junk(party) -> SellJunkResult`

### `DialogueController` (`src/systems/dialogue/dialogue_controller.py`)
- **Outputs:** `DialogueLoadResult`, `ActionTriggerOutcome`

### `ProgressionService` (`src/systems/progression/progression_service.py`)
- **Outputs:** `unlock_character(char_id, ...) -> Character`, `unlock_skill_node(...) -> tuple[bool, str]`

### `WorldNavigationState` (`src/systems/exploration/navigation_state.py`) & `FastTravel` (`src/systems/exploration/fast_travel.py`)
- **Outputs:** `get_unlocked_hubs(discovered_maps) -> list[FastTravelHub]`, `classify_minimap_marker(trigger_type, dialogue_id) -> str`

### `SessionPersistenceService` (`src/core/session_persistence.py`)
- **Outputs:** `save_to_slot(session, slot_id) -> bool`, `load_from_slot(session, slot_id) -> bool`
