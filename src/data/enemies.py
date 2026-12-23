"""Enemy templates and encounter generator catalogs."""

from __future__ import annotations

import random
from typing import Final

from src.data.story.act1_data import ACT1_ENEMIES
from src.data.story.act2_data import ACT2_ENEMIES
from src.data.story.act3_data import ACT3_ENEMIES
from src.data.story.act4_data import ACT4_ENEMIES
from src.data.story.act5_data import ACT5_ENEMIES
from src.data.story.sidequests_wave2_data import SIDEQUEST_W2_ENEMIES
from src.data.story.sidequests_world_data import SIDEQUEST_WORLD_ENEMIES
from src.entities.actor import Stats
from src.entities.enemy import Enemy, EnemyTier, EnemyTribe

ASTRAL_VOID_MINION_POOL: Final[tuple[str, ...]] = (
    "stareater_wisp",
    "comet_stalker",
    "void_mirror",
)

ENEMY_TRIBE_MAP: Final[dict[str, EnemyTribe]] = {
    # ASTRAL_VOID
    "stareater_wisp": EnemyTribe.ASTRAL_VOID,
    "comet_stalker": EnemyTribe.ASTRAL_VOID,
    "void_mirror": EnemyTribe.ASTRAL_VOID,
    "celestial_hermit": EnemyTribe.ASTRAL_VOID,
    "rift_warden": EnemyTribe.ASTRAL_VOID,
    "null_singularity": EnemyTribe.ASTRAL_VOID,
    "vaelor_astral_regent": EnemyTribe.ASTRAL_VOID,
    "devouring_constellation": EnemyTribe.ASTRAL_VOID,
    "echo_of_the_first_star": EnemyTribe.ASTRAL_VOID,
    "ashen_overseer": EnemyTribe.ASTRAL_VOID,
    # HUMAN
    "council_halberdier": EnemyTribe.HUMAN,
    "council_crossbowman": EnemyTribe.HUMAN,
    "council_captain_varrick": EnemyTribe.HUMAN,
    "penitent_zealot": EnemyTribe.HUMAN,
    "inquisitor_solarius": EnemyTribe.HUMAN,
    "high_inquisitor_malcor": EnemyTribe.HUMAN,
    "high_prelate_aldric": EnemyTribe.HUMAN,
    "retching_alchemist": EnemyTribe.HUMAN,
    "hemomancer_acolyte": EnemyTribe.HUMAN,
    "sanguine_thrall": EnemyTribe.HUMAN,
    "baroness_vespera": EnemyTribe.HUMAN,
    "flayed_duelist": EnemyTribe.HUMAN,
    "corrupt_geomancer_elite": EnemyTribe.HUMAN,
    "tide_gravekeeper": EnemyTribe.HUMAN,
    # CONSTRUCT
    "possessed_grimoire": EnemyTribe.CONSTRUCT,
    "clockwork_flayer": EnemyTribe.CONSTRUCT,
    "inquisitor_automaton": EnemyTribe.CONSTRUCT,
    "candelabra_fiend": EnemyTribe.CONSTRUCT,
    "belltower_gargoyle": EnemyTribe.CONSTRUCT,
    "crimson_gargoyle": EnemyTribe.CONSTRUCT,
    "slag_homunculus": EnemyTribe.CONSTRUCT,
    "furnace_warden": EnemyTribe.CONSTRUCT,
    "ironforge_tyrant": EnemyTribe.CONSTRUCT,
    "molten_sovereign": EnemyTribe.CONSTRUCT,
    "brass_tyrant_mk4": EnemyTribe.CONSTRUCT,
    "obsidian_reliquary_warden": EnemyTribe.CONSTRUCT,
    # BEAST
    "bramble_hound": EnemyTribe.BEAST,
    "crystal_viper": EnemyTribe.BEAST,
    "cathedral_imp": EnemyTribe.BEAST,
    "cinder_sprite": EnemyTribe.BEAST,
    "blightmane_alpha": EnemyTribe.BEAST,
    "abyssal_cistern_maw": EnemyTribe.BEAST,
    # BLIGHT
    "thornvein_creeper": EnemyTribe.BLIGHT,
    "spore_pod": EnemyTribe.BLIGHT,
    "corrupted_treant": EnemyTribe.BLIGHT,
    "mandragora_matron": EnemyTribe.BLIGHT,
    "malignant_belladonna": EnemyTribe.BLIGHT,
    "root_crawler": EnemyTribe.BLIGHT,
    "root_goliath": EnemyTribe.BLIGHT,
    "corrupt_bloom": EnemyTribe.BLIGHT,
    "root_wraith": EnemyTribe.BLIGHT,
    "shadow_fungus": EnemyTribe.BLIGHT,
    "root_guardian_elite": EnemyTribe.BLIGHT,
    "rotting_woodwose": EnemyTribe.BLIGHT,
    "verdant_abomination": EnemyTribe.BLIGHT,
    "mire_ghoul": EnemyTribe.BLIGHT,
    "leech_husk": EnemyTribe.BLIGHT,
    "chorus_of_damned": EnemyTribe.BLIGHT,
    "drowned_skulls": EnemyTribe.BLIGHT,
    "drowned_patriarch": EnemyTribe.BLIGHT,
    "crypt_lurker": EnemyTribe.BLIGHT,
    "amalgam_of_veins": EnemyTribe.BLIGHT,
    "scylla_bone_weaver": EnemyTribe.BLIGHT,
    "carrion_behemoth": EnemyTribe.BLIGHT,
    "blood_god_avatar": EnemyTribe.BLIGHT,
}


