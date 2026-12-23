"""Craftable and socketable weapon/armor Runes catalog."""

from __future__ import annotations

from typing import Final

from src.entities.actor import Stats
from src.entities.item_models import ItemDefinition, ItemType

RUNE_ITEMS: Final[dict[str, ItemDefinition]] = {
    # Weapon Runes
    "rune_ember": ItemDefinition(
        id="rune_ember",
        name="Ember Rune",
        description="Weapon rune granting +4 ATK and a 25% chance to inflict Burn on hit.",
        item_type=ItemType.RUNE,
        rune_slot="weapon",
        value=150,
        stat_bonus=Stats(attack=4),
        on_hit_status=(("BURN", 0.25),),
    ),
    "rune_venom": ItemDefinition(
        id="rune_venom",
        name="Venom Rune",
        description="Weapon rune granting +3 ATK, +2% Crit, and 30% chance to inflict Poison.",
        item_type=ItemType.RUNE,
        rune_slot="weapon",
        value=150,
        stat_bonus=Stats(attack=3, crit_chance=0.02),
        on_hit_status=(("POISON", 0.30),),
    ),
    "rune_sunwarden": ItemDefinition(
        id="rune_sunwarden",
        name="Sunwarden Rune",
        description="Weapon rune granting +5 ATK, +5 MAG, and 20% chance to inflict Vulnerable.",
        item_type=ItemType.RUNE,
        rune_slot="weapon",
        value=260,
        stat_bonus=Stats(attack=5, magic_attack=5),
        on_hit_status=(("VULNERABLE", 0.20),),
    ),
    "rune_astral_edge": ItemDefinition(
        id="rune_astral_edge",
        name="Astral Edge Rune",
        description="Weapon rune granting +8 ATK, +8 MAG, and +5% Crit Chance.",
        item_type=ItemType.RUNE,
        rune_slot="weapon",
        value=420,
        stat_bonus=Stats(attack=8, magic_attack=8, crit_chance=0.05),
    ),
    # Armor Runes
    "rune_ironbark": ItemDefinition(
        id="rune_ironbark",
        name="Ironbark Rune",
        description="Armor rune granting +25 HP, +4 DEF, and Poison immunity.",
        item_type=ItemType.RUNE,
        rune_slot="armor",
        value=150,
        stat_bonus=Stats(max_hp=25, defense=4),
        status_immunities=("POISON",),
    ),
    "rune_aegis": ItemDefinition(
        id="rune_aegis",
        name="Aegis Rune",
        description="Armor rune granting +6 DEF, +6 MDEF, and passive Defense Up.",
        item_type=ItemType.RUNE,
        rune_slot="armor",
        value=260,
        stat_bonus=Stats(defense=6, magic_defense=6),
        passive_statuses=("DEFENSE_UP",),
    ),
    "rune_thorns": ItemDefinition(
        id="rune_thorns",
        name="Bramble Rune",
        description="Armor rune granting +4 DEF and a 30% chance to inflict Bleed when hit.",
        item_type=ItemType.RUNE,
        rune_slot="armor",
        value=240,
        stat_bonus=Stats(defense=4),
        on_hit_received_status=(("BLEED", 0.30),),
    ),
    "rune_starlight_ward": ItemDefinition(
        id="rune_starlight_ward",
        name="Starlight Ward Rune",
        description="Armor rune granting +40 HP, +8 MDEF, and immunity to Stun & Blind.",
        item_type=ItemType.RUNE,
        rune_slot="armor",
        value=420,
        stat_bonus=Stats(max_hp=40, magic_defense=8),
        status_immunities=("STUN", "BLIND"),
    ),
}
