"""Declarative item and equipment catalog."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
from typing import Final

from src.entities.actor import Stats


class ItemType(Enum):
    CONSUMABLE = auto()
    WEAPON = auto()
    ARMOR = auto()
    ACCESSORY = auto()


@dataclass(frozen=True)
class ItemDefinition:
    id: str
    name: str
    description: str
    item_type: ItemType
    value: int = 10
    stat_bonus: Stats | None = None
    heal_hp: int = 0
    heal_mp: int = 0
    cleanse_status: bool = False
    revive: bool = False


ITEM_REGISTRY: Final[dict[str, ItemDefinition]] = {
    # Consumables
    "healing_poultice": ItemDefinition(
        id="healing_poultice",
        name="Healing Poultice",
        description="Restores 60 HP to a single ally.",
        item_type=ItemType.CONSUMABLE,
        value=15,
        heal_hp=60,
    ),
    "mana_draught": ItemDefinition(
        id="mana_draught",
        name="Mana Draught",
        description="Restores 35 MP to a single ally.",
        item_type=ItemType.CONSUMABLE,
        value=25,
        heal_mp=35,
    ),
    "panacea_herbs": ItemDefinition(
        id="panacea_herbs",
        name="Panacea Herbs",
        description="Cleanses all negative status conditions.",
        item_type=ItemType.CONSUMABLE,
        value=30,
        cleanse_status=True,
    ),
    "revival_balm": ItemDefinition(
        id="revival_balm",
        name="Revival Balm",
        description="Revives a fallen ally with 40% Max HP.",
        item_type=ItemType.CONSUMABLE,
        value=80,
        revive=True,
        heal_hp=50,
    ),
    "elixir_of_dawn": ItemDefinition(
        id="elixir_of_dawn",
        name="Elixir of Dawn",
        description="Restores 100 HP, 40 MP, and cleanses negative ailments.",
        item_type=ItemType.CONSUMABLE,
        value=120,
        heal_hp=100,
        heal_mp=40,
        cleanse_status=True,
    ),
    # Weapons
    "iron_broadsword": ItemDefinition(
        id="iron_broadsword",
        name="Iron Broadsword",
        description="Standard infantry sword.",
        item_type=ItemType.WEAPON,
        value=40,
        stat_bonus=Stats(attack=8),
    ),
    "sunfire_blade": ItemDefinition(
        id="sunfire_blade",
        name="Sunfire Blade",
        description="A tempered blade glowing with solar embers.",
        item_type=ItemType.WEAPON,
        value=180,
        stat_bonus=Stats(attack=12, magic_attack=4, crit_chance=0.05),
    ),
    "sunwarden_blade": ItemDefinition(
        id="sunwarden_blade",
        name="Sunwarden Blade",
        description="Polished golden steel blade bearing the royal crest.",
        item_type=ItemType.WEAPON,
        value=150,
        stat_bonus=Stats(attack=18, defense=3, max_hp=20),
    ),
    "cedar_staff": ItemDefinition(
        id="cedar_staff",
        name="Cedar Staff",
        description="Carved botanical staff channeling nature's currents.",
        item_type=ItemType.WEAPON,
        value=35,
        stat_bonus=Stats(attack=3, magic_attack=10, max_mp=10),
    ),
    "verdant_cane": ItemDefinition(
        id="verdant_cane",
        name="Verdant Cane",
        description="Ancient briarwood cane blossoming with healing buds.",
        item_type=ItemType.WEAPON,
        value=140,
        stat_bonus=Stats(attack=5, magic_attack=20, max_mp=25),
    ),
    "hunter_longbow": ItemDefinition(
        id="hunter_longbow",
        name="Hunter's Longbow",
        description="Supple yew longbow balanced for rapid, lethal draws.",
        item_type=ItemType.WEAPON,
        value=45,
        stat_bonus=Stats(attack=7, speed=3, crit_chance=0.04),
    ),
    "twin_stiletto": ItemDefinition(
        id="twin_stiletto",
        name="Twin Stiletto",
        description="Pair of needle-thin daggers forged for rapid thrusts.",
        item_type=ItemType.WEAPON,
        value=45,
        stat_bonus=Stats(attack=11, speed=4, crit_chance=0.06),
    ),
    "shadow_fang": ItemDefinition(
        id="shadow_fang",
        name="Shadow Fang",
        description="Smuggler's curved blade dipped in midnight oil.",
        item_type=ItemType.WEAPON,
        value=160,
        stat_bonus=Stats(attack=20, speed=6, crit_chance=0.10),
    ),
    "arcane_wand": ItemDefinition(
        id="arcane_wand",
        name="Arcane Wand",
        description="Crystalline conduit for channeling raw weave mana.",
        item_type=ItemType.WEAPON,
        value=40,
        stat_bonus=Stats(magic_attack=14, max_mp=15),
    ),
    "astral_spire": ItemDefinition(
        id="astral_spire",
        name="Astral Spire",
        description="Lyceum archmage rod pulsing with celestial energy.",
        item_type=ItemType.WEAPON,
        value=175,
        stat_bonus=Stats(magic_attack=25, max_mp=30),
    ),
    # Armor
    "guard_brigandine": ItemDefinition(
        id="guard_brigandine",
        name="Guard Brigandine",
        description="Steel-reinforced leather armor worn by city guards.",
        item_type=ItemType.ARMOR,
        value=50,
        stat_bonus=Stats(defense=7, max_hp=15),
    ),
    "sunwarden_plate": ItemDefinition(
        id="sunwarden_plate",
        name="Sunwarden Plate",
        description="Gleaming heavy armor crafted in the high capital.",
        item_type=ItemType.ARMOR,
        value=180,
        stat_bonus=Stats(defense=16, magic_defense=5, max_hp=45),
    ),
    "herbalist_tunic": ItemDefinition(
        id="herbalist_tunic",
        name="Herbalist Tunic",
        description="Light linen tunic offering free mobility.",
        item_type=ItemType.ARMOR,
        value=30,
        stat_bonus=Stats(defense=4, magic_defense=6),
    ),
    "grove_vestments": ItemDefinition(
        id="grove_vestments",
        name="Grove Vestments",
        description="Enchanted druidic robes warding against elemental blights.",
        item_type=ItemType.ARMOR,
        value=135,
        stat_bonus=Stats(defense=8, magic_defense=15, max_mp=20),
    ),
    "bloomweave_vestments": ItemDefinition(
        id="bloomweave_vestments",
        name="Bloomweave Vestments",
        description="Briarwood-threaded vestments woven for Lyra, channeling verdant vitality and arcane potency.",
        item_type=ItemType.ARMOR,
        value=165,
        stat_bonus=Stats(max_hp=35, magic_attack=6, defense=5),
    ),
    "shadow_leather": ItemDefinition(
        id="shadow_leather",
        name="Shadow Leather",
        description="Muffled leather armor suited for tunnel ambushes.",
        item_type=ItemType.ARMOR,
        value=40,
        stat_bonus=Stats(defense=5, speed=3),
    ),
    "whisper_tunic": ItemDefinition(
        id="whisper_tunic",
        name="Whisper Tunic",
        description="Silent cowl allowing swift evasions.",
        item_type=ItemType.ARMOR,
        value=150,
        stat_bonus=Stats(defense=10, speed=6, crit_chance=0.04),
    ),
    "scholar_robes": ItemDefinition(
        id="scholar_robes",
        name="Scholar Robes",
        description="Silk garments woven with warding threads.",
        item_type=ItemType.ARMOR,
        value=35,
        stat_bonus=Stats(defense=3, magic_defense=10, max_mp=15),
    ),
    "weave_mantle": ItemDefinition(
        id="weave_mantle",
        name="Weave Mantle",
        description="Grand robe radiating arcane containment wards.",
        item_type=ItemType.ARMOR,
        value=165,
        stat_bonus=Stats(defense=7, magic_defense=18, max_mp=30),
    ),
    # Accessories
    "silver_ring": ItemDefinition(
        id="silver_ring",
        name="Silver Ring",
        description="A polished ring offering minor vitality.",
        item_type=ItemType.ACCESSORY,
        value=50,
        stat_bonus=Stats(max_hp=15, max_mp=10),
    ),
    "swift_pendant": ItemDefinition(
        id="swift_pendant",
        name="Swift Pendant",
        description="Light feather talisman boosting turn speed.",
        item_type=ItemType.ACCESSORY,
        value=75,
        stat_bonus=Stats(speed=5),
    ),
    # Rachel (Orchid Witch) Equipment
    "orchid_wand": ItemDefinition(
        id="orchid_wand",
        name="Orchid Wand",
        description="Ebony wand crowned with a preserved violet orchid that channels witchfire.",
        item_type=ItemType.WEAPON,
        value=45,
        stat_bonus=Stats(magic_attack=14, max_mp=15, speed=1),
    ),
    "amethyst_scepter": ItemDefinition(
        id="amethyst_scepter",
        name="Amethyst Scepter",
        description="Gilded scepter ablaze with a perpetual purple witchfire flame.",
        item_type=ItemType.WEAPON,
        value=175,
        stat_bonus=Stats(magic_attack=24, max_mp=30, crit_chance=0.05),
    ),
    "witchfire_shawl": ItemDefinition(
        id="witchfire_shawl",
        name="Witchfire Shawl",
        description="Plum silk gown trimmed with gold filigree and orchid embroidery.",
        item_type=ItemType.ARMOR,
        value=45,
        stat_bonus=Stats(defense=4, magic_defense=10, max_mp=15),
    ),
    "orchid_hairpin": ItemDefinition(
        id="orchid_hairpin",
        name="Orchid Hairpin",
        description="Golden floral hairpin pulsing with amethyst mana.",
        item_type=ItemType.ACCESSORY,
        value=90,
        stat_bonus=Stats(magic_attack=6, max_mp=15, speed=2),
    ),
    # Sister Valora (Cleric) & Act I Progression Equipment
    "sunlit_censer": ItemDefinition(
        id="sunlit_censer",
        name="Sunlit Censer",
        description="Consecrated brass censer radiating restorative dawn warmth.",
        item_type=ItemType.WEAPON,
        value=120,
        stat_bonus=Stats(magic_attack=16, magic_defense=5, max_mp=20),
    ),
    "priory_vestments": ItemDefinition(
        id="priory_vestments",
        name="Priory Vestments",
        description="White-and-gold priestly robes woven by the faithful of the Broken Light.",
        item_type=ItemType.ARMOR,
        value=125,
        stat_bonus=Stats(defense=8, magic_defense=14, max_hp=25),
    ),
    "vanguard_bastion_armor": ItemDefinition(
        id="vanguard_bastion_armor",
        name="Vanguard Bastion Armor",
        description="Tempered frontier plate awarded for breaking the Amberfell Pass blockade.",
        item_type=ItemType.ARMOR,
        value=210,
        stat_bonus=Stats(defense=12, magic_defense=6, max_hp=35),
    ),
    # Act II Progression Rewards & Key Items
    "astral_sap_sample": ItemDefinition(
        id="astral_sap_sample",
        name="Astral Sap Sample",
        description="A sealed vial of violet sap harvested from Greywood's Seeding Spire for Lyceum analysis.",
        item_type=ItemType.ACCESSORY,
        value=50,
        stat_bonus=Stats(magic_attack=4, max_mp=15),
    ),
    "greywood_longbow": ItemDefinition(
        id="greywood_longbow",
        name="Greywood Longbow",
        description="Seasoned ashwood bow balanced for swift precision shots in dense mire.",
        item_type=ItemType.WEAPON,
        value=240,
        stat_bonus=Stats(attack=18, speed=5, crit_chance=0.08),
    ),
    "astral_weave_mantle": ItemDefinition(
        id="astral_weave_mantle",
        name="Astral Weave Mantle",
        description="Archmage-grade Lyceum mantle warded against etheric interference.",
        item_type=ItemType.ARMOR,
        value=280,
        stat_bonus=Stats(defense=10, magic_defense=22, max_mp=40),
    ),
    "dawnbreaker_edge": ItemDefinition(
        id="dawnbreaker_edge",
        name="Dawnbreaker Edge",
        description="Radiant blade tempered at the Eastern Wellspring to cleave Astral Void heralds.",
        item_type=ItemType.WEAPON,
        value=360,
        stat_bonus=Stats(attack=26, magic_attack=10, crit_chance=0.07),
    ),
    # Act III Key Items & Progression Equipment
    "solar_vigil_tome": ItemDefinition(
        id="solar_vigil_tome",
        name="Tome of Solar Vigil",
        description="Ancient Sunwarden ritual tome capable of burning away Astral Void illusions.",
        item_type=ItemType.ACCESSORY,
        value=100,
        stat_bonus=Stats(magic_attack=8, magic_defense=8, max_mp=20),
    ),
    "maid_testament_letter": ItemDefinition(
        id="maid_testament_letter",
        name="Maid's Testament Letter",
        description="A tear-stained letter confirming Rowan as the late King's firstborn son.",
        item_type=ItemType.ACCESSORY,
        value=10,
        stat_bonus=Stats(max_hp=10),
    ),
    "royal_signet_ring": ItemDefinition(
        id="royal_signet_ring",
        name="Royal Signet Ring",
        description="Gold signet bearing the late King's personal Sunwarden crest.",
        item_type=ItemType.ACCESSORY,
        value=400,
        stat_bonus=Stats(attack=8, defense=8, magic_defense=8, max_hp=30),
    ),
    "sanctified_mace": ItemDefinition(
        id="sanctified_mace",
        name="Sanctified Dawn Mace",
        description="Consecrated priory mace glowing with restorative solar prayer.",
        item_type=ItemType.WEAPON,
        value=320,
        stat_bonus=Stats(attack=10, magic_attack=26, magic_defense=10, max_mp=35),
    ),
    "sunwarden_royal_plate": ItemDefinition(
        id="sunwarden_royal_plate",
        name="Sunwarden Royal Plate",
        description="Ceremonial vanguard armor worthy of the Crown's true heir.",
        item_type=ItemType.ARMOR,
        value=450,
        stat_bonus=Stats(defense=22, magic_defense=12, max_hp=70),
    ),
    # Act IV Key Items & Progression Equipment
    "royal_succession_decree": ItemDefinition(
        id="royal_succession_decree",
        name="Royal Succession Decree",
        description="Signed royal parchment naming Rowan firstborn heir to the throne of Aethelgard.",
        item_type=ItemType.ACCESSORY,
        value=50,
        stat_bonus=Stats(attack=5, defense=5, max_hp=25),
    ),
    "astral_regicide_proof": ItemDefinition(
        id="astral_regicide_proof",
        name="Astral Regicide Proof",
        description="Crystallized Astral Void venom recovered from the late King's shroud.",
        item_type=ItemType.ACCESSORY,
        value=50,
        stat_bonus=Stats(magic_defense=10, max_mp=20),
    ),
    "whispering_bow": ItemDefinition(
        id="whispering_bow",
        name="Whispering Yew Bow",
        description="Silent composite longbow tuned for precision strikes beneath the capital walls.",
        item_type=ItemType.WEAPON,
        value=480,
        stat_bonus=Stats(attack=28, speed=7, crit_chance=0.12),
    ),
    "kingsguard_aegis": ItemDefinition(
        id="kingsguard_aegis",
        name="Kingsguard Aegis Seal",
        description="Ancient crest of the loyal Kingsguard granting stout resilience.",
        item_type=ItemType.ACCESSORY,
        value=520,
        stat_bonus=Stats(defense=14, magic_defense=14, max_hp=60),
    ),
    "sovereign_sunblade": ItemDefinition(
        id="sovereign_sunblade",
        name="Sovereign Sunblade",
        description="Heirloom greatsword of Aethelgard's royal lineage blazing with dawn fire.",
        item_type=ItemType.WEAPON,
        value=680,
        stat_bonus=Stats(attack=36, magic_attack=14, crit_chance=0.10),
    ),
    # Act V Progression Reward
    "crown_ward_circlet": ItemDefinition(
        id="crown_ward_circlet",
        name="Crown Ward Circlet",
        description="Solar circlet forged for the Sunwarden Sanctum, shielding against Astral Void hexes.",
        item_type=ItemType.ACCESSORY,
        value=750,
        stat_bonus=Stats(attack=10, magic_attack=14, defense=12, magic_defense=18, max_hp=75, max_mp=45),
    ),
    # Wave 2 Companion Starting Equipment
    "greataxe": ItemDefinition(
        id="greataxe",
        name="Deepforge Greataxe",
        description="Heavy two-handed miner's battleaxe balanced for crushing blows.",
        item_type=ItemType.WEAPON,
        value=60,
        stat_bonus=Stats(attack=14, crit_chance=0.04),
    ),
    "miner_harness": ItemDefinition(
        id="miner_harness",
        name="Ironclad Miner Harness",
        description="Reinforced leather and iron plate harness worn in the deep veins.",
        item_type=ItemType.ARMOR,
        value=55,
        stat_bonus=Stats(defense=9, max_hp=35),
    ),
    "recurve_bow": ItemDefinition(
        id="recurve_bow",
        name="Steppe Recurve Bow",
        description="Laminated horn-and-ash bow favored by swift steppe minstrels.",
        item_type=ItemType.WEAPON,
        value=60,
        stat_bonus=Stats(attack=10, speed=4, crit_chance=0.06),
    ),
    "silk_gambeson": ItemDefinition(
        id="silk_gambeson",
        name="Minstrel's Silk Gambeson",
        description="Quilted traveling coat woven with warded silk threads.",
        item_type=ItemType.ARMOR,
        value=55,
        stat_bonus=Stats(defense=6, magic_defense=8, speed=3),
    ),
    "crystal_blunderbuss": ItemDefinition(
        id="crystal_blunderbuss",
        name="Crystal Blunderbuss",
        description="Brass-barreled ley-crystal scattergun engineered for blight defense.",
        item_type=ItemType.WEAPON,
        value=65,
        stat_bonus=Stats(attack=11, magic_attack=9),
    ),
    "tinkerer_coat": ItemDefinition(
        id="tinkerer_coat",
        name="Artificer's Tinkerer Coat",
        description="Insulated leather workshop coat lined with brass capacitor pockets.",
        item_type=ItemType.ARMOR,
        value=60,
        stat_bonus=Stats(defense=7, magic_defense=7, max_mp=15),
    ),
}

from src.data.story.sidequests_wave2_data import SIDEQUEST_W2_ITEMS  # noqa: E402
from src.data.story.sidequests_world_data import SIDEQUEST_WORLD_ITEMS  # noqa: E402

ITEM_REGISTRY.update(SIDEQUEST_W2_ITEMS)
ITEM_REGISTRY.update(SIDEQUEST_WORLD_ITEMS)
