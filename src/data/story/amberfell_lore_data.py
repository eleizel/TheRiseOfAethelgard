"""Lore-friendly ambient dialogues and progression-state routing for Amberfell Town NPCs."""

from __future__ import annotations

from typing import TYPE_CHECKING, Final

from src.systems.dialogue.dialogue_models import DialogueNode, DialogueTree

if TYPE_CHECKING:
    from src.systems.quests.quest_manager import QuestManager

AMBERFELL_LORE_DIALOGUES: Final[dict[str, DialogueTree]] = {
    # 1. Sentry Dorian (guardia_01_guardia_vigilante.png) — North gate toward the Lyceum
    "amberfell_north_sentry": DialogueTree(
        id="amberfell_north_sentry",
        nodes={
            "afs_1": DialogueNode(
                id="afs_1",
                speaker_name="Sentry Dorian",
                speaker_id="dorian",
                text="Hold it, travelers. The northern highway to the Lyceum is sealed by Regency decree until Captain Alaric receives new dispatches.",
                next_node_id="afs_2",
            ),
            "afs_2": DialogueNode(
                id="afs_2",
                speaker_name="Sentry Dorian",
                speaker_id="dorian",
                text="Between you and me, I don't like locking the gates while four of our trappers are still missing in Greywood Mire. If anyone can clear that mess south of town, maybe the road north opens too.",
                next_node_id=None,
            ),
        },
        start_node_id="afs_1",
    ),
    "amberfell_north_sentry_open": DialogueTree(
        id="amberfell_north_sentry_open",
        nodes={
            "afso_1": DialogueNode(
                id="afso_1",
                speaker_name="Sentry Dorian",
                speaker_id="dorian",
                text="Word reached the gatehouse that you brought our trappers back from Greywood Mire! The northern road to the Lyceum is clear for your company, Captain.",
                next_node_id="afso_2",
            ),
            "afso_2": DialogueNode(
                id="afso_2",
                speaker_name="Sentry Dorian",
                speaker_id="dorian",
                text="Stay sharp past the ridge—messengers from the Lyceum say strange violet light has been flickering above the sealed wing at dusk.",
                next_node_id=None,
            ),
        },
        start_node_id="afso_1",
    ),
    # 2. Orson (npc_01_herrero.png) — West road near Deepforge Mines exit
    "amberfell_west_miner": DialogueTree(
        id="amberfell_west_miner",
        nodes={
            "afm_1": DialogueNode(
                id="afm_1",
                speaker_name="Orson",
                speaker_id="orson",
                text="Don't head down the western mine road unarmed, Captain. Council overseers forced our crews to bore into a sealed ley-crystal vein beneath Deepforge.",
                next_node_id="afm_2",
            ),
            "afm_2": DialogueNode(
                id="afm_2",
                speaker_name="Orson",
                speaker_id="orson",
                text="The rock split wide open with molten ether and iron constructs! Old Goran barely dragged half of us out—he's inside the Golden Stag Inn trying to rally steel strong enough to seal the vein.",
                next_node_id=None,
            ),
        },
        start_node_id="afm_1",
    ),
    "amberfell_west_miner_safe": DialogueTree(
        id="amberfell_west_miner_safe",
        nodes={
            "afms_1": DialogueNode(
                id="afms_1",
                speaker_name="Orson",
                speaker_id="orson",
                text="The Deepforge shafts are cooling down at last! Goran always said there were still true Sunwardens left in Aethelgard—turns out he was right.",
                next_node_id=None,
            ),
        },
        start_node_id="afms_1",
    ),
    # 3. Verna (npc_variant_03_trabajador_barbudo.png — basket merchant woman) — West market stalls
    "amberfell_market_vendor": DialogueTree(
        id="amberfell_market_vendor",
        nodes={
            "afv_1": DialogueNode(
                id="afv_1",
                speaker_name="Verna",
                speaker_id="verna",
                text="Fresh orchard apples—the last crate we'll see until the mountain passes reopen! Since Counselor Vaelor Thorne ordered the blockade, not a single wagon has made it through from Oakhaven.",
                next_node_id="afv_2",
            ),
            "afv_2": DialogueNode(
                id="afv_2",
                speaker_name="Verna",
                speaker_id="verna",
                text="Half the town has kin over the ridge. If you speak with the messenger by the stalls—or those smugglers sneaking near the east wall—tell them Amberfell hasn't forgotten Oakhaven.",
                next_node_id=None,
            ),
        },
        start_node_id="afv_1",
    ),
    "amberfell_market_vendor_relief": DialogueTree(
        id="amberfell_market_vendor_relief",
        nodes={
            "afvr_1": DialogueNode(
                id="afvr_1",
                speaker_name="Verna",
                speaker_id="verna",
                text="Bless the dawn—letters and fresh herbs from Oakhaven are finally reaching the market square again! Folks here can breathe easier knowing their families survived the blight.",
                next_node_id=None,
            ),
        },
        start_node_id="afvr_1",
    ),
    # 4. Kael (guardia_08_explorador_del_bosque.png) — South path toward Greywood Mire
    "amberfell_south_scout": DialogueTree(
        id="amberfell_south_scout",
        nodes={
            "afk_1": DialogueNode(
                id="afk_1",
                speaker_name="Scout Kael",
                speaker_id="kael",
                text="You smell that sour mist drifting up from Greywood Mire? The pine sap down there has turned grey-violet, and four of our hunters vanished after tracking hooded figures past the bog.",
                next_node_id="afk_2",
            ),
            "afk_2": DialogueNode(
                id="afk_2",
                speaker_name="Scout Kael",
                speaker_id="kael",
                text="Captain Alaric won't let us cross the quarantine gate, so Jack's waiting in the central square for allies willing to slip past the barrier with him.",
                next_node_id=None,
            ),
        },
        start_node_id="afk_1",
    ),
    "amberfell_south_scout_clear": DialogueTree(
        id="amberfell_south_scout_clear",
        nodes={
            "afkc_1": DialogueNode(
                id="afkc_1",
                speaker_name="Scout Kael",
                speaker_id="kael",
                text="Our trappers are safely back in town and the violet spore-smoke over Greywood is thinning! Never thought I'd see a Council 'quarantine' broken so cleanly.",
                next_node_id="afkc_2",
            ),
            "afkc_2": DialogueNode(
                id="afkc_2",
                speaker_name="Scout Kael",
                speaker_id="kael",
                text="Take good care of Jack out there, Captain—and tell your herbalist friend I've never seen him turn that red over a simple bandage!",
                next_node_id=None,
            ),
        },
        start_node_id="afkc_1",
    ),
    # 5. Milo (nino_07_tirachinas.png) — East avenue near Armory & watchtower
    "amberfell_east_boy": DialogueTree(
        id="amberfell_east_boy",
        nodes={
            "afb_1": DialogueNode(
                id="afb_1",
                speaker_name="Milo",
                speaker_id="milo",
                text="Hey, are you real Sunwardens?! I climbed onto the barrels by the east watchtower and saw purple mist swirling over the distant hills!",
                next_node_id="afb_2",
            ),
            "afb_2": DialogueNode(
                id="afb_2",
                speaker_name="Milo",
                speaker_id="milo",
                text="The bounty clerk over by the stalls says a giant blighted beast has been prowling Amberfell Pass too. I've got my slingshot ready just in case it tries the gate!",
                next_node_id=None,
            ),
        },
        start_node_id="afb_1",
    ),
    "amberfell_east_boy_hero": DialogueTree(
        id="amberfell_east_boy_hero",
        nodes={
            "afbh_1": DialogueNode(
                id="afbh_1",
                speaker_name="Milo",
                speaker_id="milo",
                text="Whoa, everyone in Amberfell heard what you did out on the frontier! When I'm bigger, I'm trading this slingshot for a Sunwarden blade just like yours, Captain!",
                next_node_id=None,
            ),
        },
        start_node_id="afbh_1",
    ),
}


