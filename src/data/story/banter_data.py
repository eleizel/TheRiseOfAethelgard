"""Pure-domain Travel Banter skits and Astral Weaving bond-sealing dialogues."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from src.systems.dialogue.dialogue_models import DialogueNode, DialogueTree


@dataclass(frozen=True)
class BanterDefinition:
    """Optional character-driven skit triggered in specific maps/flags."""

    id: str
    title: str
    required_characters: tuple[str, ...]
    map_ids: tuple[str, ...] = ()
    required_flags: tuple[str, ...] = ()
    dialogue_tree: DialogueTree | None = None


def _make_skit(tree_id: str, lines: list[tuple[str, str, str, str]]) -> DialogueTree:
    """Build a linear DialogueTree from (speaker_id, speaker_name, mood, text) tuples."""
    nodes: dict[str, DialogueNode] = {}
    for idx, (spk_id, spk_name, mood, text) in enumerate(lines):
        nid = f"n{idx + 1}"
        nxt = f"n{idx + 2}" if idx + 1 < len(lines) else None
        nodes[nid] = DialogueNode(
            id=nid,
            speaker_name=spk_name,
            speaker_id=spk_id,
            text=text,
            next_node_id=nxt,
            portrait_mood=mood,
        )
    return DialogueTree(id=tree_id, nodes=nodes, start_node_id="n1")


TRAVEL_BANTERS: Final[dict[str, BanterDefinition]] = {
    "banter_oakhaven_vow": BanterDefinition(
        id="banter_oakhaven_vow",
        title="Oakhaven Twilight",
        required_characters=("rowan", "rachel"),
        map_ids=("oakhaven_village_main", "inn_interior_oakhaven"),
        dialogue_tree=_make_skit(
            "banter_oakhaven_vow",
            [
                ("rachel", "Rachel", "smile", "It feels strange walking these cobbles without a frontier watch."),
                ("rowan", "Rowan", "neutral", "Whatever awaits beyond Briarwood, my oath still stands."),
                ("rachel", "Rachel", "smile", "Then we face it together—no more solitary marches."),
            ],
        ),
    ),
    "banter_briarwood_herbs": BanterDefinition(
        id="banter_briarwood_herbs",
        title="Roots & Remedies",
        required_characters=("rowan", "lyra"),
        map_ids=("briarwood_verge", "rooted_hollows"),
        dialogue_tree=_make_skit(
            "banter_briarwood_herbs",
            [
                ("lyra", "Lyra", "sad", "These roots aren't rotting naturally. Something is forcing them to drink the ether."),
                ("rowan", "Rowan", "neutral", "Can your salves hold back the blight?"),
                ("lyra", "Lyra", "neutral", "For us, yes. For the forest, we have to cut off the source."),
            ],
        ),
    ),
    "banter_amberfell_hunt": BanterDefinition(
        id="banter_amberfell_hunt",
        title="Steady Hands",
        required_characters=("jack", "lyra"),
        map_ids=("amberfell_town", "amberfell_inn_interior", "greywood_mire_west"),
        dialogue_tree=_make_skit(
            "banter_amberfell_hunt",
            [
                ("jack", "Jack", "neutral", "Your bandage work back in the mire... thanks, Lyra."),
                ("lyra", "Lyra", "smile", "Just don't go charging into spore clouds alone next time, alright?"),
                ("jack", "Jack", "smile", "Deal. I'll stick closer to the botanist."),
            ],
        ),
    ),
    "banter_lyceum_weave": BanterDefinition(
        id="banter_lyceum_weave",
        title="Threads of the Weave",
        required_characters=("melissa", "rachel"),
        map_ids=("lyceum_courtyard", "lyceum_sealed_wing"),
        dialogue_tree=_make_skit(
            "banter_lyceum_weave",
            [
                ("melissa", "Melissa", "surprised", "Your hexes don't follow Lyceum ley-geometry at all, Rachel."),
                ("rachel", "Rachel", "smile", "Orchid witchcraft listens to intent, not marble diagrams."),
                ("melissa", "Melissa", "neutral", "Fascinating... perhaps both can harmonize."),
            ],
        ),
    ),
    "banter_priory_faith": BanterDefinition(
        id="banter_priory_faith",
        title="Light Without Blindness",
        required_characters=("valora", "melissa"),
        map_ids=("broken_light_priory", "priory_chapel_interior"),
        dialogue_tree=_make_skit(
            "banter_priory_faith",
            [
                ("valora", "Sister Valora", "sad", "Aldric mistook zeal for devotion. The Sunwarden creed was meant to shelter, not burn."),
                ("melissa", "Melissa", "neutral", "The archives show Vaelor fed him half-truths for years."),
                ("valora", "Sister Valora", "neutral", "Then our prayers must be sharper than our blades."),
            ],
        ),
    ),
    "banter_frontier_scouts": BanterDefinition(
        id="banter_frontier_scouts",
        title="Old Smuggler Trails",
        required_characters=("caelen", "rowan"),
        map_ids=("amberfell_pass_south", "smuggler_tunnels_pass"),
        dialogue_tree=_make_skit(
            "banter_frontier_scouts",
            [
                ("caelen", "Caelen", "smile", "Still marching straight through the front gate, Captain?"),
                ("rowan", "Rowan", "smile", "Someone has to draw their eyes while you flank."),
            ],
        ),
    ),
    "banter_forge_sparks": BanterDefinition(
        id="banter_forge_sparks",
        title="Steel & Steam",
        required_characters=("goran", "thaddeus"),
        map_ids=("lindenbrook_village", "deepforge_mines_entry"),
        dialogue_tree=_make_skit(
            "banter_forge_sparks",
            [
                ("thaddeus", "Thaddeus", "smile", "Your greataxe would swing 12% faster with a ley-coil counterweight!"),
                ("goran", "Goran", "angry", "Touch my axe with a wrench and I'll test its edge on your workbench."),
            ],
        ),
    ),
    "banter_ballad_of_kings": BanterDefinition(
        id="banter_ballad_of_kings",
        title="Verses in the Dark",
        required_characters=("zephyr", "rowan"),
        map_ids=("capital_lower_district", "capital_safehouse_tavern"),
        dialogue_tree=_make_skit(
            "banter_ballad_of_kings",
            [
                ("zephyr", "Zephyr", "smile", "A bastard prince reclaiming a poisoned throne—my lute practically plays itself!"),
                ("rowan", "Rowan", "neutral", "Wait until we survive the Regent before writing the chorus."),
            ],
        ),
    ),
    "banter_capital_eve": BanterDefinition(
        id="banter_capital_eve",
        title="Before the Storm",
        required_characters=("rowan", "rachel", "lyra"),
        required_flags=("aldric_defeated",),
        dialogue_tree=_make_skit(
            "banter_capital_eve",
            [
                ("lyra", "Lyra", "neutral", "Everyone's packs are stocked. We're ready for the inner palace."),
                ("rachel", "Rachel", "smile", "Stay close, Rowan. Tonight we end Vaelor's farce."),
            ],
        ),
    ),
    "banter_void_threshold": BanterDefinition(
        id="banter_void_threshold",
        title="At the Astral Threshold",
        required_characters=("rowan", "melissa", "valora"),
        map_ids=("void_nexus_approach", "void_nexus_core_gate"),
        dialogue_tree=_make_skit(
            "banter_void_threshold",
            [
                ("melissa", "Melissa", "surprised", "The air itself is humming—every fused skill we cast thins the veil."),
                ("valora", "Sister Valora", "neutral", "Then let our resolve hold steady where the sky breaks."),
            ],
        ),
    ),
}


HANDCRAFTED_BOND_DIALOGUES: Final[dict[tuple[str, str], DialogueTree]] = {
    ("rachel", "rowan"): _make_skit(
        "astral_bond_rachel_rowan",
        [
            ("rachel", "Rachel", "smile", "Our oaths were already bound in blood and fire, Rowan."),
            ("rowan", "Rowan", "smile", "Now our blades and hexes answer as one. Nothing in the Void can sever this."),
        ],
    ),
    ("jack", "lyra"): _make_skit(
        "astral_bond_jack_lyra",
        [
            ("jack", "Jack", "smile", "I'm better with a bow than speeches, Lyra... but I've got your back."),
            ("lyra", "Lyra", "smile", "And I'll always keep you standing, Jack. Let's weave our strength together."),
        ],
    ),
    ("melissa", "valora"): _make_skit(
        "astral_bond_melissa_valora",
        [
            ("melissa", "Melissa", "neutral", "Arcane ley-lines and Sunwarden prayer—two halves of the same truth."),
            ("valora", "Sister Valora", "smile", "May our shared light pierce the darkest rift."),
        ],
    ),
    ("goran", "thaddeus"): _make_skit(
        "astral_bond_goran_thaddeus",
        [
            ("thaddeus", "Thaddeus", "smile", "Controlled volatility meets unstoppable fury!"),
            ("goran", "Goran", "smile", "Just aim your flasks away from my beard, tinkerer."),
        ],
    ),
}


def build_bond_seal_dialogue(
    char_a_id: str,
    char_a_name: str,
    char_b_id: str,
    char_b_name: str,
) -> DialogueTree:
    """Return a handcrafted bond ritual dialogue if defined, else a clean dynamic 3-node ritual."""
    pair = tuple(sorted((char_a_id, char_b_id)))
    if pair in HANDCRAFTED_BOND_DIALOGUES:
        return HANDCRAFTED_BOND_DIALOGUES[pair]
    return _make_skit(
        f"astral_bond_{pair[0]}_{pair[1]}",
        [
            (char_a_id, char_a_name, "neutral", f"Our training is complete, {char_b_name}. Ready to link our techniques?"),
            (char_b_id, char_b_name, "smile", f"Always, {char_a_name}. Let our resonance flow as one!"),
            ("narrator", "Narrator", "neutral", f"{char_a_name} and {char_b_name} sealed an exclusive Astral Weaving bond!"),
        ],
    )
