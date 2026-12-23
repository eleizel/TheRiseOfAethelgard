"""Pure-domain Bounty Contracts and Sanctum Boss Rush Arena definitions."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Final


@dataclass(frozen=True)
class BountyContract:
    id: str
    title: str
    hub_id: str
    target_enemy_id: str
    required_kills: int
    reward_gold: int
    reward_exp: int
    reward_items: dict[str, int] = field(default_factory=dict)
    description: str = ""


BOUNTY_CONTRACTS: Final[dict[str, BountyContract]] = {
    "bounty_briar_hounds": BountyContract(
        id="bounty_briar_hounds",
        title="Pack of Briarwood",
        hub_id="oakhaven",
        target_enemy_id="bramble_hound",
        required_kills=4,
        reward_gold=180,
        reward_exp=120,
        reward_items={"frontier_scrap_iron": 2},
        description="Thin the rabid Bramble Hound packs prowling Briarwood Verge.",
    ),
    "bounty_mire_ghouls": BountyContract(
        id="bounty_mire_ghouls",
        title="Mire Stalkers",
        hub_id="amberfell",
        target_enemy_id="mire_ghoul",
        required_kills=4,
        reward_gold=320,
        reward_exp=240,
        reward_items={"mire_amber_resin": 2},
        description="Clear Mire Ghouls threatening Amberfell's eastern hunter trails.",
    ),
    "bounty_lyceum_flayers": BountyContract(
        id="bounty_lyceum_flayers",
        title="Rogue Automatons",
        hub_id="amberfell",
        target_enemy_id="clockwork_flayer",
        required_kills=3,
        reward_gold=450,
        reward_exp=320,
        reward_items={"shattered_rune_shard": 2, "rune_sunwarden": 1},
        description="Dismantle malfunctioning Clockwork Flayers in the Lyceum wing.",
    ),
    "bounty_priory_gargoyles": BountyContract(
        id="bounty_priory_gargoyles",
        title="Stone Sentinels",
        hub_id="priory",
        target_enemy_id="belltower_gargoyle",
        required_kills=3,
        reward_gold=550,
        reward_exp=420,
        reward_items={"gargoyle_obsidian_chip": 2},
        description="Shatter corrupted Belltower Gargoyles above Broken Light Priory.",
    ),
    "bounty_crypt_lurkers": BountyContract(
        id="bounty_crypt_lurkers",
        title="Crypt Sweepers",
        hub_id="capital",
        target_enemy_id="crypt_lurker",
        required_kills=4,
        reward_gold=720,
        reward_exp=580,
        reward_items={"crypt_silver_filigree": 2},
        description="Purge Crypt Lurkers infesting the Royal Crypts.",
    ),
    "bounty_astral_hunters": BountyContract(
        id="bounty_astral_hunters",
        title="Void Cull",
        hub_id="capital",
        target_enemy_id="stareater_wisp",
        required_kills=5,
        reward_gold=950,
        reward_exp=800,
        reward_items={"astral_void_sliver": 2, "rune_astral_edge": 1},
        description="Hunt Stareater Wisps drawn by Astral Resonance across the realm.",
    ),
}


BOSS_RUSH_STAGES: Final[tuple[tuple[str, str, float], ...]] = (
    ("council_captain_varrick", "Stage I — Captain Varrick", 1.10),
    ("verdant_abomination", "Stage II — Verdant Abomination", 1.15),
    ("inquisitor_automaton", "Stage III — Inquisitor Automaton", 1.20),
    ("rift_warden", "Stage IV — Rift Warden", 1.25),
    ("high_prelate_aldric", "Stage V — High Prelate Aldric", 1.30),
    ("baroness_vespera", "Stage VI — Baroness Vespera", 1.35),
    ("vaelor_astral_regent", "Stage VII — Lord Chancellor Vaelor", 1.40),
    ("echo_of_the_first_star", "Final Stage — Echo of the First Star", 1.45),
)


def _make_board_placeholder(tree_id: str, speaker: str, text: str) -> object:
    from src.systems.dialogue.dialogue_models import DialogueNode, DialogueTree

    return DialogueTree(
        id=tree_id,
        nodes={
            "n1": DialogueNode(
                id="n1",
                speaker_name=speaker,
                speaker_id="narrator",
                text=text,
                next_node_id=None,
            )
        },
        start_node_id="n1",
    )


BOUNTY_AND_ARENA_DIALOGUES: Final[dict[str, object]] = {
    "bounty_board_oakhaven": _make_board_placeholder(
        "bounty_board_oakhaven", "Oakhaven Bounty Board", "Frontier bounty contracts."
    ),
    "bounty_board_amberfell": _make_board_placeholder(
        "bounty_board_amberfell", "Amberfell Bounty Board", "Regional bounty contracts."
    ),
    "bounty_board_priory": _make_board_placeholder(
        "bounty_board_priory", "Priory Bounty Board", "Priory bounty contracts."
    ),
    "bounty_board_capital": _make_board_placeholder(
        "bounty_board_capital", "Capital Bounty Board", "Resistance bounty contracts."
    ),
    "sanctum_boss_rush_altar": _make_board_placeholder(
        "sanctum_boss_rush_altar", "Echo of the Sanctum", "Sanctum Arena Boss Rush."
    ),
}
