"""Pure-domain Forge system for equipment upgrades (+1..+3) and Rune crafting/socketing."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from src.data.items import ITEM_REGISTRY, ItemType
from src.entities.character import UPGRADE_STAT_MULTIPLIERS, Character
from src.entities.party import Party

MAX_UPGRADE_LEVEL: Final[int] = 3

UPGRADE_TIER_COSTS: Final[dict[int, tuple[int, tuple[str, ...], int]]] = {
    1: (120, ("frontier_scrap_iron", "ancient_bark", "beast_fang", "blighted_spore_sac"), 2),
    2: (280, ("shattered_rune_shard", "mire_amber_resin", "tarnished_censer_fragment", "gargoyle_obsidian_chip"), 2),
    3: (520, ("crypt_silver_filigree", "cistern_pearl_shard", "sanguine_crystal_dust", "astral_void_sliver", "celestial_star_filament"), 2),
}

RUNE_CRAFT_RECIPES: Final[dict[str, tuple[int, dict[str, int]]]] = {
    "rune_ember": (100, {"beast_fang": 2}),
    "rune_venom": (100, {"blighted_spore_sac": 2}),
    "rune_ironbark": (100, {"ancient_bark": 2}),
    "rune_thorns": (180, {"mire_amber_resin": 2}),
    "rune_sunwarden": (220, {"shattered_rune_shard": 2}),
    "rune_aegis": (220, {"gargoyle_obsidian_chip": 2}),
    "rune_astral_edge": (380, {"astral_void_sliver": 2}),
    "rune_starlight_ward": (380, {"celestial_star_filament": 1}),
}


@dataclass(frozen=True)
class ForgeResult:
    success: bool
    message: str


class ForgeSystem:
    """Handles weapon/armor upgrade tiers (+1..+3), rune crafting, and socketing."""

    @staticmethod
    def _pick_materials(party: Party, pool: tuple[str, ...], needed: int) -> list[tuple[str, int]] | None:
        picked: list[tuple[str, int]] = []
        remaining = needed
        for mat_id in pool:
            have = party.inventory.get(mat_id, 0)
            if have <= 0:
                continue
            take = min(have, remaining)
            picked.append((mat_id, take))
            remaining -= take
            if remaining == 0:
                return picked
        return None

    @classmethod
    def can_upgrade_equipment(cls, party: Party, item_id: str) -> tuple[bool, str]:
        item_def = ITEM_REGISTRY.get(item_id)
        if item_def is None or item_def.item_type not in (ItemType.WEAPON, ItemType.ARMOR):
            return False, "Only weapons and armor can be upgraded."
        current = int(party.equipment_upgrades.get(item_id, 0))
        if current >= MAX_UPGRADE_LEVEL:
            return False, f"{item_def.name} is already at max rank (+{MAX_UPGRADE_LEVEL})."
        next_lvl = current + 1
        gold_cost, mat_pool, mat_qty = UPGRADE_TIER_COSTS[next_lvl]
        if party.gold < gold_cost:
            return False, f"Requires {gold_cost} G (have {party.gold} G)."
        if cls._pick_materials(party, mat_pool, mat_qty) is None:
            return False, f"Requires {mat_qty} tier-{next_lvl} forging materials."
        return True, f"Ready to upgrade {item_def.name} to +{next_lvl} ({gold_cost} G)."

    @classmethod
    def upgrade_equipment(cls, party: Party, item_id: str) -> ForgeResult:
        ok, msg = cls.can_upgrade_equipment(party, item_id)
        if not ok:
            return ForgeResult(False, msg)
        next_lvl = int(party.equipment_upgrades.get(item_id, 0)) + 1
        gold_cost, mat_pool, mat_qty = UPGRADE_TIER_COSTS[next_lvl]
        picked = cls._pick_materials(party, mat_pool, mat_qty)
        assert picked is not None
        party.gold -= gold_cost
        for mat_id, take in picked:
            party.remove_item(mat_id, take)
        party.equipment_upgrades[item_id] = next_lvl
        party.sync_equipment_upgrades()
        item_def = ITEM_REGISTRY[item_id]
        pct = int(round((UPGRADE_STAT_MULTIPLIERS[next_lvl] - 1.0) * 100))
        return ForgeResult(True, f"Upgraded {item_def.name} to +{next_lvl} (+{pct}% stats)!")

    @staticmethod
    def can_craft_rune(party: Party, rune_id: str) -> tuple[bool, str]:
        recipe = RUNE_CRAFT_RECIPES.get(rune_id)
        item_def = ITEM_REGISTRY.get(rune_id)
        if recipe is None or item_def is None or item_def.item_type != ItemType.RUNE:
            return False, "Unknown rune recipe."
        gold_cost, req_mats = recipe
        if party.gold < gold_cost:
            return False, f"Requires {gold_cost} G (have {party.gold} G)."
        for mat_id, qty in req_mats.items():
            if not party.has_item(mat_id, qty):
                mat_name = ITEM_REGISTRY[mat_id].name if mat_id in ITEM_REGISTRY else mat_id
                return False, f"Requires {qty}x {mat_name}."
        return True, f"Ready to craft {item_def.name} ({gold_cost} G)."

    @classmethod
    def craft_rune(cls, party: Party, rune_id: str) -> ForgeResult:
        ok, msg = cls.can_craft_rune(party, rune_id)
        if not ok:
            return ForgeResult(False, msg)
        gold_cost, req_mats = RUNE_CRAFT_RECIPES[rune_id]
        party.gold -= gold_cost
        for mat_id, qty in req_mats.items():
            party.remove_item(mat_id, qty)
        party.add_item(rune_id, 1)
        return ForgeResult(True, f"Crafted {ITEM_REGISTRY[rune_id].name}!")

    @staticmethod
    def socket_rune(party: Party, char: Character, slot: str, rune_id: str | None) -> ForgeResult:
        """Socket a rune (or unsocket when rune_id is None) into 'weapon' or 'armor'."""
        if slot not in ("weapon", "armor"):
            return ForgeResult(False, "Rune slot must be 'weapon' or 'armor'.")
        attr = "weapon_rune" if slot == "weapon" else "armor_rune"
        if rune_id is not None:
            r_def = ITEM_REGISTRY.get(rune_id)
            if r_def is None or r_def.item_type != ItemType.RUNE or r_def.rune_slot != slot:
                return ForgeResult(False, f"Incompatible rune for {slot} slot.")
            if not party.has_item(rune_id, 1):
                return ForgeResult(False, "Rune not in inventory.")
            party.remove_item(rune_id, 1)

        old_rune = getattr(char.equipment, attr)
        if old_rune:
            party.add_item(old_rune, 1)
        setattr(char.equipment, attr, rune_id)
        eff = char.effective_stats
        char.current_hp = min(char.current_hp, eff.max_hp)
        char.current_mp = min(char.current_mp, eff.max_mp)
        if rune_id:
            return ForgeResult(True, f"Socketed {ITEM_REGISTRY[rune_id].name} into {char.name}'s {slot}!")
        return ForgeResult(True, f"Removed rune from {char.name}'s {slot}.")
