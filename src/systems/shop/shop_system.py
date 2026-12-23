"""Pure-domain shop catalog, level-scaled armory stock, and buy/sell economy."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
from typing import Final

from src.core.contracts import SellJunkResult, ShopTransactionResult
from src.data.items import ITEM_REGISTRY, ItemDefinition, ItemType
from src.entities.party import Party


class ShopType(Enum):
    ARMORY = auto()
    GENERAL_SHOP = auto()
    ALCHEMIST = auto()


@dataclass(frozen=True)
class ShopDefinition:
    id: str
    name: str
    shop_type: ShopType
    keeper_name: str
    greeting: str
    city_name: str


SHOP_REGISTRY: Final[dict[str, ShopDefinition]] = {
    "oakhaven_armory": ShopDefinition(
        id="oakhaven_armory",
        name="Oakhaven Armory",
        shop_type=ShopType.ARMORY,
        keeper_name="Master Smith",
        greeting="Fine steel and sturdy mail, tempered for your company.",
        city_name="Oakhaven",
    ),
    "oakhaven_shop": ShopDefinition(
        id="oakhaven_shop",
        name="Oakhaven General Goods",
        shop_type=ShopType.GENERAL_SHOP,
        keeper_name="Shopkeeper",
        greeting="Stock up on poultices, tonics, and travel provisions!",
        city_name="Oakhaven",
    ),
    "oakhaven_alchemist": ShopDefinition(
        id="oakhaven_alchemist",
        name="Oakhaven Apothecary",
        shop_type=ShopType.ALCHEMIST,
        keeper_name="Alchemist",
        greeting="Tinctures, elixirs, and combat tonics brewed fresh.",
        city_name="Oakhaven",
    ),
    "amberfell_armory": ShopDefinition(
        id="amberfell_armory",
        name="Amberfell Frontier Forge",
        shop_type=ShopType.ARMORY,
        keeper_name="Forge-Warden Halvar",
        greeting="Pass-grade steel and heavy mail for the northern road.",
        city_name="Amberfell",
    ),
    "amberfell_shop": ShopDefinition(
        id="amberfell_shop",
        name="Amberfell Supply Post",
        shop_type=ShopType.GENERAL_SHOP,
        keeper_name="Merchant Tomas",
        greeting="Provisions, balms, and tonics for Mire expeditions.",
        city_name="Amberfell",
    ),
    "priory_armory": ShopDefinition(
        id="priory_armory",
        name="Broken Light Armory",
        shop_type=ShopType.ARMORY,
        keeper_name="Brother Caedmon",
        greeting="Consecrated blades and bastion plate for the Sunwarden.",
        city_name="Broken Light Priory",
    ),
    "priory_shop": ShopDefinition(
        id="priory_shop",
        name="Priory Dispensary",
        shop_type=ShopType.GENERAL_SHOP,
        keeper_name="Sister Brigid",
        greeting="Restorative salves, incense, and remedies for the faithful.",
        city_name="Broken Light Priory",
    ),
    "capital_armory": ShopDefinition(
        id="capital_armory",
        name="Capital Resistance Forge",
        shop_type=ShopType.ARMORY,
        keeper_name="Armorer Vance",
        greeting="Royal-grade steel smuggled straight from the old foundry.",
        city_name="High Capital",
    ),
    "capital_shop": ShopDefinition(
        id="capital_shop",
        name="Lower District Apothecary",
        shop_type=ShopType.GENERAL_SHOP,
        keeper_name="Merchant Lyssa",
        greeting="Elixirs, tonics, and supplies for the final push.",
        city_name="High Capital",
    ),
}

_ARMORY_TYPE_ORDER: dict[ItemType, int] = {
    ItemType.WEAPON: 0,
    ItemType.ARMOR: 1,
    ItemType.ACCESSORY: 2,
}


def party_armory_tier(party_avg_level: float) -> int:
    """Map party average level (1-30) to Armory equipment tier (1-6)."""
    lvl = max(1, round(party_avg_level))
    return max(1, min(6, (lvl - 1) // 5 + 1))


def get_shop_stock(shop_id: str, party_avg_level: float = 1.0) -> list[ItemDefinition]:
    """Return sorted list of ItemDefinitions sold by shop_id."""
    shop = SHOP_REGISTRY.get(shop_id)
    if shop is None:
        return []

    if shop.shop_type == ShopType.ARMORY:
        cur_tier = party_armory_tier(party_avg_level)
        allowed_tiers = {cur_tier, max(1, cur_tier - 1)}
        items = [
            it
            for it in ITEM_REGISTRY.values()
            if it.shop_category == "armory" and it.tier in allowed_tiers
        ]
        items.sort(
            key=lambda it: (
                _ARMORY_TYPE_ORDER.get(it.item_type, 9),
                -it.tier,
                it.value,
                it.name,
            )
        )
        return items

    # GENERAL_SHOP or ALCHEMIST
    items = [
        it
        for it in ITEM_REGISTRY.values()
        if it.item_type == ItemType.CONSUMABLE and it.shop_category == "consumable"
    ]
    if shop.shop_type == ShopType.ALCHEMIST:
        items.sort(
            key=lambda it: (
                0 if it.apply_status else (1 if (it.heal_hp > 0 and it.heal_mp > 0) or it.cleanse_status else 2),
                it.value,
                it.name,
            )
        )
    else:
        items.sort(
            key=lambda it: (
                0 if (it.heal_hp > 0 and not it.revive and not it.apply_status and it.heal_mp == 0)
                else (1 if it.heal_mp > 0 and it.heal_hp == 0
                else (2 if it.cleanse_status or it.revive or (it.heal_hp > 0 and it.heal_mp > 0)
                else 3)),
                1 if it.target_all_allies else 0,
                it.value,
                it.name,
            )
        )
    return items


def get_sell_price(item_def: ItemDefinition) -> int:
    """Materials (junk) sell for 100% value; gear and consumables sell for 50% (min 1 G)."""
    if item_def.item_type == ItemType.MATERIAL:
        return max(1, item_def.value)
    return max(1, item_def.value // 2)


def get_sellable_inventory(party: Party) -> list[tuple[str, int, ItemDefinition, int]]:
    """Return (item_id, qty, item_def, unit_sell_price) for all sellable items in inventory."""
    rows: list[tuple[str, int, ItemDefinition, int]] = []
    for item_id, qty in party.inventory.items():
        if qty <= 0:
            continue
        it_def = ITEM_REGISTRY.get(item_id)
        if it_def is None or not it_def.sellable:
            continue
        rows.append((item_id, qty, it_def, get_sell_price(it_def)))
    rows.sort(
        key=lambda r: (
            0 if r[2].item_type == ItemType.MATERIAL else 1,
            r[2].item_type.value,
            r[2].name,
        )
    )
    return rows


def calculate_junk_summary(party: Party) -> tuple[int, int]:
    """Return (total_junk_units, total_gold) for all sellable MATERIAL items."""
    units = 0
    gold = 0
    for _item_id, qty, it_def, unit_price in get_sellable_inventory(party):
        if it_def.item_type == ItemType.MATERIAL:
            units += qty
            gold += qty * unit_price
    return units, gold


def buy_item(party: Party, item_id: str, qty: int = 1) -> ShopTransactionResult:
    """Purchase qty of item_id for party, deducting gold and adding to inventory."""
    if qty <= 0:
        return ShopTransactionResult(False, "Quantity must be at least 1.", item_id, qty, 0)
    it_def = ITEM_REGISTRY.get(item_id)
    if it_def is None:
        return ShopTransactionResult(False, "Item not found.", item_id, qty, 0)
    total_cost = it_def.value * qty
    if party.gold < total_cost:
        return ShopTransactionResult(
            False, f"Not enough gold (need {total_cost} G, have {party.gold} G).", item_id, qty, 0
        )
    party.gold -= total_cost
    party.add_item(item_id, qty)
    return ShopTransactionResult(
        True, f"Bought {qty}x {it_def.name} for {total_cost} G.", item_id, qty, -total_cost
    )


def sell_item(party: Party, item_id: str, qty: int = 1) -> ShopTransactionResult:
    """Sell qty of item_id from party inventory, granting sell value in gold."""
    if qty <= 0:
        return ShopTransactionResult(False, "Quantity must be at least 1.", item_id, qty, 0)
    it_def = ITEM_REGISTRY.get(item_id)
    if it_def is None:
        return ShopTransactionResult(False, "Item not found.", item_id, qty, 0)
    if not it_def.sellable:
        return ShopTransactionResult(False, f"{it_def.name} is a key item and cannot be sold.", item_id, qty, 0)
    owned = party.inventory.get(item_id, 0)
    if owned < qty:
        return ShopTransactionResult(False, f"Not enough {it_def.name} to sell.", item_id, qty, 0)
    unit_price = get_sell_price(it_def)
    total_gold = unit_price * qty
    party.remove_item(item_id, qty)
    party.gold += total_gold
    return ShopTransactionResult(
        True, f"Sold {qty}x {it_def.name} for {total_gold} G.", item_id, qty, total_gold
    )


def sell_all_junk(party: Party) -> SellJunkResult:
    """Sell all sellable MATERIAL items in party.inventory."""
    junk_items = [
        (item_id, qty, unit_price)
        for item_id, qty, it_def, unit_price in get_sellable_inventory(party)
        if it_def.item_type == ItemType.MATERIAL
    ]
    total_units = 0
    total_gold = 0
    for item_id, qty, unit_price in junk_items:
        if party.remove_item(item_id, qty):
            total_units += qty
            total_gold += qty * unit_price
    party.gold += total_gold
    return SellJunkResult(total_units, total_gold)