def get_enemy_tribe(template_id: str) -> EnemyTribe:
    return ENEMY_TRIBE_MAP.get(template_id, EnemyTribe.BLIGHT)

ENEMY_TEMPLATES: Final[dict[str, dict]] = {
    "thornvein_creeper": {
        "name": "Thornvein Creeper",
        "tier": EnemyTier.MINION,
        "level": 1,
        "max_hp": 45,
        "stats": Stats(
            max_hp=45,
            max_mp=20,
            attack=11,
            defense=7,
            magic_attack=8,
            magic_defense=8,
            speed=9,
            crit_chance=0.04,
        ),
        "weaknesses": ["FIRE"],
        "resistances": ["EARTH"],
        "abilities": ["basic_attack", "briar_thorn"],
        "exp_reward": 25,
        "gold_reward": 12,
        "loot_drops": [("healing_poultice", 0.40), ("ancient_bark", 0.35)],
        "growth_per_level": Stats(max_hp=9, max_mp=2, attack=2, defense=1, magic_attack=2, magic_defense=1, speed=1, crit_chance=0.002),
    },
    "bramble_hound": {
        "name": "Bramble Hound",
        "tier": EnemyTier.MINION,
        "level": 1,
        "max_hp": 55,
        "stats": Stats(
            max_hp=55,
            max_mp=15,
            attack=13,
            defense=8,
            magic_attack=5,
            magic_defense=6,
            speed=13,
            crit_chance=0.08,
        ),
        "weaknesses": ["FIRE", "FROST"],
        "resistances": ["PHYSICAL"],
        "abilities": ["basic_attack", "twin_daggers"],
        "exp_reward": 30,
        "gold_reward": 18,
        "loot_drops": [("healing_poultice", 0.35), ("beast_fang", 0.60)],
        "growth_per_level": Stats(max_hp=10, max_mp=2, attack=2, defense=1, magic_attack=1, magic_defense=1, speed=2, crit_chance=0.004),
    },
    "spore_pod": {
        "name": "Corrupted Spore Pod",
        "tier": EnemyTier.MINION,
        "level": 1,
        "max_hp": 40,
        "stats": Stats(
            max_hp=40,
            max_mp=30,
            attack=8,
            defense=6,
            magic_attack=12,
            magic_defense=10,
            speed=8,
            crit_chance=0.05,
        ),
        "weaknesses": ["FIRE"],
        "resistances": ["EARTH", "FROST"],
        "abilities": ["basic_attack", "smoke_screen"],
        "exp_reward": 28,
        "gold_reward": 15,
        "loot_drops": [("mana_draught", 0.45), ("blighted_spore_sac", 0.55)],
        "growth_per_level": Stats(max_hp=8, max_mp=4, attack=1, defense=1, magic_attack=2, magic_defense=2, speed=1, crit_chance=0.002),
    },
    "corrupted_treant": {
        "name": "Corrupted Treant",
        "tier": EnemyTier.ELITE,
        "level": 2,
        "max_hp": 160,
        "stats": Stats(
            max_hp=160,
            max_mp=40,
            attack=16,
            defense=14,
            magic_attack=10,
            magic_defense=12,
            speed=7,
            crit_chance=0.06,
        ),
        "weaknesses": ["FIRE"],
        "resistances": ["EARTH", "PHYSICAL"],
        "abilities": ["shield_slam", "briar_thorn"],
        "exp_reward": 90,
        "gold_reward": 55,
        "loot_drops": [("healing_poultice", 1.0), ("ancient_bark", 0.80)],
        "growth_per_level": Stats(max_hp=26, max_mp=5, attack=3, defense=2, magic_attack=2, magic_defense=2, speed=1, crit_chance=0.003),
    },
    "mandragora_matron": {
        "name": "Mandragora Matron",
        "tier": EnemyTier.ELITE,
        "level": 2,
        "max_hp": 120,
        "stats": Stats(
            max_hp=120,
            max_mp=40,
            attack=18,
            defense=12,
            magic_attack=10,
            magic_defense=12,
            speed=8,
            crit_chance=0.06,
        ),
        "weaknesses": ["FIRE"],
        "resistances": ["EARTH", "PHYSICAL"],
        "abilities": ["shield_slam", "briar_thorn"],
        "exp_reward": 90,
        "gold_reward": 55,
        "loot_drops": [("healing_poultice", 1.0), ("ancient_bark", 0.80)],
        "growth_per_level": Stats(max_hp=22, max_mp=5, attack=3, defense=2, magic_attack=2, magic_defense=2, speed=1, crit_chance=0.003),
    },
    "malignant_belladonna": {
        "name": "Malignant Belladonna",
        "description": (
            "A colossal nightshade horror warped by the Root Blight in Briarwood Verge. "
            "Its fanged floral maw breathes intoxicating violet miasma while barbed vines "
            "lash any Sunwarden foolish enough to tread near its briar-choked grove."
        ),
        "tier": EnemyTier.ELITE,
        "level": 3,
        "max_hp": 145,
        "stats": Stats(
            max_hp=145,
            max_mp=65,
            attack=14,
            defense=11,
            magic_attack=20,
            magic_defense=15,
            speed=12,
            crit_chance=0.07,
        ),
        "weaknesses": ["FIRE", "HOLY"],
        "resistances": ["EARTH", "DARK"],
        "abilities": ["nightshade_miasma", "venomous_lash", "withering_pollen", "basic_attack"],
        "exp_reward": 95,
        "gold_reward": 65,
        "loot_drops": [("panacea_herbs", 0.75), ("mana_draught", 0.50)],
        "growth_per_level": Stats(max_hp=20, max_mp=6, attack=2, defense=2, magic_attack=3, magic_defense=2, speed=1, crit_chance=0.004),
    },
    "root_crawler": {
        "name": "Root Crawler",
        "tier": EnemyTier.MINION,
        "level": 5,
        "max_hp": 75,
        "stats": Stats(
            max_hp=75,
            max_mp=25,
            attack=22,
            defense=12,
            magic_attack=10,
            magic_defense=10,
            speed=14,
            crit_chance=0.08,
        ),
        "weaknesses": ["FIRE", "HOLY"],
        "resistances": ["EARTH"],
        "abilities": ["basic_attack", "briar_thorn"],
        "exp_reward": 55,
        "gold_reward": 40,
        "loot_drops": [("healing_poultice", 0.50), ("beast_fang", 0.45)],
        "growth_per_level": Stats(max_hp=12, max_mp=3, attack=3, defense=2, magic_attack=2, magic_defense=1, speed=2, crit_chance=0.003),
    },
    "root_goliath": {
        "name": "Root Goliath",
        "tier": EnemyTier.BOSS,
        "level": 6,
        "max_hp": 450,
        "stats": Stats(
            max_hp=450,
            max_mp=100,
            attack=34,
            defense=22,
            magic_attack=18,
            magic_defense=16,
            speed=12,
            crit_chance=0.08,
        ),
        "weaknesses": ["FIRE", "HOLY"],
        "resistances": ["EARTH", "PHYSICAL"],
        "abilities": ["root_slam", "spore_burst", "basic_attack"],
        "exp_reward": 180,
        "gold_reward": 220,
        "loot_drops": [("sunfire_blade", 1.0)],
        "growth_per_level": Stats(max_hp=45, max_mp=10, attack=4, defense=3, magic_attack=2, magic_defense=2, speed=1, crit_chance=0.004),
    },
    "corrupt_bloom": {
        "name": "Corrupt Bloom",
        "tier": EnemyTier.MINION,
        "level": 5,
        "max_hp": 72,
        "stats": Stats(
            max_hp=72,
            max_mp=35,
            attack=18,
            defense=11,
            magic_attack=20,
            magic_defense=14,
            speed=12,
            crit_chance=0.06,
        ),
        "weaknesses": ["FIRE", "HOLY"],
        "resistances": ["EARTH", "DARK"],
        "abilities": ["briar_thorn", "spore_burst", "basic_attack"],
        "exp_reward": 52,
        "gold_reward": 38,
        "loot_drops": [("healing_poultice", 0.45)],
        "growth_per_level": Stats(max_hp=12, max_mp=4, attack=2, defense=2, magic_attack=3, magic_defense=2, speed=1, crit_chance=0.003),
    },
    "crystal_viper": {
        "name": "Crystal Viper",
        "tier": EnemyTier.MINION,
        "level": 5,
        "max_hp": 68,
        "stats": Stats(
            max_hp=68,
            max_mp=30,
            attack=24,
            defense=10,
            magic_attack=12,
            magic_defense=11,
            speed=18,
            crit_chance=0.12,
        ),
        "weaknesses": ["FIRE", "EARTH"],
        "resistances": ["FROST", "DARK"],
        "abilities": ["venom_blade", "briar_thorn", "basic_attack"],
        "exp_reward": 58,
        "gold_reward": 42,
        "loot_drops": [("healing_poultice", 0.40)],
        "growth_per_level": Stats(max_hp=11, max_mp=3, attack=3, defense=1, magic_attack=2, magic_defense=1, speed=2, crit_chance=0.004),
    },
    "root_wraith": {
        "name": "Root Wraith",
        "tier": EnemyTier.MINION,
        "level": 5,
        "max_hp": 65,
        "stats": Stats(
            max_hp=65,
            max_mp=60,
            attack=14,
            defense=9,
            magic_attack=25,
            magic_defense=16,
            speed=16,
            crit_chance=0.08,
        ),
        "weaknesses": ["HOLY", "FIRE"],
        "resistances": ["DARK", "PHYSICAL"],
        "abilities": ["petal_hex", "wisteria_blaze", "basic_attack"],
        "exp_reward": 60,
        "gold_reward": 45,
        "loot_drops": [("healing_poultice", 0.45)],
        "growth_per_level": Stats(max_hp=10, max_mp=6, attack=2, defense=1, magic_attack=3, magic_defense=2, speed=2, crit_chance=0.003),
    },
    "shadow_fungus": {
        "name": "Shadow Fungus",
        "tier": EnemyTier.MINION,
        "level": 5,
        "max_hp": 82,
        "stats": Stats(
            max_hp=82,
            max_mp=35,
            attack=17,
            defense=14,
            magic_attack=18,
            magic_defense=15,
            speed=10,
            crit_chance=0.05,
        ),
        "weaknesses": ["FIRE", "HOLY"],
        "resistances": ["EARTH", "DARK"],
        "abilities": ["spore_burst", "smoke_screen", "basic_attack"],
        "exp_reward": 56,
        "gold_reward": 40,
        "loot_drops": [("healing_poultice", 0.50), ("blighted_spore_sac", 0.50)],
        "growth_per_level": Stats(max_hp=13, max_mp=4, attack=2, defense=2, magic_attack=2, magic_defense=2, speed=1, crit_chance=0.003),
    },
    "corrupt_geomancer_elite": {
        "name": "Corrupt Geomancer",
        "tier": EnemyTier.ELITE,
        "level": 6,
        "max_hp": 175,
        "stats": Stats(
            max_hp=175,
            max_mp=90,
            attack=20,
            defense=15,
            magic_attack=28,
            magic_defense=20,
            speed=13,
            crit_chance=0.08,
        ),
        "weaknesses": ["HOLY", "FROST"],
        "resistances": ["EARTH", "DARK"],
        "abilities": ["root_slam", "petal_hex", "spore_burst"],
        "exp_reward": 115,
        "gold_reward": 85,
        "loot_drops": [("mana_draught", 1.0), ("elixir_of_dawn", 0.35)],
        "growth_per_level": Stats(max_hp=26, max_mp=8, attack=2, defense=2, magic_attack=4, magic_defense=3, speed=1, crit_chance=0.004),
    },
    "root_guardian_elite": {
        "name": "Root Guardian",
        "tier": EnemyTier.ELITE,
        "level": 6,
        "max_hp": 210,
        "stats": Stats(
            max_hp=210,
            max_mp=50,
            attack=28,
            defense=20,
            magic_attack=14,
            magic_defense=16,
            speed=11,
            crit_chance=0.07,
        ),
        "weaknesses": ["FIRE", "HOLY"],
        "resistances": ["PHYSICAL", "EARTH"],
        "abilities": ["root_slam", "shield_slam", "basic_attack"],
        "exp_reward": 120,
        "gold_reward": 90,
        "loot_drops": [("healing_poultice", 1.0), ("panacea_herbs", 0.65)],
        "growth_per_level": Stats(max_hp=30, max_mp=5, attack=3, defense=3, magic_attack=2, magic_defense=2, speed=1, crit_chance=0.003),
    },
    **ACT1_ENEMIES,
    **ACT2_ENEMIES,
    **ACT3_ENEMIES,
    **ACT4_ENEMIES,
    **ACT5_ENEMIES,
    **SIDEQUEST_W2_ENEMIES,
    **SIDEQUEST_WORLD_ENEMIES,
}


