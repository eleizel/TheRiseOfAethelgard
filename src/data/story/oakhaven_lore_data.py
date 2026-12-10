"""Lore-friendly ambient dialogues and progression-state routing for Oakhaven NPCs."""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Final

from src.systems.dialogue.dialogue_models import DialogueNode, DialogueTree

if TYPE_CHECKING:
    from src.systems.quests.quest_manager import QuestManager

OAKHAVEN_LORE_DIALOGUES: Final[dict[str, DialogueTree]] = {
    # npc_1 in oakhaven_village_main (nina_02_gatito.png) — Lina by the south square
    "oakhaven_kitten_girl": DialogueTree(
        id="oakhaven_kitten_girl",
        nodes={
            "kitten_1": DialogueNode(
                id="kitten_1",
                speaker_name="Lina",
                speaker_id="lina",
                text="Shh, it's alright, Bramble... My kitten won't stop hissing at the flagstones since the woods went bad.",
                next_node_id="kitten_2",
            ),
            "kitten_2": DialogueNode(
                id="kitten_2",
                speaker_name="Lina",
                speaker_id="lina",
                text="Whenever the ground gives a little rumble beneath the square, he arches his back and stares straight at that old wooden hatch over there!",
                next_node_id=None,
            ),
        },
        start_node_id="kitten_1",
    ),
    "oakhaven_kitten_girl_calm": DialogueTree(
        id="oakhaven_kitten_girl_calm",
        nodes={
            "kitten_calm_1": DialogueNode(
                id="kitten_calm_1",
                speaker_name="Lina",
                speaker_id="lina",
                text="Look, Captain! Bramble is finally purring again now that the rumbling beneath Oakhaven has stopped.",
                next_node_id=None,
            ),
        },
        start_node_id="kitten_calm_1",
    ),
    "oakhaven_kitten_girl_tunnel": DialogueTree(
        id="oakhaven_kitten_girl_tunnel",
        nodes={
            "kitten_tun_1": DialogueNode(
                id="kitten_tun_1",
                speaker_name="Lina",
                speaker_id="lina",
                text="Bramble stopped hissing at the trapdoor the moment that hooded scout climbed out with supplies from Amberfell! He even let Bramble pounce on his cloak.",
                next_node_id=None,
            ),
        },
        start_node_id="kitten_tun_1",
    ),
    # npc_3 in oakhaven_village_main (nina_06_exploradora.png) — Pippa beside Town Hall steps
    "oakhaven_explorer_girl": DialogueTree(
        id="oakhaven_explorer_girl",
        nodes={
            "exp_girl_1": DialogueNode(
                id="exp_girl_1",
                speaker_name="Pippa",
                speaker_id="pippa",
                text="Look up there! Elder Tomas shut the Town Hall doors, but I peeked through earlier and saw the old golden Sunwarden banner hanging behind the table!",
                next_node_id="exp_girl_2",
            ),
            "exp_girl_2": DialogueNode(
                id="exp_girl_2",
                speaker_name="Pippa",
                speaker_id="pippa",
                text="Grandma says Sunwardens like you used to ride all the way from the High Capital to keep the frontier safe. Are you really going to push back the blight?",
                next_node_id=None,
            ),
        },
        start_node_id="exp_girl_1",
    ),
    "oakhaven_explorer_girl_council": DialogueTree(
        id="oakhaven_explorer_girl_council",
        nodes={
            "exp_girl_c_1": DialogueNode(
                id="exp_girl_c_1",
                speaker_name="Pippa",
                speaker_id="pippa",
                text="Captain Rowan, hurry! A wounded courier from Amberfell just staggered up the Town Hall steps—Elder Tomas unbarred the doors right away!",
                next_node_id=None,
            ),
        },
        start_node_id="exp_girl_c_1",
    ),
    "oakhaven_explorer_girl_road": DialogueTree(
        id="oakhaven_explorer_girl_road",
        nodes={
            "exp_girl_r_1": DialogueNode(
                id="exp_girl_r_1",
                speaker_name="Pippa",
                speaker_id="pippa",
                text="Elder Tomas opened the western gate toward Amberfell Pass! When I'm older, I'm going to chart every mountain road all the way to the Lyceum!",
                next_node_id=None,
            ),
        },
        start_node_id="exp_girl_r_1",
    ),
    # npc_4 in oakhaven_village_main (nina_08_pig_tails.png) — Tilly west of the fountain
    "oakhaven_fountain_girl": DialogueTree(
        id="oakhaven_fountain_girl",
        nodes={
            "fnt_girl_1": DialogueNode(
                id="fnt_girl_1",
                speaker_name="Tilly",
                speaker_id="tilly",
                text="Have you seen Miss Lyra, Captain? She always shows me how to press moonleaf petals right here by the fountain!",
                next_node_id="fnt_girl_2",
            ),
            "fnt_girl_2": DialogueNode(
                id="fnt_girl_2",
                speaker_name="Tilly",
                speaker_id="tilly",
                text="She ran south toward Briarwood Verge before sunrise with her herb satchel and hasn't come back yet. I hope the twisted roots didn't trap her...",
                next_node_id=None,
            ),
        },
        start_node_id="fnt_girl_1",
    ),
    "oakhaven_fountain_girl_lyra": DialogueTree(
        id="oakhaven_fountain_girl_lyra",
        nodes={
            "fnt_girl_l_1": DialogueNode(
                id="fnt_girl_l_1",
                speaker_name="Tilly",
                speaker_id="tilly",
                text="Miss Lyra is safe! She waved at me across the square—promise you'll bring her back to teach me more herbalism once you've healed the woods!",
                next_node_id=None,
            ),
        },
        start_node_id="fnt_girl_l_1",
    ),
    # npc_5 in oakhaven_village_main (npc_10_mercader.png) — Haldor by the east market stalls
    "oakhaven_caravan_merchant": DialogueTree(
        id="oakhaven_caravan_merchant",
        nodes={
            "caravan_1": DialogueNode(
                id="caravan_1",
                speaker_name="Haldor",
                speaker_id="haldor",
                text="Three weeks stranded in Oakhaven! My caravan was bound for Amberfell and the High Capital, but Council lancers slammed the mountain pass shut without a word of explanation.",
                next_node_id="caravan_2",
            ),
            "caravan_2": DialogueNode(
                id="caravan_2",
                speaker_name="Haldor",
                speaker_id="haldor",
                text="Mark a trader's word, Captain—when the Royal Council seals off an entire valley instead of sending healers, they aren't containing a blight. They're hiding one.",
                next_node_id=None,
            ),
        },
        start_node_id="caravan_1",
    ),
    "oakhaven_caravan_merchant_blockade": DialogueTree(
        id="oakhaven_caravan_merchant_blockade",
        nodes={
            "caravan_b_1": DialogueNode(
                id="caravan_b_1",
                speaker_name="Haldor",
                speaker_id="haldor",
                text="So the High King is gone, and Royal Counselor Vaelor Thorne calls this siege a 'quarantine'? You don't cure rotten roots by posting steel halberds across Amberfell Bridge.",
                next_node_id="caravan_b_2",
            ),
            "caravan_b_2": DialogueNode(
                id="caravan_b_2",
                speaker_name="Haldor",
                speaker_id="haldor",
                text="If you're marching through Amberfell Pass, stock up at the armory first. Council officers don't yield a bridge lightly.",
                next_node_id=None,
            ),
        },
        start_node_id="caravan_b_1",
    ),
    "oakhaven_caravan_merchant_open": DialogueTree(
        id="oakhaven_caravan_merchant_open",
        nodes={
            "caravan_o_1": DialogueNode(
                id="caravan_o_1",
                speaker_name="Haldor",
                speaker_id="haldor",
                text="Word just reached the market stalls—the road to Amberfell is broken open at last! You've done more for this frontier in days than the Council did in a year, Captain.",
                next_node_id=None,
            ),
        },
        start_node_id="caravan_o_1",
    ),
    # npc_6 in oakhaven_village_main (npc_variant_08_mercader_bigote.png) — Alden outside the Inn
    "oakhaven_inn_watcher": DialogueTree(
        id="oakhaven_inn_watcher",
        nodes={
            "watcher_1": DialogueNode(
                id="watcher_1",
                speaker_name="Alden",
                speaker_id="alden",
                text="Captain Rowan... you really made it home after three seasons on the border! Half the tavern swore the Council's frontier march was meant to bury you out there.",
                next_node_id="watcher_2",
            ),
            "watcher_2": DialogueNode(
                id="watcher_2",
                speaker_name="Alden",
                speaker_id="alden",
                text="Whoever that violet-cloaked mage walking beside you is, Oakhaven owes her a mug of Bram's finest for pulling you back alive.",
                next_node_id=None,
            ),
        },
        start_node_id="watcher_1",
    ),
    "oakhaven_inn_watcher_after": DialogueTree(
        id="oakhaven_inn_watcher_after",
        nodes={
            "watcher_a_1": DialogueNode(
                id="watcher_a_1",
                speaker_name="Alden",
                speaker_id="alden",
                text="Everyone inside the Hearth is still talking about you felling that Treant in Briarwood. Keep an eye on the western gate too—scouts say armored riders have been watching the ridge.",
                next_node_id=None,
            ),
        },
        start_node_id="watcher_a_1",
    ),
    # npc_1 in inn_interior_oakhaven (npc_02_posadera.png) — Bessa serving inside Oakhaven Hearth
    "oakhaven_inn_hostess": DialogueTree(
        id="oakhaven_inn_hostess",
        nodes={
            "hostess_1": DialogueNode(
                id="hostess_1",
                speaker_name="Bessa",
                speaker_id="bessa",
                text="Welcome to the Oakhaven Hearth, Captain! Uncle Bram keeps the rooms and your companions' quarters ready behind the counter whenever you need to rest.",
                next_node_id="hostess_2",
            ),
            "hostess_2": DialogueNode(
                id="hostess_2",
                speaker_name="Bessa",
                speaker_id="bessa",
                text="I'd offer you fresh spring water, but since yesterday's tremors our village well has tasted faintly of ash and bitter sap. Stick to the warm cider until whatever lurks beneath Briarwood is quieted.",
                next_node_id=None,
            ),
        },
        start_node_id="hostess_1",
    ),
    "oakhaven_inn_hostess_clear": DialogueTree(
        id="oakhaven_inn_hostess_clear",
        nodes={
            "hostess_c_1": DialogueNode(
                id="hostess_c_1",
                speaker_name="Bessa",
                speaker_id="bessa",
                text="Our well water is running clear and sweet again—Uncle Bram even tapped a fresh cask of honey ale to celebrate!",
                next_node_id="hostess_c_2",
            ),
            "hostess_c_2": DialogueNode(
                id="hostess_c_2",
                speaker_name="Bessa",
                speaker_id="bessa",
                text="Before the passes closed, travelers from the Lyceum and the Broken Light Priory used to fill these tables with songs. Safe roads to you out there, Captain.",
                next_node_id=None,
            ),
        },
        start_node_id="hostess_c_1",
    ),
}


