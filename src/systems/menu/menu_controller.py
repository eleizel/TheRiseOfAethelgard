"""Pure-domain controller for Camp/Pause Menu navigation data and actions."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Final

from src.data.items import ITEM_REGISTRY, ItemType

if TYPE_CHECKING:
    from src.core.session import GameSession
    from src.entities.character import Character


@dataclass(frozen=True)
class MenuTabSpec:
    """Declarative configuration for a Camp Journal tab."""

    id: str
    label: str


MENU_TABS: Final[tuple[MenuTabSpec, ...]] = (
    MenuTabSpec(id="roster", label="Roster"),
    MenuTabSpec(id="inventory", label="Inventory"),
    MenuTabSpec(id="equipment", label="Equipment"),
    MenuTabSpec(id="skill_trees", label="Skill Trees"),
    MenuTabSpec(id="quests", label="Quests"),
    MenuTabSpec(id="save_game", label="Save Game"),
    MenuTabSpec(id="return", label="Return"),
)


@dataclass(frozen=True)
class MenuActionResult:
    """Outcome of a domain action triggered from the Camp Menu."""

    success: bool
    message: str
    close_picker: bool = False


class CampMenuController:
    """Pure-domain service handling Camp Menu rules, item usage, gear swaps, and saves."""

    def __init__(self, session: GameSession) -> None:
        self.session = session

    def get_tab_labels(self) -> list[str]:
        return [tab.label for tab in MENU_TABS]

    # ------------------------------------------------------------------
    # Roster
    # ------------------------------------------------------------------
    def can_start_reorder(self, char_index: int) -> MenuActionResult:
        members = self.session.party.active_members
        if not members or char_index < 0 or char_index >= len(members):
            return MenuActionResult(False, "")
        if char_index == 0:
            return MenuActionResult(
                False,
                "Rowan is locked to Slot 1. Swap active/reserve at Town Inns or Rowan's cottage.",
            )
        if len(members) <= 2:
            return MenuActionResult(
                False,
                "Active/Reserve swaps are available at Town Inns and Rowan's cottage.",
            )
        return MenuActionResult(
            True,
            f"Reordering {members[char_index].name}: [W/S] Move, [ENTER] Done.",
        )

    def move_roster_member(self, char_index: int, delta: int) -> tuple[int, str | None]:
        members = self.session.party.active_members
        target_index = char_index + delta
        if delta < 0 and char_index <= 1:
            return char_index, None
        if delta > 0 and char_index >= len(members) - 1:
            return char_index, None
        if self.session.party.reorder_active(char_index, target_index):
            return target_index, f"Moved {members[target_index].name} to Slot {target_index + 1}."
        return char_index, None

    # ------------------------------------------------------------------
    # Inventory (Field Item Usage & Equip from Inventory)
    # ------------------------------------------------------------------
    def activate_inventory_item(self, item_id: str) -> tuple[bool, MenuActionResult]:
        """Validate/use an inventory item. Returns (needs_target_picker, result)."""
        item_def = ITEM_REGISTRY.get(item_id)
        if item_def is None:
            return False, MenuActionResult(False, "")

        if item_def.item_type == ItemType.MATERIAL:
            return False, MenuActionResult(
                False,
                "Materials have no field effect — sell them at any shop for gold.",
            )

        if (
            item_def.item_type == ItemType.CONSUMABLE
            and item_def.apply_status
            and item_def.heal_hp == 0
            and item_def.heal_mp == 0
            and not item_def.cleanse_status
            and not item_def.revive
        ):
            return False, MenuActionResult(False, f"{item_def.name} can only be used in combat.")

        if item_def.item_type == ItemType.CONSUMABLE and item_def.target_all_allies:
            living = [m for m in self.session.party.active_members if m.is_alive]
            if living:
                total_healed = sum(m.heal(item_def.heal_hp) for m in living)
                self.session.party.remove_item(item_id, 1)
                return False, MenuActionResult(
                    True,
                    f"Used {item_def.name} on the party (+{total_healed} total HP)!",
                )
            return False, MenuActionResult(False, "No living allies to heal.")

        return True, MenuActionResult(True, "")

    def apply_inventory_item_to_target(self, item_id: str, target: Character) -> MenuActionResult:
        """Apply a consumable or equippable item to target character."""
        item_def = ITEM_REGISTRY.get(item_id)
        if item_def is None:
            return MenuActionResult(False, "", close_picker=True)

        if item_def.item_type == ItemType.CONSUMABLE:
            parts: list[str] = []
            if item_def.revive and not target.is_alive:
                revive_hp = max(1, int(target.effective_stats.max_hp * item_def.revive_hp_ratio))
                target.current_hp = revive_hp
                parts.append(f"revived with {revive_hp} HP")
            elif item_def.heal_hp > 0:
                healed = target.heal(item_def.heal_hp)
                parts.append(f"+{healed} HP")
            if item_def.heal_mp > 0:
                restored = target.restore_mp(item_def.heal_mp)
                parts.append(f"+{restored} MP")
            if item_def.cleanse_status:
                target.clear_negative_statuses()
                parts.append("cleansed")
            self.session.party.remove_item(item_id, 1)
            effect_str = ", ".join(parts) if parts else "used"
            return MenuActionResult(
                True,
                f"Used {item_def.name} on {target.name} ({effect_str})!",
                close_picker=True,
            )

        slot_map = {
            ItemType.WEAPON: 0,
            ItemType.ARMOR: 1,
            ItemType.ACCESSORY: 2,
        }
        slot_idx = slot_map.get(item_def.item_type)
        if slot_idx is not None:
            return self.equip_slot_item(target, slot_idx, item_id)

        return MenuActionResult(False, "", close_picker=True)

    # ------------------------------------------------------------------
    # Equipment
    # ------------------------------------------------------------------
    def get_compatible_equipment_options(self, slot_idx: int) -> list[str | None]:
        """Return item IDs matching slot_idx, with None representing [Unequip]."""
        slot_type = (ItemType.WEAPON, ItemType.ARMOR, ItemType.ACCESSORY)[slot_idx]
        options: list[str | None] = [None]
        for item_id, qty in self.session.party.inventory.items():
            if qty > 0:
                item_def = ITEM_REGISTRY.get(item_id)
                if item_def and item_def.item_type == slot_type:
                    options.append(item_id)
        return options

    def equip_slot_item(
        self, char: Character, slot_idx: int, chosen_id: str | None
    ) -> MenuActionResult:
        """Equip chosen_id (or unequip when None) on char's given slot (0=weapon, 1=armor, 2=acc)."""
        slot_attr, slot_label = (
            ("weapon", "weapon"),
            ("armor", "armor"),
            ("accessory", "accessory"),
        )[slot_idx]

        old = getattr(char.equipment, slot_attr)
        if old:
            self.session.party.add_item(old, 1)
        setattr(char.equipment, slot_attr, chosen_id)

        if chosen_id:
            self.session.party.remove_item(chosen_id, 1)
            it = ITEM_REGISTRY.get(chosen_id)
            msg = f"Equipped {it.name if it else chosen_id} on {char.name}!"
        else:
            msg = f"Unequipped {slot_label} on {char.name}."
        return MenuActionResult(True, msg, close_picker=True)

    # ------------------------------------------------------------------
    # Skill Trees, Quests & Save Slots
    # ------------------------------------------------------------------
    def unlock_skill_node(self, char: Character, node_id: str) -> MenuActionResult:
        tree = self.session.skill_trees.get(char.id)
        if tree is None or node_id not in tree.nodes:
            return MenuActionResult(False, "Skill tree unavailable.")
        can, reason = tree.can_unlock(node_id, char.skill_points)
        if can:
            tree.unlock_node(char, node_id)
            return MenuActionResult(True, f"Unlocked {tree.nodes[node_id].name}!")
        return MenuActionResult(False, f"Cannot unlock: {reason}")

    def get_quest_entries(self) -> list[tuple[str, bool]]:
        qm = self.session.quest_manager
        entries: list[tuple[str, bool]] = [(qid, False) for qid in qm.active_quests]
        entries.extend((qid, True) for qid in qm.completed_quests)
        return entries

    def track_quest(self, quest_id: str, is_done: bool) -> MenuActionResult:
        if is_done:
            return MenuActionResult(False, "Completed quests cannot be tracked.")
        qm = self.session.quest_manager
        if qm.set_tracked_quest(quest_id):
            defn = qm.registry.get(quest_id)
            return MenuActionResult(True, f"Tracking quest: {defn.title if defn else quest_id}")
        return MenuActionResult(False, "Unable to track quest.")

    def save_to_slot(self, slot: int) -> MenuActionResult:
        if self.session.save_game(slot_id=slot):
            return MenuActionResult(True, f"Game successfully saved to Slot {slot}!")
        return MenuActionResult(False, "Failed to save game!")