MAP_LEVEL_BANDS: Final[dict[str, tuple[int, int]]] = {
    "briarwood_verge": (1, 4),
    "rooted_hollows": (4, 8),
    "amberfell_pass_south": (6, 10),
    "greywood_mire_west": (8, 11),
    "greywood_spore_hollow": (9, 12),
    "lyceum_sealed_wing": (10, 13),
    "lyceum_observatory_vault": (11, 13),
    "whitebridge_hamlet": (11, 14),
    "wellspring_sanctum_entry": (12, 15),
    "wellspring_catacombs": (12, 15),
    "east_wellspring_altar": (13, 15),
    "priory_catacombs_upper": (14, 17),
    "priory_reliquary_sanctum": (15, 17),
    "broken_light_priory_siege": (16, 18),
    "highwatch_base_stair": (17, 19),
    "highwatch_nave": (17, 20),
    "highwatch_spire_summit": (18, 20),
    "capital_aqueducts_west": (19, 22),
    "capital_aqueducts_cistern": (19, 22),
    "royal_crypts_hall": (20, 23),
    "royal_crypts_ossuary": (20, 23),
    "royal_crypts_king_tomb": (21, 24),
    "veil_tower_interior": (21, 24),
    "veil_tower_chamber": (22, 24),
    "capital_avenue_blighted": (23, 26),
    "palace_outer_courtyard": (23, 26),
    "palace_grand_gallery": (24, 27),
    "palace_sunwarden_sanctum": (24, 27),
    "sanctum_threshold_arena": (25, 27),
    "void_nexus_approach": (25, 28),
    "void_nexus_core_gate": (26, 28),
    "smuggler_tunnels_pass": (5, 7),
    "deepforge_mines_entry": (8, 10),
    "deepforge_molten_heart": (9, 11),
    "thaddeus_workshop_ruins": (11, 13),
    "highroad_waystation_inn": (14, 16),
    "sunken_observatory_entry": (27, 29),
    "sunken_observatory_sanctum": (28, 30),
    "primal_wellspring_throne": (27, 28),
}