def resolve_amberfell_lore_dialogue(
    tree_id: str,
    quest_manager: QuestManager,
    quest_flags: dict[str, bool],
) -> str | None:
    """Resolve progression-aware Amberfell Town lore dialogue IDs, or None if unrelated."""
    if tree_id == "amberfell_north_sentry":
        if quest_flags.get("mq5_complete") or quest_manager.is_quest_completed("tracks_in_greywood"):
            return "amberfell_north_sentry_open"
        return tree_id

    if tree_id == "amberfell_west_miner":
        if quest_flags.get("sq2_complete") or quest_manager.is_quest_completed("sq2_deepforge_vein"):
            return "amberfell_west_miner_safe"
        return tree_id

    if tree_id == "amberfell_market_vendor":
        if (
            quest_flags.get("sq1_complete")
            or quest_flags.get("sq8_complete")
            or quest_manager.is_quest_completed("sq8_oakhaven_letters")
        ):
            return "amberfell_market_vendor_relief"
        return tree_id

    if tree_id == "amberfell_south_scout":
        if quest_flags.get("mq5_complete") or quest_manager.is_quest_completed("tracks_in_greywood"):
            return "amberfell_south_scout_clear"
        return tree_id

    if tree_id == "amberfell_east_boy":
        if (
            quest_flags.get("sq5_complete")
            or quest_flags.get("act2_complete")
            or quest_manager.is_quest_completed("sq5_hunt_briarwood_stalker")
        ):
            return "amberfell_east_boy_hero"
        return tree_id

    return None
