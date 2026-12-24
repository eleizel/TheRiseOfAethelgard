"""Narrative dialogues and conversation trees for the Prologue."""

from __future__ import annotations

from typing import Final

from src.data.story.act1_data import ACT1_DIALOGUES
from src.data.story.act2_data import ACT2_DIALOGUES
from src.data.story.act3_data import ACT3_DIALOGUES
from src.data.story.act4_data import ACT4_DIALOGUES
from src.data.story.act5_data import ACT5_DIALOGUES
from src.data.story.amberfell_lore_data import AMBERFELL_LORE_DIALOGUES
from src.data.story.bounty_and_arena_data import BOUNTY_AND_ARENA_DIALOGUES
from src.data.story.oakhaven_lore_data import OAKHAVEN_LORE_DIALOGUES
from src.data.story.sidequests_wave2_data import SIDEQUEST_W2_DIALOGUES
from src.data.story.sidequests_world_data import SIDEQUEST_WORLD_DIALOGUES
from src.systems.dialogue.dialogue_models import DialogueChoice, DialogueNode, DialogueTree

PROLOGUE_INTRO_NODES: Final[dict[str, DialogueNode]] = {
    "intro_1": DialogueNode(
        id="intro_1",
        speaker_name="Rowan",
        speaker_id="rowan",
        text="Oakhaven at last... After three seasons on the road, this quiet frontier feels like another world.",
        next_node_id="intro_2",
    ),
    "intro_2": DialogueNode(
        id="intro_2",
        speaker_name="Rowan",
        speaker_id="rowan",
        text="I hope to see Elder Tomas in the village square—he'll know what has been stirring in these woods.",
        next_node_id=None,
    ),
}

ELDER_TOMAS_NODES: Final[dict[str, DialogueNode]] = {
    "elder_1": DialogueNode(
        id="elder_1",
        speaker_name="Elder Tomas",
        speaker_id="elder",
        text="Captain Rowan! Bless the stars you are here. The frontier has turned foul overnight.",
        next_node_id="elder_choices",
    ),
    "elder_choices": DialogueNode(
        id="elder_choices",
        speaker_name="Elder Tomas",
        speaker_id="elder",
        text="The southern Briarwood Verge is weeping black ichor. What can we do?",
        choices=[
            DialogueChoice(text="Tell me about the forest corruption.", target_node_id="elder_forest"),
            DialogueChoice(text="Where is young Lyra?", target_node_id="elder_lyra"),
            DialogueChoice(text="I will investigate the woods myself.", target_node_id="elder_ready"),
        ],
    ),
    "elder_forest": DialogueNode(
        id="elder_forest",
        speaker_name="Elder Tomas",
        speaker_id="elder",
        text="Roots thicker than temple pillars are twisting upward from deep beneath the earth. The beasts have gone mad with red eyes.",
        next_node_id="elder_choices",
    ),
    "elder_lyra": DialogueNode(
        id="elder_lyra",
        speaker_name="Elder Tomas",
        speaker_id="elder",
        text="She took her herb satchel south at sunrise to gather purging bark. She hasn't returned. Please, Rowan... bring her back safely.",
        next_node_id="elder_choices",
        action_trigger="START_QUEST_FIND_LYRA",
    ),
    "elder_ready": DialogueNode(
        id="elder_ready",
        speaker_name="Rowan",
        speaker_id="rowan",
        text="Bar your gates, Elder. I'm heading south into Briarwood now.",
        next_node_id="elder_end",
    ),
    "elder_end": DialogueNode(
        id="elder_end",
        speaker_name="Elder Tomas",
        speaker_id="elder",
        text="May the ancient Sunwardens guide your blade, Captain.",
        next_node_id=None,
        action_trigger="FLAG_MET_ELDER",
    ),
}

