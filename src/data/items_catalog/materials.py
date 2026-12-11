"""Sellable monster materials and junk loot definitions."""

from __future__ import annotations

from typing import Final

from src.entities.item_models import ItemDefinition, ItemType

MATERIAL_ITEMS: Final[dict[str, ItemDefinition]] = {
    # ------------------------------------------------------------------
    # Materials / Junk Loot (100% sell value at any shop)
    # ------------------------------------------------------------------
    "beast_fang": ItemDefinition(
        id="beast_fang",
        name="Beast Fang",
        description="Sharp hound fang. No practical use; sell to merchants for gold.",
        item_type=ItemType.MATERIAL,
        value=18,
    ),
    "ancient_bark": ItemDefinition(
        id="ancient_bark",
        name="Ancient Bark",
        description="Petrified treant bark prized by woodcarvers. Sell for gold.",
        item_type=ItemType.MATERIAL,
        value=32,
    ),
    "blighted_spore_sac": ItemDefinition(
        id="blighted_spore_sac",
        name="Blighted Spore Sac",
        description="Dried fungal sac from Briarwood. Sell to merchants for gold.",
        item_type=ItemType.MATERIAL,
        value=22,
    ),
    "frontier_scrap_iron": ItemDefinition(
        id="frontier_scrap_iron",
        name="Frontier Scrap Iron",
        description="Dented armor plates and bolts. Smiths buy this by weight.",
        item_type=ItemType.MATERIAL,
        value=40,
    ),
    "mire_amber_resin": ItemDefinition(
        id="mire_amber_resin",
        name="Mire Amber Resin",
        description="Hardened bog resin. Valued by apothecaries and traders.",
        item_type=ItemType.MATERIAL,
        value=55,
    ),
    "shattered_rune_shard": ItemDefinition(
        id="shattered_rune_shard",
        name="Shattered Rune Shard",
        description="Spent arcane crystal fragment. Collectors pay well for it.",
        item_type=ItemType.MATERIAL,
        value=70,
    ),
    "tarnished_censer_fragment": ItemDefinition(
        id="tarnished_censer_fragment",
        name="Tarnished Censer Fragment",
        description="Scrap brass from ruined priory censers. Sell for gold.",
        item_type=ItemType.MATERIAL,
        value=95,
    ),
    "gargoyle_obsidian_chip": ItemDefinition(
        id="gargoyle_obsidian_chip",
        name="Gargoyle Obsidian Chip",
        description="Dense volcanic stone shard. Sell to merchants for gold.",
        item_type=ItemType.MATERIAL,
        value=120,
    ),
    "cistern_pearl_shard": ItemDefinition(
        id="cistern_pearl_shard",
        name="Cistern Pearl Shard",
        description="Iridescent shell fragment from the capital aqueducts.",
        item_type=ItemType.MATERIAL,
        value=155,
    ),
    "crypt_silver_filigree": ItemDefinition(
        id="crypt_silver_filigree",
        name="Crypt Silver Filigree",
        description="Tarnished silver trimmings from royal tombs. Sell for gold.",
        item_type=ItemType.MATERIAL,
        value=185,
    ),
    "sanguine_crystal_dust": ItemDefinition(
        id="sanguine_crystal_dust",
        name="Sanguine Crystal Dust",
        description="Crystallized hemomancy residue. Alchemists buy it.",
        item_type=ItemType.MATERIAL,
        value=220,
    ),
    "astral_void_sliver": ItemDefinition(
        id="astral_void_sliver",
        name="Astral Void Sliver",
        description="Cold violet shard left behind by Void entities. Sell for gold.",
        item_type=ItemType.MATERIAL,
        value=280,
    ),
    "celestial_star_filament": ItemDefinition(
        id="celestial_star_filament",
        name="Celestial Star Filament",
        description="Rare luminescent thread from astral constructs. High trade value.",
        item_type=ItemType.MATERIAL,
        value=360,
    ),
}