def resolve_oakhaven_lore_dialogue(
    tree_id: str,
    quest_manager: QuestManager,
    quest_flags: dict[str, bool],
    has_character: Callable[[str], bool],
) -> str | None:
    """Resolve progression-aware Oakhaven lore dialogue IDs, or return None if unrelated."""
    if tree_id == "oakhaven_kitten_girl":
        if quest_flags.get("sq1_complete"):
            return "oakhaven_kitten_girl_tunnel"
        if quest_manager.is_quest_completed("whispers_in_the_roots"):
            return "oakhaven_kitten_girl_calm"
        return tree_id

    if tree_id == "oakhaven_explorer_girl":
        if quest_flags.get("oakhaven_north_unlocked"):
            return "oakhaven_explorer_girl_road"
        if quest_manager.is_quest_completed("whispers_in_the_roots"):
            return "oakhaven_explorer_girl_council"
        return tree_id

    if tree_id == "oakhaven_fountain_girl":
        if has_character("lyra") or quest_flags.get("lyra_rescued"):
            return "oakhaven_fountain_girl_lyra"
        return tree_id

    if tree_id == "oakhaven_caravan_merchant":
        if quest_flags.get("act1_complete") or quest_flags.get("sq1_complete"):
            return "oakhaven_caravan_merchant_open"
        if quest_flags.get("oakhaven_north_unlocked"):
            return "oakhaven_caravan_merchant_blockade"
        return tree_id

    if tree_id == "oakhaven_inn_watcher":
        if quest_manager.is_quest_completed("shadow_in_briarwood"):
            return "oakhaven_inn_watcher_after"
        return tree_id

    if tree_id == "oakhaven_inn_hostess":
        if quest_manager.is_quest_completed("whispers_in_the_roots"):
            return "oakhaven_inn_hostess_clear"
        return tree_id

    if tree_id == "townhall_war_council":
        if quest_flags.get("oakhaven_north_unlocked") and quest_manager.is_step_completed(
            "the_seal_in_the_ashes", "briefing_corin"
        ):
            return "townhall_war_council_after"
        return tree_id

    return None