ELDER_TOMAS_WHISPERS_NODES: Final[dict[str, DialogueNode]] = {
    "elder_whispers_1": DialogueNode(
        id="elder_whispers_1",
        speaker_name="Elder Tomas",
        speaker_id="elder",
        text="Captain... even with the Corrupted Treant felled, the earth beneath Oakhaven refuses to settle. Our wells taste of ash and bitter sap.",
        next_node_id="elder_whispers_2",
    ),
    "elder_whispers_2": DialogueNode(
        id="elder_whispers_2",
        speaker_name="Elder Tomas",
        speaker_id="elder",
        text="I fear the Treant was only a sentinel. My scouts spotted a freshly opened fissure deep in Briarwood Verge—a descent into the Rooted Hollows.",
        next_node_id="elder_whispers_choices",
    ),
    "elder_whispers_choices": DialogueNode(
        id="elder_whispers_choices",
        speaker_name="Elder Tomas",
        speaker_id="elder",
        text="Whatever Blight Font pulses beneath those caverns must be sealed before it swallows the valley. Will your party descend?",
        choices=[
            DialogueChoice(text="We'll descend into the Rooted Hollows and seal the source.", target_node_id="elder_whispers_accept"),
            DialogueChoice(text="Give us a moment to prepare the party first.", target_node_id=None),
        ],
    ),
    "elder_whispers_accept": DialogueNode(
        id="elder_whispers_accept",
        speaker_name="Elder Tomas",
        speaker_id="elder",
        text="May the Sunwarden's light guide your steel, Captain. Watch your step below the roots.",
        next_node_id=None,
        action_trigger="START_QUEST_WHISPERS_IN_THE_ROOTS",
    ),
}

TREANT_BOSS_NODES: Final[dict[str, DialogueNode]] = {
    "boss_1": DialogueNode(
        id="boss_1",
        speaker_name="Corrupted Treant",
        speaker_id="treant",
        text="GROOOAAARGH... FLESH OF THE CROWN... YOU SHALL FEED THE PRIMEVAL ROOTS...",
        next_node_id="boss_2",
    ),
    "boss_2": DialogueNode(
        id="boss_2",
        speaker_name="Rowan",
        speaker_id="rowan",
        text="This creature is soaked in the same abyssal blight from the capital crypts! Stand your ground!",
        next_node_id=None,
        action_trigger="START_BOSS_COMBAT",
    ),
}

PROLOGUE_VICTORY_NODES: Final[dict[str, DialogueNode]] = {
    "vic_1": DialogueNode(
        id="vic_1",
        speaker_name="Lyra",
        speaker_id="lyra",
        text="Rowan! Look at the core of that beast... it wasn't just corrupted by nature. There is a royal warden seal embedded in the bark!",
        next_node_id="vic_2",
    ),
    "vic_2": DialogueNode(
        id="vic_2",
        speaker_name="Rowan",
        speaker_id="rowan",
        text="The High Prelate's crest. The Council didn't just exile me to hide the blight... they are orchestrating it.",
        next_node_id="vic_3",
    ),
    "vic_3": DialogueNode(
        id="vic_3",
        speaker_name="Lyra",
        speaker_id="lyra",
        text="Then our only choice is to march to the High Capital. We must purge this rot before it swallows the whole realm.",
        next_node_id="vic_4",
    ),
    "vic_4": DialogueNode(
        id="vic_4",
        speaker_name="Rowan",
        speaker_id="rowan",
        text="Pack your balms, Lyra. The Sunwardens march once more. For Aethelgard!",
        next_node_id=None,
        action_trigger="COMPLETE_PROLOGUE",
    ),
}

ROWAN_HOUSE_INSPECT_NODES: Final[dict[str, DialogueNode]] = {
    "house_1": DialogueNode(
        id="house_1",
        speaker_name="Rowan",
        speaker_id="rowan",
        text="My frontier cottage is a quiet place to regroup. Would you like to organize the party before heading out?",
        choices=[
            DialogueChoice(text="Manage Party Composition", target_node_id="house_party"),
            DialogueChoice(text="Leave", target_node_id="house_leave"),
        ],
    ),
    "house_party": DialogueNode(
        id="house_party",
        speaker_name="Rowan",
        speaker_id="rowan",
        text="Let's review who marches in the vanguard and who holds the reserve.",
        action_trigger="OPEN_PARTY_COMPOSITION",
        next_node_id=None,
    ),
    "house_leave": DialogueNode(
        id="house_leave",
        speaker_name="Rowan",
        speaker_id="rowan",
        text="No time to linger while the blighted roots spread south.",
        next_node_id=None,
    ),
}

INNKEEPER_PARTY_NODES: Final[dict[str, DialogueNode]] = {
    "inn_1": DialogueNode(
        id="inn_1",
        speaker_name="Innkeeper",
        speaker_id="elder_tomas",
        text="Welcome traveler! Your companions are resting upstairs. Would you like to rearrange your party?",
        choices=[
            DialogueChoice(text="Manage Party Composition", target_node_id="inn_party"),
            DialogueChoice(text="Not right now", target_node_id="inn_leave"),
        ],
    ),
    "inn_party": DialogueNode(
        id="inn_party",
        speaker_name="Innkeeper",
        speaker_id="elder_tomas",
        text="I'll call everyone down to the common room.",
        action_trigger="OPEN_PARTY_COMPOSITION",
        next_node_id=None,
    ),
    "inn_leave": DialogueNode(
        id="inn_leave",
        speaker_name="Innkeeper",
        speaker_id="elder_tomas",
        text="Safe travels out there.",
        next_node_id=None,
    ),
}