def compute_scaled_level(
    party_avg_level: float | None,
    min_level: int,
    max_level: int,
    rng: random.Random | None = None,
) -> int:
    """Compute an encounter enemy level near party_avg_level clamped to the zone band."""
    if party_avg_level is None:
        return min_level
    offset = (rng or random).choice([-1, 0, 0, 1])
    return max(min_level, min(max_level, round(party_avg_level) + offset))


def scaled_boss_level(base_level: int, party_avg_level: float | None) -> int:
    """Scale a scripted boss/elite within [base_level, base_level + 2]."""
    if party_avg_level is None:
        return base_level
    return max(base_level, min(base_level + 2, round(party_avg_level)))


def create_enemy(
    template_id: str,
    instance_id: str | None = None,
    level: int | None = None,
    ng_plus_cycle: int = 0,
) -> Enemy:
    """Create an enemy instance from template, optionally scaled to target level."""
    if template_id not in ENEMY_TEMPLATES:
        raise ValueError(f"Unknown enemy template: '{template_id}'")

    tmpl = ENEMY_TEMPLATES[template_id]
    uid = instance_id or f"{template_id}_{random.randint(100, 999)}"
    base_stats: Stats = tmpl["stats"]
    base_level: int = tmpl["level"]
    target_level = max(1, int(level)) if level is not None else base_level
    delta = target_level - base_level
    growth: Stats = tmpl.get("growth_per_level", Stats())

    if delta != 0:
        scaled_stats = Stats(
            max_hp=max(10, base_stats.max_hp + growth.max_hp * delta),
            max_mp=max(0, base_stats.max_mp + growth.max_mp * delta),
            attack=max(1, base_stats.attack + growth.attack * delta),
            defense=max(1, base_stats.defense + growth.defense * delta),
            magic_attack=max(1, base_stats.magic_attack + growth.magic_attack * delta),
            magic_defense=max(1, base_stats.magic_defense + growth.magic_defense * delta),
            speed=max(1, base_stats.speed + growth.speed * delta),
            crit_chance=max(0.0, min(0.5, base_stats.crit_chance + growth.crit_chance * delta)),
        )
        reward_mult = max(0.5, 1.0 + 0.15 * delta)
        exp_reward = max(1, round(tmpl["exp_reward"] * reward_mult))
        gold_reward = max(1, round(tmpl["gold_reward"] * reward_mult))
    else:
        scaled_stats = Stats(
            max_hp=base_stats.max_hp,
            max_mp=base_stats.max_mp,
            attack=base_stats.attack,
            defense=base_stats.defense,
            magic_attack=base_stats.magic_attack,
            magic_defense=base_stats.magic_defense,
            speed=base_stats.speed,
            crit_chance=base_stats.crit_chance,
        )
        exp_reward = tmpl["exp_reward"]
        gold_reward = tmpl["gold_reward"]

    if ng_plus_cycle > 0:
        mult = 1.25 ** min(3, ng_plus_cycle)
        scaled_stats = Stats(
            max_hp=int(round(scaled_stats.max_hp * mult)),
            max_mp=scaled_stats.max_mp,
            attack=int(round(scaled_stats.attack * mult)),
            defense=int(round(scaled_stats.defense * mult)),
            magic_attack=int(round(scaled_stats.magic_attack * mult)),
            magic_defense=int(round(scaled_stats.magic_defense * mult)),
            speed=scaled_stats.speed,
            crit_chance=scaled_stats.crit_chance,
        )

    return Enemy(
        id=uid,
        name=tmpl["name"],
        tier=tmpl["tier"],
        level=target_level,
        current_hp=scaled_stats.max_hp,
        stats=scaled_stats,
        weaknesses=list(tmpl["weaknesses"]),
        resistances=list(tmpl["resistances"]),
        abilities=list(tmpl["abilities"]),
        exp_reward=exp_reward,
        gold_reward=gold_reward,
        loot_drops=list(tmpl["loot_drops"]),
        sprite_id=template_id,
        description=tmpl.get("description", ""),
        tribe=get_enemy_tribe(template_id),
    )


