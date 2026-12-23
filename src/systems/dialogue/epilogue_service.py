"""Pure-domain Dynamic Epilogue builder reacting to campaign flags, companions, and Astral Bonds."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from src.systems.dialogue.dialogue_models import DialogueNode, DialogueTree

if TYPE_CHECKING:
    from src.core.session import GameSession


@dataclass(frozen=True)
class EpilogueCard:
    title: str
    subtitle: str
    body: str
    category: str  # "crown", "flag", "companion", "bond"


_ICONIC_BOND_EPILOGUES: dict[tuple[str, str], tuple[str, str]] = {
    ("rachel", "rowan"): (
        "The Sunwarden King & Orchid Queen",
        "Rowan and Rachel's Astral Bond became legend—uniting royal Sunwarden light and wild Orchid magic to mend the Primal Wellspring.",
    ),
    ("jack", "lyra"): (
        "Keepers of the Green Frontier",
        "Jack and Lyra returned to Briarwood and Amberfell together, tending both wounded beasts and shy, unspoken promises.",
    ),
    ("melissa", "valora"): (
        "Concord of Weave and Prayer",
        "Melissa and Sister Valora co-founded the New Lyceum Priory, ensuring faith and arcane scholarship never again walked blind.",
    ),
    ("goran", "thaddeus"): (
        "The Deepforge Guildmasters",
        "Goran's tempered steel and Thaddeus's stabilized ley-coils forged the brightest peacetime tools in Aethelgard's history.",
    ),
}


def build_epilogue_cards(session: GameSession) -> list[EpilogueCard]:
    """Build dynamic epilogue cards reflecting choices, Wave 2 allies, and Astral Weaving bonds."""
    flags = session.party.quest_flags
    cards: list[EpilogueCard] = [
        EpilogueCard(
            title="The Dawn of Aethelgard",
            subtitle="Rowan & Rachel",
            body=(
                "With Lord Chancellor Vaelor Thorne unmasked and the Primal Wellspring sealed, "
                "Rowan accepted the crown beside Rachel, inaugurating the Golden High Kingdom."
            ),
            category="crown",
        )
    ]

    if flags.get("aldric_confessed"):
        cards.append(
            EpilogueCard(
                title="Penance of the Broken Light",
                subtitle="High Prelate Aldric",
                body="Aldric's final confession exposed Vaelor's manipulation, allowing the Priory to heal.",
                category="flag",
            )
        )
    if flags.get("echo_first_star_defeated"):
        cards.append(
            EpilogueCard(
                title="Silencer of the First Star",
                subtitle="Sunken Observatory",
                body="Even the ancient Echo of the First Star fell before the company's mastery.",
                category="flag",
            )
        )
    if flags.get("boss_rush_cleared"):
        cards.append(
            EpilogueCard(
                title="Champions of the Sanctum",
                subtitle="Echoes of the Realm",
                body="Having conquered every echo in the Sanctum Arena, their tactics entered royal doctrine.",
                category="flag",
            )
        )

    wave2_tributes = {
        "caelen": ("Frontier Outrider", "Caelen kept the Amberfell passes clear for merchant caravans."),
        "goran": ("Master of Deepforge", "Goran's northern forges rang with peacetime steel."),
        "thaddeus": ("Ley-Lighthouse Architect", "Thaddeus stabilized every provincial ley-beacon."),
        "zephyr": ("Royal Chronicler", "Zephyr's ballads carried the company's deeds across every tavern."),
    }
    for cid, (sub, body) in wave2_tributes.items():
        if session.has_character(cid):
            cards.append(
                EpilogueCard(
                    title=cid.title(),
                    subtitle=sub,
                    body=body,
                    category="companion",
                )
            )

    seen_pairs: set[tuple[str, str]] = set()
    for a_id, b_id in session.party.astral_bonds.items():
        pair = tuple(sorted((a_id, b_id)))
        if pair in seen_pairs:
            continue
        seen_pairs.add(pair)
        if pair in _ICONIC_BOND_EPILOGUES:
            sub, body = _ICONIC_BOND_EPILOGUES[pair]
        else:
            sub = f"{pair[0].title()} & {pair[1].title()}"
            body = (
                f"The exclusive Astral Bond forged between {pair[0].title()} and {pair[1].title()} "
                "remained unbroken long after the Void receded."
            )
        cards.append(
            EpilogueCard(
                title="Astral Bond",
                subtitle=sub,
                body=body,
                category="bond",
            )
        )

    return cards


def build_epilogue_dialogue_tree(session: GameSession) -> DialogueTree:
    cards = build_epilogue_cards(session)
    nodes: dict[str, DialogueNode] = {}
    for idx, card in enumerate(cards):
        nid = f"epi_{idx + 1}"
        nxt = f"epi_{idx + 2}" if idx + 1 < len(cards) else None
        nodes[nid] = DialogueNode(
            id=nid,
            speaker_name=f"{card.title} — {card.subtitle}",
            speaker_id="narrator",
            text=card.body,
            next_node_id=nxt,
            action_trigger="SET_FLAG:campaign_complete" if nxt is None else None,
        )
    return DialogueTree(id="dynamic_epilogue", nodes=nodes, start_node_id="epi_1")