SPECIAL_ENCOUNTER_NODES: Final[dict[str, DialogueNode]] = {
    "special_1": DialogueNode(
        id="special_1",
        speaker_name="Rowan",
        speaker_id="rowan",
        text="I feel something is odd about this pillar...",
        next_node_id="special_2",
    ),
    "special_2": DialogueNode(
        id="special_2",
        speaker_name="Rowan",
        speaker_id="rowan",
        text="What should I do?",
        choices=[
            DialogueChoice(text="Ignore it, we need to hurry deep into the woods.", target_node_id="special_3"),
            DialogueChoice(text="I think I can reach that glowing spiral...", target_node_id="special_4"),
        ],
    ),
    "special_3": DialogueNode(
        id="special_3",
        speaker_name="Rowan",
        speaker_id="rowan",
        text="We will have a look later, we need to hurry and investigate Briarwood.",
        next_node_id=None,
    ),
    "special_4": DialogueNode(
        id="special_4",
        speaker_name="Mandragora Matron",
        speaker_id="mandragora_matron",
        text="RAWWRRRRRRRRR!!!",
        next_node_id="special_melissa_1",
    ),
    "special_melissa_1": DialogueNode(
        id="special_melissa_1",
        speaker_name="Melissa",
        speaker_id="melissa",
        text="Careful! That ancient monolith was keeping it bound—stand back, I'll lend you my Weave magic!",
        next_node_id="special_5",
        action_trigger="UNLOCK_CHAR:melissa",
    ),
    "special_5": DialogueNode(
        id="special_5",
        speaker_name="Melissa",
        speaker_id="melissa",
        text="Well, it seems we will have to fight that first...",
        next_node_id=None,
        action_trigger="START_SPECIAL_COMBAT",
    ),
}