def generate_encounter_for_map(
    map_id: str,
    is_elite: bool = False,
    party_avg_level: float | None = None,
    rng: random.Random | None = None,
    elite_template_id: str | None = None,
    astral_resonance_active: bool = False,
    ng_plus_cycle: int = 0,
) -> list[Enemy]:
    """Generate enemy troop suitable for the specified map, scaled within zone level bands."""
    gen = rng or random
    if is_elite:
        elite_id = elite_template_id if elite_template_id in ENEMY_TEMPLATES else "corrupted_treant"
        uid = "treant_boss" if elite_id == "corrupted_treant" else f"{elite_id}_1"
        base_lvl = ENEMY_TEMPLATES[elite_id]["level"]
        return [create_enemy(elite_id, uid, level=scaled_boss_level(base_lvl, party_avg_level))]

    min_lvl, max_lvl = MAP_LEVEL_BANDS.get(map_id, (1, 4))

    if map_id == "briarwood_verge":
        candidates = ["thornvein_creeper", "bramble_hound", "spore_pod", "malignant_belladonna"]
        weights = [4, 4, 4, 1]
    elif map_id == "rooted_hollows":
        candidates = [
            "root_crawler",
            "corrupt_bloom",
            "crystal_viper",
            "root_wraith",
            "shadow_fungus",
            "corrupt_geomancer_elite",
            "root_guardian_elite",
        ]
        weights = [4, 4, 4, 4, 4, 1, 1]
    elif map_id == "amberfell_pass_south":
        candidates = [
            "rotting_woodwose",
            "council_halberdier",
            "council_crossbowman",
            "root_guardian_elite",
        ]
        weights = [4, 4, 4, 1]
    elif map_id in ("greywood_mire_west", "greywood_spore_hollow"):
        candidates = ["mire_ghoul", "leech_husk", "rotting_woodwose", "corrupt_geomancer_elite"]
        weights = [4, 4, 3, 1]
    elif map_id in ("lyceum_sealed_wing", "lyceum_observatory_vault"):
        candidates = ["possessed_grimoire", "cinder_sprite", "clockwork_flayer"]
        weights = [4, 4, 3]
    elif map_id == "whitebridge_hamlet":
        candidates = ["penitent_zealot", "candelabra_fiend", "council_halberdier"]
        weights = [4, 4, 3]
    elif map_id in ("wellspring_sanctum_entry", "wellspring_catacombs", "east_wellspring_altar"):
        candidates = ["stareater_wisp", "comet_stalker", "void_mirror", "celestial_hermit"]
        weights = [4, 4, 4, 1]
    elif map_id in ("priory_catacombs_upper", "priory_reliquary_sanctum"):
        candidates = ["cathedral_imp", "candelabra_fiend", "belltower_gargoyle"]
        weights = [4, 4, 3]
    elif map_id == "broken_light_priory_siege":
        candidates = ["penitent_zealot", "council_halberdier", "chorus_of_damned"]
        weights = [4, 3, 4]
    elif map_id in ("highwatch_base_stair", "highwatch_nave", "highwatch_spire_summit"):
        candidates = ["chorus_of_damned", "void_mirror", "comet_stalker", "celestial_hermit"]
        weights = [4, 4, 3, 1]
    elif map_id in ("capital_aqueducts_west", "capital_aqueducts_cistern"):
        candidates = ["drowned_skulls", "tide_gravekeeper", "retching_alchemist"]
        weights = [4, 4, 3]
    elif map_id in ("royal_crypts_hall", "royal_crypts_ossuary", "royal_crypts_king_tomb"):
        candidates = ["crypt_lurker", "amalgam_of_veins", "scylla_bone_weaver"]
        weights = [4, 4, 1]
    elif map_id in ("veil_tower_interior", "veil_tower_chamber"):
        candidates = ["void_mirror", "hemomancer_acolyte", "sanguine_thrall"]
        weights = [3, 4, 4]
    elif map_id in ("capital_avenue_blighted", "palace_outer_courtyard"):
        candidates = ["stareater_wisp", "comet_stalker", "void_mirror", "celestial_hermit"]
        weights = [4, 4, 3, 1]
    elif map_id in ("palace_grand_gallery", "palace_sunwarden_sanctum", "sanctum_threshold_arena"):
        candidates = ["amalgam_of_veins", "chorus_of_damned", "scylla_bone_weaver"]
        weights = [4, 4, 2]
    elif map_id in ("void_nexus_approach", "void_nexus_core_gate", "primal_wellspring_throne"):
        candidates = ["stareater_wisp", "comet_stalker", "celestial_hermit"]
        weights = [4, 4, 2]
    elif map_id == "smuggler_tunnels_pass":
        candidates = ["crypt_lurker", "council_halberdier", "council_crossbowman"]
        weights = [4, 4, 3]
    elif map_id in ("deepforge_mines_entry", "deepforge_molten_heart"):
        candidates = ["slag_homunculus", "cinder_sprite", "furnace_warden", "ironforge_tyrant"]
        weights = [4, 4, 1, 1]
    elif map_id == "thaddeus_workshop_ruins":
        candidates = ["clockwork_flayer", "retching_alchemist", "possessed_grimoire"]
        weights = [4, 4, 3]
    elif map_id == "highroad_waystation_inn":
        candidates = ["hemomancer_acolyte", "sanguine_thrall"]
        weights = [4, 4]
    elif map_id in ("sunken_observatory_entry", "sunken_observatory_sanctum"):
        candidates = ["stareater_wisp", "comet_stalker", "celestial_hermit"]
        weights = [4, 4, 2]
    else:
        candidates = ["thornvein_creeper"]
        weights = [4]

    from src.systems.exploration.encounter_system import EncounterSystem

    original_candidates = set(candidates)
    injected_active = astral_resonance_active and map_id not in EncounterSystem.SAFE_ZONES
    if injected_active:
        for void_id in ASTRAL_VOID_MINION_POOL:
            if void_id not in original_candidates:
                candidates.append(void_id)
                weights.append(3)

    count = gen.choice([1, 2, 2, 3])
    enemies: list[Enemy] = []
    has_elite = False
    for i in range(count):
        if has_elite:
            pool = [
                (cid, w)
                for cid, w in zip(candidates, weights)
                if ENEMY_TEMPLATES[cid]["tier"] != EnemyTier.ELITE
            ]
            t_id = gen.choices([c for c, _ in pool], weights=[w for _, w in pool], k=1)[0]
        else:
            t_id = gen.choices(candidates, weights=weights, k=1)[0]
            if ENEMY_TEMPLATES[t_id]["tier"] == EnemyTier.ELITE:
                has_elite = True

        is_injected = injected_active and t_id in ASTRAL_VOID_MINION_POOL and t_id not in original_candidates
        if is_injected:
            enemy_lvl = max(1, round(party_avg_level)) if party_avg_level is not None else None
        else:
            enemy_lvl = (
                compute_scaled_level(party_avg_level, min_lvl, max_lvl, rng=gen)
                if party_avg_level is not None
                else None
            )
        if ng_plus_cycle > 0 and party_avg_level is not None:
            enemy_lvl = max(enemy_lvl or 1, round(party_avg_level))
        enemy = create_enemy(t_id, f"enemy_{i + 1}", level=enemy_lvl, ng_plus_cycle=ng_plus_cycle)
        enemy.is_astral_injection = is_injected
        enemies.append(enemy)
    return enemies