DIALOGUE_REGISTRY: Final[dict[str, DialogueTree]] = {
    "prologue_intro": DialogueTree(
        id="prologue_intro",
        nodes=PROLOGUE_INTRO_NODES,
        start_node_id="intro_1",
    ),
    "elder_tomas": DialogueTree(
        id="elder_tomas",
        nodes=ELDER_TOMAS_NODES,
        start_node_id="elder_1",
    ),
    "rowan_house_inspect": DialogueTree(
        id="rowan_house_inspect",
        nodes=ROWAN_HOUSE_INSPECT_NODES,
        start_node_id="house_1",
    ),
    "innkeeper_party": DialogueTree(
        id="innkeeper_party",
        nodes=INNKEEPER_PARTY_NODES,
        start_node_id="inn_1",
    ),
    "treant_boss": DialogueTree(
        id="treant_boss",
        nodes=TREANT_BOSS_NODES,
        start_node_id="boss_1",
    ),
    "prologue_victory": DialogueTree(
        id="prologue_victory",
        nodes=PROLOGUE_VICTORY_NODES,
        start_node_id="vic_1",
    ),
    "special_encounter": DialogueTree(
        id="special_encounter",
        nodes=SPECIAL_ENCOUNTER_NODES,
        start_node_id="special_1",
    ),
    "elder_tomas_complete": DialogueTree(
        id="elder_tomas_complete",
        nodes={
            "tomas_done_1": DialogueNode(
                id="tomas_done_1",
                speaker_name="Elder Tomas",
                speaker_id="elder",
                text="Rowan! You returned from Briarwood Verge! The dark trembling in the earth has stopped.",
                next_node_id="tomas_done_2",
            ),
            "tomas_done_2": DialogueNode(
                id="tomas_done_2",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="A Corrupted Treant was choking the roots deep in the grove. It won't trouble Oakhaven again.",
                next_node_id="tomas_done_3",
            ),
            "tomas_done_3": DialogueNode(
                id="tomas_done_3",
                speaker_name="Elder Tomas",
                speaker_id="elder",
                text="Oakhaven owes you and your companions a great debt. Take these supplies with our gratitude.",
                next_node_id=None,
            ),
        },
        start_node_id="tomas_done_1",
    ),
    "monolith_discovery": DialogueTree(
        id="monolith_discovery",
        nodes={
            "mono_disc_1": DialogueNode(
                id="mono_disc_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Hold on... do you feel that? A foul energy is pulsing from that ancient monolith ahead.",
                next_node_id="mono_disc_2",
            ),
            "mono_disc_2": DialogueNode(
                id="mono_disc_2",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="We shouldn't leave it unchecked. Let's inspect the monolith closely.",
                next_node_id=None,
            ),
        },
        start_node_id="mono_disc_1",
    ),
    "enter_shop_oakhaven": DialogueTree(
        id="enter_shop_oakhaven",
        nodes={
            "shop_door_1": DialogueNode(
                id="shop_door_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Oakhaven General Goods. The lantern inside is lit. Would you like to step in?",
                choices=[
                    DialogueChoice(text="Enter the shop", target_node_id="shop_enter"),
                    DialogueChoice(text="Stay outside", target_node_id=None),
                ],
            ),
            "shop_enter": DialogueNode(
                id="shop_enter",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="You push open the wooden door and step inside.",
                next_node_id=None,
                action_trigger="ENTER_MAP:shop_interior_oakhaven:320:300",
            ),
        },
        start_node_id="shop_door_1",
    ),
    "oakhaven_shop_open": DialogueTree(
        id="oakhaven_shop_open",
        nodes={
            "shop_greet_1": DialogueNode(
                id="shop_greet_1",
                speaker_name="Shopkeeper",
                speaker_id="elder",
                text="Welcome to Oakhaven General Goods! Fresh poultices, tonics, and travel supplies are ready for trade.",
                choices=[
                    DialogueChoice(text="Browse Wares / Trade", target_node_id="shop_open_ui"),
                    DialogueChoice(text="Leave", target_node_id=None),
                ],
            ),
            "shop_open_ui": DialogueNode(
                id="shop_open_ui",
                speaker_name="Shopkeeper",
                speaker_id="elder",
                text="Take a look at what's on the shelves.",
                action_trigger="OPEN_SHOP:oakhaven_shop",
                next_node_id=None,
            ),
        },
        start_node_id="shop_greet_1",
    ),
    "enter_armory_oakhaven": DialogueTree(
        id="enter_armory_oakhaven",
        nodes={
            "armory_door_1": DialogueNode(
                id="armory_door_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Oakhaven Armory. The heat of the forge radiates from within. Step inside?",
                choices=[
                    DialogueChoice(text="Enter the armory", target_node_id="armory_enter"),
                    DialogueChoice(text="Stay outside", target_node_id=None),
                ],
            ),
            "armory_enter": DialogueNode(
                id="armory_enter",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="You pull open the heavy oak door and step into the armory.",
                next_node_id=None,
                action_trigger="ENTER_MAP:armory_interior_oakhaven:320:300",
            ),
        },
        start_node_id="armory_door_1",
    ),
    "oakhaven_armory_open": DialogueTree(
        id="oakhaven_armory_open",
        nodes={
            "armory_greet_1": DialogueNode(
                id="armory_greet_1",
                speaker_name="Armorer",
                speaker_id="elder",
                text="Fine steel and sturdy mail! My anvil's hot and I've got gear scaled for your company.",
                choices=[
                    DialogueChoice(text="Browse Weapons & Armor", target_node_id="armory_open_ui"),
                    DialogueChoice(text="Leave", target_node_id=None),
                ],
            ),
            "armory_open_ui": DialogueNode(
                id="armory_open_ui",
                speaker_name="Armorer",
                speaker_id="elder",
                text="Let's see what fits your squad.",
                action_trigger="OPEN_SHOP:oakhaven_armory",
                next_node_id=None,
            ),
        },
        start_node_id="armory_greet_1",
    ),
    "alchemist_shop": DialogueTree(
        id="alchemist_shop",
        nodes={
            "alchemist_1": DialogueNode(
                id="alchemist_1",
                speaker_name="Alchemist",
                speaker_id="elder",
                text="Careful with those phials, traveler! My combat tonics and elixirs are ready for sale.",
                choices=[
                    DialogueChoice(text="Browse Tonics & Elixirs", target_node_id="alchemist_open_ui"),
                    DialogueChoice(text="Leave", target_node_id=None),
                ],
            ),
            "alchemist_open_ui": DialogueNode(
                id="alchemist_open_ui",
                speaker_name="Alchemist",
                speaker_id="elder",
                text="Step right up and inspect the tinctures.",
                action_trigger="OPEN_SHOP:oakhaven_alchemist",
                next_node_id=None,
            ),
        },
        start_node_id="alchemist_1",
    ),
    "amberfell_armory_open": DialogueTree(
        id="amberfell_armory_open",
        nodes={
            "aa_1": DialogueNode(
                id="aa_1",
                speaker_name="Forge-Warden Halvar",
                speaker_id="elder",
                text="Pass-grade steel and heavy mail for the northern road. Need an upgrade?",
                choices=[
                    DialogueChoice(text="Browse Weapons & Armor", target_node_id="aa_open"),
                    DialogueChoice(text="Leave", target_node_id=None),
                ],
            ),
            "aa_open": DialogueNode(
                id="aa_open",
                speaker_name="Forge-Warden Halvar",
                speaker_id="elder",
                text="Here's what we've forged.",
                action_trigger="OPEN_SHOP:amberfell_armory",
                next_node_id=None,
            ),
        },
        start_node_id="aa_1",
    ),
    "amberfell_shop_open": DialogueTree(
        id="amberfell_shop_open",
        nodes={
            "as_1": DialogueNode(
                id="as_1",
                speaker_name="Merchant Tomas",
                speaker_id="elder",
                text="Provisions, balms, and tonics for Mire expeditions. What do you need?",
                choices=[
                    DialogueChoice(text="Browse Wares / Trade", target_node_id="as_open"),
                    DialogueChoice(text="Leave", target_node_id=None),
                ],
            ),
            "as_open": DialogueNode(
                id="as_open",
                speaker_name="Merchant Tomas",
                speaker_id="elder",
                text="Take your pick.",
                action_trigger="OPEN_SHOP:amberfell_shop",
                next_node_id=None,
            ),
        },
        start_node_id="as_1",
    ),
    "priory_armory_open": DialogueTree(
        id="priory_armory_open",
        nodes={
            "pa_1": DialogueNode(
                id="pa_1",
                speaker_name="Brother Caedmon",
                speaker_id="elder",
                text="Consecrated blades and bastion plate for the Sunwarden. Shall we outfit your company?",
                choices=[
                    DialogueChoice(text="Browse Weapons & Armor", target_node_id="pa_open"),
                    DialogueChoice(text="Leave", target_node_id=None),
                ],
            ),
            "pa_open": DialogueNode(
                id="pa_open",
                speaker_name="Brother Caedmon",
                speaker_id="elder",
                text="May the Dawn steel serve you well.",
                action_trigger="OPEN_SHOP:priory_armory",
                next_node_id=None,
            ),
        },
        start_node_id="pa_1",
    ),
    "priory_shop_open": DialogueTree(
        id="priory_shop_open",
        nodes={
            "ps_1": DialogueNode(
                id="ps_1",
                speaker_name="Sister Brigid",
                speaker_id="elder",
                text="Restorative salves, incense, and remedies for the road ahead.",
                choices=[
                    DialogueChoice(text="Browse Wares / Trade", target_node_id="ps_open"),
                    DialogueChoice(text="Leave", target_node_id=None),
                ],
            ),
            "ps_open": DialogueNode(
                id="ps_open",
                speaker_name="Sister Brigid",
                speaker_id="elder",
                text="Here is what the dispensary can spare.",
                action_trigger="OPEN_SHOP:priory_shop",
                next_node_id=None,
            ),
        },
        start_node_id="ps_1",
    ),
    "capital_armory_open": DialogueTree(
        id="capital_armory_open",
        nodes={
            "ca_1": DialogueNode(
                id="ca_1",
                speaker_name="Armorer Vance",
                speaker_id="elder",
                text="Royal-grade steel smuggled straight from the old foundry. Ready to gear up?",
                choices=[
                    DialogueChoice(text="Browse Weapons & Armor", target_node_id="ca_open"),
                    DialogueChoice(text="Leave", target_node_id=None),
                ],
            ),
            "ca_open": DialogueNode(
                id="ca_open",
                speaker_name="Armorer Vance",
                speaker_id="elder",
                text="Pick the finest steel you can afford.",
                action_trigger="OPEN_SHOP:capital_armory",
                next_node_id=None,
            ),
        },
        start_node_id="ca_1",
    ),
    "capital_shop_open": DialogueTree(
        id="capital_shop_open",
        nodes={
            "cs_1": DialogueNode(
                id="cs_1",
                speaker_name="Merchant Lyssa",
                speaker_id="elder",
                text="Elixirs, tonics, and supplies for the final push into the Palace.",
                choices=[
                    DialogueChoice(text="Browse Wares / Trade", target_node_id="cs_open"),
                    DialogueChoice(text="Leave", target_node_id=None),
                ],
            ),
            "cs_open": DialogueNode(
                id="cs_open",
                speaker_name="Merchant Lyssa",
                speaker_id="elder",
                text="Stay stocked, Captain.",
                action_trigger="OPEN_SHOP:capital_shop",
                next_node_id=None,
            ),
        },
        start_node_id="cs_1",
    ),
    "enter_inn_oakhaven": DialogueTree(
        id="enter_inn_oakhaven",
        nodes={
            "inn_door_1": DialogueNode(
                id="inn_door_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Oakhaven Tavern & Inn. Warm lantern light and hearthfire glow inside. Step in?",
                choices=[
                    DialogueChoice(text="Enter the inn", target_node_id="inn_enter"),
                    DialogueChoice(text="Stay outside", target_node_id=None),
                ],
            ),
            "inn_enter": DialogueNode(
                id="inn_enter",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="You step inside the cozy tavern.",
                next_node_id=None,
                action_trigger="ENTER_MAP:inn_interior_oakhaven:320:300",
            ),
        },
        start_node_id="inn_door_1",
    ),
    "oakhaven_inn_open": DialogueTree(
        id="oakhaven_inn_open",
        nodes={
            "inn_welcome": DialogueNode(
                id="inn_welcome",
                speaker_name="Bram",
                speaker_id="elder",
                text="Welcome to the Oakhaven Hearth, Captain. A warm hearth and clean straw await, though the woods outside grow darker by the hour.",
                next_node_id="inn_choices",
            ),
            "inn_choices": DialogueNode(
                id="inn_choices",
                speaker_name="Bram",
                speaker_id="elder",
                text="What does your company need tonight?",
                choices=[
                    DialogueChoice(
                        text="Rest for the night (50 Gold)",
                        target_node_id="inn_rest_attempt",
                    ),
                    DialogueChoice(
                        text="Manage Party Roster",
                        target_node_id="inn_party_mgmt",
                    ),
                    DialogueChoice(
                        text="Leave",
                        target_node_id="inn_farewell",
                    ),
                ],
            ),
            "inn_rest_attempt": DialogueNode(
                id="inn_rest_attempt",
                speaker_name="Bram",
                speaker_id="elder",
                text="Let me prepare the hearth and beds for your company...",
                action_trigger="open_inn_rest",
                next_node_id=None,
            ),
            "inn_rest_success": DialogueNode(
                id="inn_rest_success",
                speaker_name="Bram",
                speaker_id="elder",
                text="You rested soundly by the hearth. Your party's HP, MP, and vigor are fully restored.",
                next_node_id="inn_choices",
            ),
            "inn_rest_failure": DialogueNode(
                id="inn_rest_failure",
                speaker_name="Bram",
                speaker_id="elder",
                text="I'd love to offer you the feather beds for free, Captain, but supplies are stretched thin. Come back when you've secured fifty gold.",
                next_node_id="inn_choices",
            ),
            "inn_party_mgmt": DialogueNode(
                id="inn_party_mgmt",
                speaker_name="Bram",
                speaker_id="elder",
                text="Some of our companions are resting by the fire, waiting to swap places when the road gets too heavy.",
                action_trigger="open_party_management",
                next_node_id=None,
            ),
            "inn_farewell": DialogueNode(
                id="inn_farewell",
                speaker_name="Bram",
                speaker_id="elder",
                text="Safe travels through the village, Captain. Keep your blade oiled.",
                next_node_id=None,
            ),
        },
        start_node_id="inn_welcome",
    ),
    "enter_townhall_oakhaven": DialogueTree(
        id="enter_townhall_oakhaven",
        nodes={
            "townhall_door_1": DialogueNode(
                id="townhall_door_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Oakhaven Town Hall. The council chamber doors are shut while Elder Tomas oversees the village perimeter.",
                next_node_id=None,
            ),
        },
        start_node_id="townhall_door_1",
    ),
    "elder_tomas_whispers": DialogueTree(
        id="elder_tomas_whispers",
        nodes=ELDER_TOMAS_WHISPERS_NODES,
        start_node_id="elder_whispers_1",
    ),
    "elder_tomas_whispers_active": DialogueTree(
        id="elder_tomas_whispers_active",
        nodes={
            "whispers_active_1": DialogueNode(
                id="whispers_active_1",
                speaker_name="Elder Tomas",
                speaker_id="elder",
                text="The fissure beneath Briarwood Verge won't wait, Captain. Seal the Blight Font in the Rooted Hollows and return safely.",
                next_node_id=None,
            ),
        },
        start_node_id="whispers_active_1",
    ),
    "elder_tomas_whispers_done": DialogueTree(
        id="elder_tomas_whispers_done",
        nodes={
            "whispers_done_1": DialogueNode(
                id="whispers_done_1",
                speaker_name="Elder Tomas",
                speaker_id="elder",
                text="The tremors have stopped and Oakhaven's wells run clear once again. The valley is safe thanks to you, Captain.",
                next_node_id=None,
            ),
        },
        start_node_id="whispers_done_1",
    ),
    "elder_tomas_whispers_start": DialogueTree(
        id="elder_tomas_whispers_start",
        nodes={
            "whispers_start_1": DialogueNode(
                id="whispers_start_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Look behind the mossy crag—that fissure wasn't here before. Cold spore-laden air is surging up from beneath Briarwood.",
                next_node_id="whispers_start_2",
            ),
            "whispers_start_2": DialogueNode(
                id="whispers_start_2",
                speaker_name="Lyra",
                speaker_id="lyra",
                text="The tremors must be coming from down there. Let's report to Elder Tomas first or prepare before we descend into the Rooted Hollows.",
                next_node_id=None,
            ),
        },
        start_node_id="whispers_start_1",
    ),
    "root_goliath_boss": DialogueTree(
        id="root_goliath_boss",
        nodes={
            "goliath_1": DialogueNode(
                id="goliath_1",
                speaker_name="Root Goliath",
                speaker_id="root_goliath",
                text="THRRRUUMMM... THE ANCIENT WELLSPRINGS BELONG TO THE DEEP BLIGHT...",
                next_node_id="goliath_2",
            ),
            "goliath_2": DialogueNode(
                id="goliath_2",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Stay sharp! Strike with fire and radiant steel—don't let its roots overwhelm us!",
                next_node_id=None,
                action_trigger="START_ROOT_GOLIATH_COMBAT",
            ),
        },
        start_node_id="goliath_1",
    ),
    "seal_blight_font_dialogue": DialogueTree(
        id="seal_blight_font_dialogue",
        nodes={
            "font_1": DialogueNode(
                id="font_1",
                speaker_name="Lyra",
                speaker_id="lyra",
                text="The Blight Font is exposed! Rowan, channel the Sunwarden seal into the fissure while the spores are still stunned!",
                next_node_id="font_2",
            ),
            "font_2": DialogueNode(
                id="font_2",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="By the dawn's ember—be sealed! Wait... embedded in the core is the High Prelate's own seal. Let's report to Elder Tomas at the Town Hall immediately.",
                next_node_id=None,
                action_trigger="SEAL_ROOT_FONT",
            ),
        },
        start_node_id="font_1",
    ),
    "lyra_rescue_dialogue": DialogueTree(
        id="lyra_rescue_dialogue",
        nodes={
            "lyra_res_1": DialogueNode(
                id="lyra_res_1",
                speaker_name="Lyra",
                speaker_id="lyra",
                text="Rowan! Rachel! Thank the light—those roots dragged me beneath the monolith's vines before I could reach the village!",
                next_node_id="lyra_res_2",
            ),
            "lyra_res_2": DialogueNode(
                id="lyra_res_2",
                speaker_name="Rachel",
                speaker_id="rachel",
                text="Are you hurt, Lyra? Elder Tomas and the whole village were worried sick when you didn't return at dawn.",
                next_node_id="lyra_res_3",
            ),
            "lyra_res_3": DialogueNode(
                id="lyra_res_3",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Briarwood is far too dangerous to wander alone now. Stay with us—our party needs your healing.",
                next_node_id="lyra_res_4",
            ),
            "lyra_res_4": DialogueNode(
                id="lyra_res_4",
                speaker_name="Lyra",
                speaker_id="lyra",
                text="You're right. I'll gather my herb satchel and march with you!",
                next_node_id=None,
                action_trigger="UNLOCK_CHAR:lyra",
            ),
        },
        start_node_id="lyra_res_1",
    ),
    "oakhaven_forager_hounds": DialogueTree(
        id="oakhaven_forager_hounds",
        nodes={
            "forager_1": DialogueNode(
                id="forager_1",
                speaker_name="Mira",
                speaker_id="mira",
                text="Oh, Captain Rowan! Thank goodness someone armed is walking past. I've been stuck sitting on this barrel all morning.",
                next_node_id="forager_2",
            ),
            "forager_2": DialogueNode(
                id="forager_2",
                speaker_name="Mira",
                speaker_id="mira",
                text="There's a terrible overpopulation of Bramble Hounds in Briarwood Verge. Every time I try to head into the woods to forage herbs and berries, a pack chases me right back to the village gate!",
                next_node_id="forager_choices",
            ),
            "forager_choices": DialogueNode(
                id="forager_choices",
                speaker_name="Mira",
                speaker_id="mira",
                text="I've scraped together 200 gold and a handful of potions from my pantry. Could your party thin out 10 Bramble Hounds so I can safely go back to gathering?",
                choices=[
                    DialogueChoice(
                        text="We'll defeat 10 Bramble Hounds for you.",
                        target_node_id="forager_accept",
                    ),
                    DialogueChoice(
                        text="Not right now, maybe later.",
                        target_node_id="forager_decline",
                    ),
                ],
            ),
            "forager_accept": DialogueNode(
                id="forager_accept",
                speaker_name="Mira",
                speaker_id="mira",
                text="Bless you! Come find me right here beside the inn once you've cleared out 10 of those Bramble Hounds.",
                next_node_id="forager_accept_rowan",
                action_trigger="START_QUEST:bramble_hound_cull",
            ),
            "forager_accept_rowan": DialogueNode(
                id="forager_accept_rowan",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Stay safe by the inn, Mira. We'll thin out the pack in Briarwood Verge.",
                next_node_id=None,
            ),
            "forager_decline": DialogueNode(
                id="forager_decline",
                speaker_name="Mira",
                speaker_id="mira",
                text="I understand—you have plenty on your plate. I'll be sitting right here if you find the time.",
                next_node_id=None,
            ),
        },
        start_node_id="forager_1",
    ),
    "oakhaven_forager_hounds_active": DialogueTree(
        id="oakhaven_forager_hounds_active",
        nodes={
            "forager_act_1": DialogueNode(
                id="forager_act_1",
                speaker_name="Mira",
                speaker_id="mira",
                text="Any luck thinning out those Bramble Hounds in Briarwood Verge? Until 10 of them are cleared out, I still don't dare take my basket back into the woods.",
                next_node_id=None,
            ),
        },
        start_node_id="forager_act_1",
    ),
    "oakhaven_forager_hounds_turnin": DialogueTree(
        id="oakhaven_forager_hounds_turnin",
        nodes={
            "forager_ti_1": DialogueNode(
                id="forager_ti_1",
                speaker_name="Mira",
                speaker_id="mira",
                text="You really did it! Ten Bramble Hounds down—already the howling along the tree line has quieted!",
                next_node_id="forager_ti_2",
            ),
            "forager_ti_2": DialogueNode(
                id="forager_ti_2",
                speaker_name="Mira",
                speaker_id="mira",
                text="At last I can head back into the forest to gather herbs for Oakhaven. Here, take what I promised—200 gold, two Healing Poultices, and two Mana Draughts!",
                next_node_id="forager_ti_3",
            ),
            "forager_ti_3": DialogueNode(
                id="forager_ti_3",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Keep an eye on the trails, Mira, and stay near the outskirts if more beasts stir.",
                next_node_id=None,
            ),
        },
        start_node_id="forager_ti_1",
    ),
    "oakhaven_forager_hounds_done": DialogueTree(
        id="oakhaven_forager_hounds_done",
        nodes={
            "forager_done_1": DialogueNode(
                id="forager_done_1",
                speaker_name="Mira",
                speaker_id="mira",
                text="Thanks again for clearing out those Bramble Hounds, Captain! My herb baskets are full and the woods feel much calmer.",
                next_node_id=None,
            ),
        },
        start_node_id="forager_done_1",
    ),
    **ACT1_DIALOGUES,
    **ACT2_DIALOGUES,
    **ACT3_DIALOGUES,
    **ACT4_DIALOGUES,
    **ACT5_DIALOGUES,
    **OAKHAVEN_LORE_DIALOGUES,
    **AMBERFELL_LORE_DIALOGUES,
    **SIDEQUEST_W2_DIALOGUES,
    **SIDEQUEST_WORLD_DIALOGUES,
    **BOUNTY_AND_ARENA_DIALOGUES,
}


def get_dialogue_tree(tree_id: str) -> DialogueTree:
    if tree_id not in DIALOGUE_REGISTRY:
        raise ValueError(f"Unknown dialogue tree: '{tree_id}'")
    return DIALOGUE_REGISTRY[tree_id]
