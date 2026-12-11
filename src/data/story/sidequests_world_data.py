"""Living World Sidequests (SQ5-SQ10), Act V Superboss (SQ11), and Epilogue Cameos."""

from __future__ import annotations

from typing import Final

from src.entities.actor import Stats
from src.entities.enemy import EnemyTier
from src.entities.item_models import ItemDefinition, ItemType
from src.systems.dialogue.dialogue_models import DialogueChoice, DialogueNode, DialogueTree
from src.systems.quests.quest_models import (
    ObjectiveType,
    QuestCategory,
    QuestDefinition,
    QuestReward,
    QuestStep,
)

SIDEQUEST_WORLD_QUESTS: Final[dict[str, QuestDefinition]] = {
    "sq5_hunt_briarwood_stalker": QuestDefinition(
        id="sq5_hunt_briarwood_stalker",
        title="Bounty: The Blightmane Alpha",
        category=QuestCategory.SIDE,
        description=(
            "A mutated alpha beast has been stalking travelers along Amberfell Pass South. "
            "Hunt it down and report back to the Amberfell bounty board."
        ),
        auto_start=False,
        steps=(
            QuestStep(
                id="defeat_blightmane_alpha",
                description="Track and defeat the Blightmane Alpha in Amberfell Pass South",
                objective_type=ObjectiveType.KILL_ENEMY,
                target_id="blightmane_alpha",
                required_count=1,
            ),
            QuestStep(
                id="turnin_sq5",
                description="Return to the bounty clerk in Amberfell Town to claim your reward",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="sq5_bounty_turnin",
            ),
        ),
        reward=QuestReward(
            exp=400,
            gold=300,
            items={"frontier_warden_signet": 1},
            flags=("sq5_complete",),
        ),
    ),
    "sq6_hunt_priory_gargoyle": QuestDefinition(
        id="sq6_hunt_priory_gargoyle",
        title="Bounty: The Weeping Spire",
        category=QuestCategory.SIDE,
        description=(
            "A void-animated obsidian gargoyle has sealed off the outer ossuaries in the Priory Catacombs. "
            "Destroy it and report back to the Broken Light Priory quartermaster."
        ),
        auto_start=False,
        steps=(
            QuestStep(
                id="defeat_obsidian_warden",
                description="Defeat the Obsidian Reliquary Warden in Priory Catacombs Upper",
                objective_type=ObjectiveType.KILL_ENEMY,
                target_id="obsidian_reliquary_warden",
                required_count=1,
            ),
            QuestStep(
                id="turnin_sq6",
                description="Report your victory at Broken Light Priory",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="sq6_bounty_turnin",
            ),
        ),
        reward=QuestReward(
            exp=950,
            gold=550,
            items={"sunwarden_aegis_charm": 1},
            flags=("sq6_complete",),
        ),
    ),
    "sq7_hunt_aqueduct_leviathan": QuestDefinition(
        id="sq7_hunt_aqueduct_leviathan",
        title="Bounty: Terror of the Cistern",
        category=QuestCategory.SIDE,
        description=(
            "An abyssal horror lurks in the drained Royal Cistern beneath the capital. "
            "Slay it and report back to the resistance broker in the Safehouse Tavern."
        ),
        auto_start=False,
        steps=(
            QuestStep(
                id="defeat_abyssal_maw",
                description="Defeat the Abyssal Cistern Maw in Capital Aqueducts Cistern",
                objective_type=ObjectiveType.KILL_ENEMY,
                target_id="abyssal_cistern_maw",
                required_count=1,
            ),
            QuestStep(
                id="turnin_sq7",
                description="Claim your bounty at the Capital Safehouse Tavern",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="sq7_bounty_turnin",
            ),
        ),
        reward=QuestReward(
            exp=1500,
            gold=900,
            items={"cistern_starlight_blade": 1},
            flags=("sq7_complete",),
        ),
    ),
    "sq8_oakhaven_letters": QuestDefinition(
        id="sq8_oakhaven_letters",
        title="Letters Across the Blockade",
        category=QuestCategory.SIDE,
        description=(
            "Carry sealed family letters from Amberfell Town across the blockade to Oakhaven Village Main, "
            "and bring word back."
        ),
        auto_start=False,
        steps=(
            QuestStep(
                id="deliver_oakhaven_letters",
                description="Deliver the sealed letters at the Oakhaven Village post",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="sq8_oakhaven_delivery",
            ),
            QuestStep(
                id="turnin_sq8",
                description="Return to the Amberfell messenger with Oakhaven's reply",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="sq8_oakhaven_turnin",
            ),
        ),
        reward=QuestReward(
            exp=350,
            gold=250,
            items={"oakhaven_keepsake_locket": 1, "healing_poultice": 3},
            flags=("sq8_complete",),
        ),
    ),
    "sq9_torn_psalter": QuestDefinition(
        id="sq9_torn_psalter",
        title="Pages of the First Vigil",
        category=QuestCategory.SIDE,
        description=(
            "Three missing folios from the Solar Vigil Tome are kept in the Lyceum Courtyard archive. "
            "Compare them with Melissa and Sister Valora, then return to Broken Light Priory."
        ),
        auto_start=False,
        steps=(
            QuestStep(
                id="verify_lyceum_pages",
                description="Inspect the First Vigil folios at the Lyceum Courtyard lectern",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="sq9_lyceum_comparison",
            ),
            QuestStep(
                id="turnin_sq9",
                description="Bring the verified folios back to the Priory archivist",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="sq9_psalter_turnin",
            ),
        ),
        reward=QuestReward(
            exp=800,
            gold=400,
            items={"sunweave_diadem": 1},
            flags=("sq9_complete",),
        ),
    ),
    "sq10_lanterns_of_the_lower_ward": QuestDefinition(
        id="sq10_lanterns_of_the_lower_ward",
        title="Lanterns Before the Dawn",
        category=QuestCategory.SIDE,
        description=(
            "Relight the three solar ward lanterns across the Capital Lower District to guide civilians "
            "to shelter before the palace assault."
        ),
        auto_start=False,
        steps=(
            QuestStep(
                id="light_lower_ward_lanterns",
                description="Light all 3 solar ward lanterns in the Capital Lower District",
                objective_type=ObjectiveType.FLAG_SET,
                target_id="sq10_lanterns_lit",
            ),
            QuestStep(
                id="turnin_sq10",
                description="Report back to the Lower Ward watchman in the Safehouse Tavern",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="sq10_lanterns_turnin",
            ),
        ),
        reward=QuestReward(
            exp=1200,
            gold=600,
            items={"dawnfire_lantern_charm": 1},
            flags=("sq10_complete",),
        ),
    ),
    "sq11_echo_of_the_first_star": QuestDefinition(
        id="sq11_echo_of_the_first_star",
        title="Echo of the First Star",
        category=QuestCategory.SIDE,
        description=(
            "A shattered astrolabe at the Void Nexus Core Gate reveals the Sunken Sunwarden Observatory. "
            "Align the three celestial orreries and silence the ancient Echo of the First Star."
        ),
        auto_start=False,
        steps=(
            QuestStep(
                id="enter_sunken_observatory",
                description="Enter the Sunken Observatory Gallery east of the Core Gate",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="sunken_observatory_entry",
            ),
            QuestStep(
                id="align_celestial_orreries",
                description="Align all 3 celestial orreries in the Observatory Gallery",
                objective_type=ObjectiveType.FLAG_SET,
                target_id="sq11_orrery_aligned",
            ),
            QuestStep(
                id="enter_first_star_sanctum",
                description="Ascend north into the First Star Sanctum",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="sunken_observatory_sanctum",
            ),
            QuestStep(
                id="defeat_echo_first_star",
                description="Defeat the Echo of the First Star",
                objective_type=ObjectiveType.KILL_ENEMY,
                target_id="echo_of_the_first_star",
                required_count=1,
            ),
            QuestStep(
                id="claim_first_star_relics",
                description="Claim the Sunwarden relics from the First Star Mirror Altar",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="sq11_first_star_aftermath",
            ),
        ),
        reward=QuestReward(
            exp=4000,
            gold=2500,
            items={"first_star_blade": 1, "crown_of_the_first_dawn": 1},
            flags=("sq11_complete",),
        ),
    ),
}

SIDEQUEST_WORLD_ITEMS: Final[dict[str, ItemDefinition]] = {
    "frontier_warden_signet": ItemDefinition(
        id="frontier_warden_signet",
        name="Frontier Warden Signet",
        description="Silver signet awarded to Amberfell's sharpest bounty hunters.",
        item_type=ItemType.ACCESSORY,
        value=240,
        stat_bonus=Stats(attack=4, speed=4, crit_chance=0.05),
    ),
    "sunwarden_aegis_charm": ItemDefinition(
        id="sunwarden_aegis_charm",
        name="Sunwarden Aegis Charm",
        description="Consecrated brass talisman recovered from the Priory ossuaries.",
        item_type=ItemType.ACCESSORY,
        value=360,
        stat_bonus=Stats(defense=8, magic_defense=8, max_hp=30),
    ),
    "cistern_starlight_blade": ItemDefinition(
        id="cistern_starlight_blade",
        name="Cistern Starlight Blade",
        description="Runed sabre salvaged from the flooded Royal Cistern.",
        item_type=ItemType.WEAPON,
        value=520,
        stat_bonus=Stats(attack=22, magic_attack=8, crit_chance=0.05),
    ),
    "oakhaven_keepsake_locket": ItemDefinition(
        id="oakhaven_keepsake_locket",
        name="Oakhaven Keepsake Locket",
        description="Warm brass locket carried across the blockade as a token of hope.",
        item_type=ItemType.ACCESSORY,
        value=180,
        stat_bonus=Stats(max_hp=25, magic_defense=4),
    ),
    "sunweave_diadem": ItemDefinition(
        id="sunweave_diadem",
        name="Sunweave Diadem",
        description="Golden-thread circlet uniting Sunwarden prayer with Lyceum leycraft.",
        item_type=ItemType.ACCESSORY,
        value=350,
        stat_bonus=Stats(magic_attack=8, max_mp=15, magic_defense=6),
    ),
    "dawnfire_lantern_charm": ItemDefinition(
        id="dawnfire_lantern_charm",
        name="Dawnfire Lantern Charm",
        description="Miniature solar lantern radiating steady warmth through the darkest siege.",
        item_type=ItemType.ACCESSORY,
        value=460,
        stat_bonus=Stats(max_hp=15, max_mp=15, defense=6, magic_defense=6),
    ),
    "first_star_blade": ItemDefinition(
        id="first_star_blade",
        name="First Star Blade",
        description="Forged from fallen starlight by the First Sunwardens to sever astral immortals.",
        item_type=ItemType.WEAPON,
        value=1200,
        stat_bonus=Stats(attack=34, magic_attack=16, crit_chance=0.12),
    ),
    "crown_of_the_first_dawn": ItemDefinition(
        id="crown_of_the_first_dawn",
        name="Crown of the First Dawn",
        description="Ancient solar diadem radiating unmatched resilience and swiftness.",
        item_type=ItemType.ACCESSORY,
        value=1500,
        stat_bonus=Stats(max_hp=45, max_mp=25, defense=12, magic_defense=12, speed=5),
    ),
}

SIDEQUEST_WORLD_ENEMIES: Final[dict[str, dict]] = {
    "blightmane_alpha": {
        "name": "Blightmane Alpha",
        "tier": EnemyTier.ELITE,
        "level": 8,
        "max_hp": 380,
        "stats": Stats(
            max_hp=380,
            max_mp=50,
            attack=29,
            defense=16,
            magic_attack=15,
            magic_defense=12,
            speed=18,
            crit_chance=0.10,
        ),
        "weaknesses": ["FIRE", "HOLY"],
        "resistances": ["EARTH"],
        "abilities": ["basic_attack", "venomous_lash", "briar_thorn"],
        "exp_reward": 260,
        "gold_reward": 180,
        "loot_drops": [("healing_poultice", 0.80)],
        "growth_per_level": Stats(max_hp=26, max_mp=5, attack=4, defense=2, magic_attack=2, magic_defense=2, speed=2, crit_chance=0.004),
    },
    "obsidian_reliquary_warden": {
        "name": "Obsidian Reliquary Warden",
        "tier": EnemyTier.ELITE,
        "level": 15,
        "max_hp": 780,
        "stats": Stats(
            max_hp=780,
            max_mp=80,
            attack=40,
            defense=30,
            magic_attack=28,
            magic_defense=26,
            speed=13,
            crit_chance=0.07,
        ),
        "weaknesses": ["EARTH", "HOLY"],
        "resistances": ["DARK"],
        "abilities": ["basic_attack", "shield_slam", "withering_pollen"],
        "exp_reward": 520,
        "gold_reward": 350,
        "loot_drops": [("elixir_of_dawn", 0.60)],
        "growth_per_level": Stats(max_hp=38, max_mp=6, attack=5, defense=4, magic_attack=3, magic_defense=3, speed=1, crit_chance=0.003),
    },
    "abyssal_cistern_maw": {
        "name": "Abyssal Cistern Maw",
        "tier": EnemyTier.ELITE,
        "level": 21,
        "max_hp": 1250,
        "stats": Stats(
            max_hp=1250,
            max_mp=110,
            attack=52,
            defense=34,
            magic_attack=46,
            magic_defense=34,
            speed=18,
            crit_chance=0.09,
        ),
        "weaknesses": ["FIRE", "HOLY"],
        "resistances": ["FROST"],
        "abilities": ["basic_attack", "spore_burst", "nightshade_miasma"],
        "exp_reward": 820,
        "gold_reward": 550,
        "loot_drops": [("elixir_of_dawn", 0.85)],
        "growth_per_level": Stats(max_hp=48, max_mp=8, attack=6, defense=4, magic_attack=5, magic_defense=4, speed=2, crit_chance=0.004),
    },
    "echo_of_the_first_star": {
        "name": "Echo of the First Star",
        "tier": EnemyTier.BOSS,
        "level": 30,
        "max_hp": 2650,
        "stats": Stats(
            max_hp=2650,
            max_mp=240,
            attack=68,
            defense=44,
            magic_attack=74,
            magic_defense=46,
            speed=24,
            crit_chance=0.14,
        ),
        "weaknesses": ["HOLY", "PHYSICAL"],
        "resistances": ["DARK"],
        "abilities": ["basic_attack", "withering_pollen", "leyline_cannon", "encore_crescendo", "shrapnel_barrage"],
        "exp_reward": 2000,
        "gold_reward": 1500,
        "loot_drops": [("elixir_of_dawn", 1.0)],
        "growth_per_level": Stats(max_hp=70, max_mp=12, attack=7, defense=5, magic_attack=7, magic_defense=5, speed=2, crit_chance=0.005),
    },
}

SIDEQUEST_WORLD_DIALOGUES: Final[dict[str, DialogueTree]] = {
    # SQ5
    "sq5_bounty_intro": DialogueTree(
        id="sq5_bounty_intro",
        nodes={
            "sq5_1": DialogueNode(
                id="sq5_1",
                speaker_name="Bounty Clerk",
                speaker_id="elder",
                text="There's a fresh posting from Amberfell Pass South: a mutated Blightmane Alpha is ambushing supply wagons.",
                choices=[
                    DialogueChoice(text="Accept the Blightmane Alpha bounty", target_node_id="sq5_accept_1"),
                    DialogueChoice(text="Not right now", target_node_id=None),
                ],
            ),
            "sq5_accept_1": DialogueNode(
                id="sq5_accept_1",
                speaker_name="Bounty Clerk",
                speaker_id="elder",
                text="Watch its claws—it moves fast along the southern ridge.",
                next_node_id="sq5_accept_2",
                action_trigger="SET_FLAG:sq5_started",
            ),
            "sq5_accept_2": DialogueNode(
                id="sq5_accept_2",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="We'll track it down in Amberfell Pass South.",
                next_node_id=None,
                action_trigger="START_QUEST:sq5_hunt_briarwood_stalker",
            ),
        },
        start_node_id="sq5_1",
    ),
    "sq5_blightmane_encounter": DialogueTree(
        id="sq5_blightmane_encounter",
        nodes={
            "sq5_be_1": DialogueNode(
                id="sq5_be_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="There's the Blightmane Alpha! Weapons ready!",
                next_node_id=None,
                action_trigger="START_COMBAT:blightmane_alpha:rotting_woodwose",
            ),
        },
        start_node_id="sq5_be_1",
    ),
    "sq5_bounty_turnin": DialogueTree(
        id="sq5_bounty_turnin",
        nodes={
            "sq5_ti_1": DialogueNode(
                id="sq5_ti_1",
                speaker_name="Bounty Clerk",
                speaker_id="elder",
                text="The Blightmane Alpha is slain? Remarkable! Here's your coin and the Frontier Warden Signet.",
                next_node_id=None,
            ),
        },
        start_node_id="sq5_ti_1",
    ),
    # SQ6
    "sq6_bounty_intro": DialogueTree(
        id="sq6_bounty_intro",
        nodes={
            "sq6_1": DialogueNode(
                id="sq6_1",
                speaker_name="Priory Quartermaster",
                speaker_id="elder",
                text="An obsidian gargoyle animated by void ash is blocking the side ossuary in the Priory Catacombs.",
                choices=[
                    DialogueChoice(text="We'll clear the Weeping Spire", target_node_id="sq6_accept_1"),
                    DialogueChoice(text="Later", target_node_id=None),
                ],
            ),
            "sq6_accept_1": DialogueNode(
                id="sq6_accept_1",
                speaker_name="Priory Quartermaster",
                speaker_id="elder",
                text="May dawn's light steady your arms.",
                next_node_id="sq6_accept_2",
                action_trigger="SET_FLAG:sq6_started",
            ),
            "sq6_accept_2": DialogueNode(
                id="sq6_accept_2",
                speaker_name="Sister Valora",
                speaker_id="valora",
                text="Let us put that restless stone to rest.",
                next_node_id=None,
                action_trigger="START_QUEST:sq6_hunt_priory_gargoyle",
            ),
        },
        start_node_id="sq6_1",
    ),
    "sq6_warden_encounter": DialogueTree(
        id="sq6_warden_encounter",
        nodes={
            "sq6_we_1": DialogueNode(
                id="sq6_we_1",
                speaker_name="Sister Valora",
                speaker_id="valora",
                text="The Obsidian Reliquary Warden awakens! Stand fast!",
                next_node_id=None,
                action_trigger="START_COMBAT:obsidian_reliquary_warden:belltower_gargoyle",
            ),
        },
        start_node_id="sq6_we_1",
    ),
    "sq6_bounty_turnin": DialogueTree(
        id="sq6_bounty_turnin",
        nodes={
            "sq6_ti_1": DialogueNode(
                id="sq6_ti_1",
                speaker_name="Priory Quartermaster",
                speaker_id="elder",
                text="The ossuaries are safe again. Please accept this Sunwarden Aegis Charm.",
                next_node_id=None,
            ),
        },
        start_node_id="sq6_ti_1",
    ),
    # SQ7
    "sq7_bounty_intro": DialogueTree(
        id="sq7_bounty_intro",
        nodes={
            "sq7_1": DialogueNode(
                id="sq7_1",
                speaker_name="Resistance Broker",
                speaker_id="elder",
                text="Scouts spotted an abyssal beast lurking in the Royal Cistern beneath the aqueducts. Interested in a high-stakes bounty?",
                choices=[
                    DialogueChoice(text="Accept the Cistern bounty", target_node_id="sq7_accept_1"),
                    DialogueChoice(text="Not yet", target_node_id=None),
                ],
            ),
            "sq7_accept_1": DialogueNode(
                id="sq7_accept_1",
                speaker_name="Resistance Broker",
                speaker_id="elder",
                text="Bring steel and fire—that thing feeds on dark water.",
                next_node_id="sq7_accept_2",
                action_trigger="SET_FLAG:sq7_started",
            ),
            "sq7_accept_2": DialogueNode(
                id="sq7_accept_2",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="We'll clear the cistern.",
                next_node_id=None,
                action_trigger="START_QUEST:sq7_hunt_aqueduct_leviathan",
            ),
        },
        start_node_id="sq7_1",
    ),
    "sq7_maw_encounter": DialogueTree(
        id="sq7_maw_encounter",
        nodes={
            "sq7_me_1": DialogueNode(
                id="sq7_me_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="The Abyssal Cistern Maw surfaces from the blackwater! Strike!",
                next_node_id=None,
                action_trigger="START_COMBAT:abyssal_cistern_maw:drowned_skulls",
            ),
        },
        start_node_id="sq7_me_1",
    ),
    "sq7_bounty_turnin": DialogueTree(
        id="sq7_bounty_turnin",
        nodes={
            "sq7_ti_1": DialogueNode(
                id="sq7_ti_1",
                speaker_name="Resistance Broker",
                speaker_id="elder",
                text="You actually felled the Cistern Maw! Here's your payout and the Cistern Starlight Blade.",
                next_node_id=None,
            ),
        },
        start_node_id="sq7_ti_1",
    ),
    # SQ8
    "sq8_oakhaven_intro": DialogueTree(
        id="sq8_oakhaven_intro",
        nodes={
            "sq8_1": DialogueNode(
                id="sq8_1",
                speaker_name="Amberfell Messenger",
                speaker_id="elder",
                text="Families here haven't heard from Oakhaven since the Council sealed the pass. Could you carry these letters back?",
                choices=[
                    DialogueChoice(text="We'll deliver the letters to Oakhaven", target_node_id="sq8_accept_1"),
                    DialogueChoice(text="Maybe later", target_node_id=None),
                ],
            ),
            "sq8_accept_1": DialogueNode(
                id="sq8_accept_1",
                speaker_name="Amberfell Messenger",
                speaker_id="elder",
                text="Thank you! Leave them at the village post in Oakhaven Village Main.",
                next_node_id="sq8_accept_2",
                action_trigger="SET_FLAG:sq8_started",
            ),
            "sq8_accept_2": DialogueNode(
                id="sq8_accept_2",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="If Caelen's tunnel is open, we can cross in no time.",
                next_node_id=None,
                action_trigger="START_QUEST:sq8_oakhaven_letters",
            ),
        },
        start_node_id="sq8_1",
    ),
    "sq8_oakhaven_delivery": DialogueTree(
        id="sq8_oakhaven_delivery",
        nodes={
            "sq8_d_1": DialogueNode(
                id="sq8_d_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="You place the Amberfell letters in Oakhaven's postbox and collect the villagers' replies.",
                next_node_id=None,
                action_trigger="SET_FLAG:sq8_letters_delivered",
            ),
        },
        start_node_id="sq8_d_1",
    ),
    "sq8_oakhaven_turnin": DialogueTree(
        id="sq8_oakhaven_turnin",
        nodes={
            "sq8_t_1": DialogueNode(
                id="sq8_t_1",
                speaker_name="Amberfell Messenger",
                speaker_id="elder",
                text="Everyone in Oakhaven is safe! Take this keepsake locket and poultices with our gratitude.",
                next_node_id=None,
            ),
        },
        start_node_id="sq8_t_1",
    ),
    # SQ9
    "sq9_psalter_intro": DialogueTree(
        id="sq9_psalter_intro",
        nodes={
            "sq9_1": DialogueNode(
                id="sq9_1",
                speaker_name="Priory Archivist",
                speaker_id="valora",
                text="Three folios are missing from the Solar Vigil Tome—transferred centuries ago to the Lyceum Courtyard archive.",
                choices=[
                    DialogueChoice(text="We'll inspect the Lyceum folios", target_node_id="sq9_accept_1"),
                    DialogueChoice(text="Later", target_node_id=None),
                ],
            ),
            "sq9_accept_1": DialogueNode(
                id="sq9_accept_1",
                speaker_name="Priory Archivist",
                speaker_id="valora",
                text="Check the eastern lectern in the Lyceum Courtyard.",
                next_node_id="sq9_accept_2",
                action_trigger="SET_FLAG:sq9_started",
            ),
            "sq9_accept_2": DialogueNode(
                id="sq9_accept_2",
                speaker_name="Melissa",
                speaker_id="melissa",
                text="Let's compare the old Sunwarden verses with our ley-line texts.",
                next_node_id=None,
                action_trigger="START_QUEST:sq9_torn_psalter",
            ),
        },
        start_node_id="sq9_1",
    ),
    "sq9_lyceum_comparison": DialogueTree(
        id="sq9_lyceum_comparison",
        nodes={
            "sq9_c_1": DialogueNode(
                id="sq9_c_1",
                speaker_name="Melissa",
                speaker_id="melissa",
                text="Look at these marginalia—the First Sunwardens and the Lyceum founders worked hand in hand!",
                next_node_id="sq9_c_2",
            ),
            "sq9_c_2": DialogueNode(
                id="sq9_c_2",
                speaker_name="Sister Valora",
                speaker_id="valora",
                text="Faith and knowledge were never meant to be enemies. Let's bring these copies back to the Priory.",
                next_node_id=None,
                action_trigger="SET_FLAG:sq9_pages_verified",
            ),
        },
        start_node_id="sq9_c_1",
    ),
    "sq9_psalter_turnin": DialogueTree(
        id="sq9_psalter_turnin",
        nodes={
            "sq9_t_1": DialogueNode(
                id="sq9_t_1",
                speaker_name="Priory Archivist",
                speaker_id="valora",
                text="The Solar Vigil Tome is whole again! Please accept this Sunweave Diadem.",
                next_node_id=None,
            ),
        },
        start_node_id="sq9_t_1",
    ),
    # SQ10
    "sq10_lanterns_intro": DialogueTree(
        id="sq10_lanterns_intro",
        nodes={
            "sq10_1": DialogueNode(
                id="sq10_1",
                speaker_name="Lower Ward Watchman",
                speaker_id="elder",
                text="Before the palace assault begins, we need the three solar ward lanterns lit in the Lower District so civilians can reach shelter.",
                choices=[
                    DialogueChoice(text="We'll light the 3 ward lanterns", target_node_id="sq10_accept_1"),
                    DialogueChoice(text="Not right now", target_node_id=None),
                ],
            ),
            "sq10_accept_1": DialogueNode(
                id="sq10_accept_1",
                speaker_name="Lower Ward Watchman",
                speaker_id="elder",
                text="Thank you. Strike each solar lantern post around the Lower District.",
                next_node_id="sq10_accept_2",
                action_trigger="SET_FLAG:sq10_started",
            ),
            "sq10_accept_2": DialogueNode(
                id="sq10_accept_2",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Three lanterns—we'll have them burning bright in moments.",
                next_node_id=None,
                action_trigger="START_QUEST:sq10_lanterns_of_the_lower_ward",
            ),
        },
        start_node_id="sq10_1",
    ),
    "sq10_lantern_1_dlg": DialogueTree(
        id="sq10_lantern_1_dlg",
        nodes={
            "sq10_l1": DialogueNode(
                id="sq10_l1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="First solar ward lantern lit. Warm amber light spills across the cobblestones.",
                next_node_id=None,
                action_trigger="PUZZLE_NODE:sq10_lantern_1:sq10_lantern_:3:sq10_lanterns_lit",
            ),
        },
        start_node_id="sq10_l1",
    ),
    "sq10_lantern_2_dlg": DialogueTree(
        id="sq10_lantern_2_dlg",
        nodes={
            "sq10_l2": DialogueNode(
                id="sq10_l2",
                speaker_name="Lyra",
                speaker_id="lyra",
                text="Second ward lantern lit. One more to guide the whole ward.",
                next_node_id=None,
                action_trigger="PUZZLE_NODE:sq10_lantern_2:sq10_lantern_:3:sq10_lanterns_lit",
            ),
        },
        start_node_id="sq10_l2",
    ),
    "sq10_lantern_3_dlg": DialogueTree(
        id="sq10_lantern_3_dlg",
        nodes={
            "sq10_l3": DialogueNode(
                id="sq10_l3",
                speaker_name="Rachel",
                speaker_id="rachel",
                text="All three ward lanterns are blazing! The streets to the safehouse are clear.",
                next_node_id=None,
                action_trigger="PUZZLE_NODE:sq10_lantern_3:sq10_lantern_:3:sq10_lanterns_lit",
            ),
        },
        start_node_id="sq10_l3",
    ),
    "sq10_lanterns_turnin": DialogueTree(
        id="sq10_lanterns_turnin",
        nodes={
            "sq10_t_1": DialogueNode(
                id="sq10_t_1",
                speaker_name="Lower Ward Watchman",
                speaker_id="elder",
                text="Every family in the district made it inside safely. Take this Dawnfire Lantern Charm—and come back alive.",
                next_node_id="sq10_t_2",
            ),
            "sq10_t_2": DialogueNode(
                id="sq10_t_2",
                speaker_name="Jack",
                speaker_id="jack",
                text="When this is over, Lyra... we're planting a real garden where none of these shadows can reach.",
                next_node_id="sq10_t_3",
            ),
            "sq10_t_3": DialogueNode(
                id="sq10_t_3",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Dawn's almost here, everyone. Let's finish this together.",
                next_node_id=None,
            ),
        },
        start_node_id="sq10_t_1",
    ),
    # SQ11 — Superboss
    "sq11_astrolabe_intro": DialogueTree(
        id="sq11_astrolabe_intro",
        nodes={
            "sq11_1": DialogueNode(
                id="sq11_1",
                speaker_name="Melissa",
                speaker_id="melissa",
                text="This shattered starlight astrolabe reacts to Rowan's bloodline! It's unsealing a hidden corridor east—the Sunken Sunwarden Observatory.",
                choices=[
                    DialogueChoice(text="Unseal the Sunken Observatory", target_node_id="sq11_accept_1"),
                    DialogueChoice(text="Leave it sealed for now", target_node_id=None),
                ],
            ),
            "sq11_accept_1": DialogueNode(
                id="sq11_accept_1",
                speaker_name="Melissa",
                speaker_id="melissa",
                text="Be warned—whatever the First Sunwardens locked inside is far older than Vaelor.",
                next_node_id="sq11_accept_2",
                action_trigger="SET_FLAG:sq11_observatory_unlocked",
            ),
            "sq11_accept_2": DialogueNode(
                id="sq11_accept_2",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Then let's silence it before the final battle.",
                next_node_id=None,
                action_trigger="START_QUEST:sq11_echo_of_the_first_star",
            ),
        },
        start_node_id="sq11_1",
    ),
    "sq11_observatory_locked": DialogueTree(
        id="sq11_observatory_locked",
        nodes={
            "sq11_ol_1": DialogueNode(
                id="sq11_ol_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="An ancient seal blocks the eastern passage. Inspect the Starlight Astrolabe nearby.",
                next_node_id=None,
            ),
        },
        start_node_id="sq11_ol_1",
    ),
    "sq11_sanctum_sealed": DialogueTree(
        id="sq11_sanctum_sealed",
        nodes={
            "sq11_ss_1": DialogueNode(
                id="sq11_ss_1",
                speaker_name="Melissa",
                speaker_id="melissa",
                text="All three celestial orreries in the gallery must be aligned before the First Star Sanctum opens.",
                next_node_id=None,
            ),
        },
        start_node_id="sq11_ss_1",
    ),
    "sq11_orrery_1_dlg": DialogueTree(
        id="sq11_orrery_1_dlg",
        nodes={
            "sq11_o1": DialogueNode(
                id="sq11_o1",
                speaker_name="Melissa",
                speaker_id="melissa",
                text="First celestial orrery aligned to the Dawn Zenith.",
                next_node_id=None,
                action_trigger="PUZZLE_NODE:sq11_orrery_1:sq11_orrery_:3:sq11_orrery_aligned",
            ),
        },
        start_node_id="sq11_o1",
    ),
    "sq11_orrery_2_dlg": DialogueTree(
        id="sq11_orrery_2_dlg",
        nodes={
            "sq11_o2": DialogueNode(
                id="sq11_o2",
                speaker_name="Melissa",
                speaker_id="melissa",
                text="Second celestial orrery aligned to the Sunwarden Meridian.",
                next_node_id=None,
                action_trigger="PUZZLE_NODE:sq11_orrery_2:sq11_orrery_:3:sq11_orrery_aligned",
            ),
        },
        start_node_id="sq11_o2",
    ),
    "sq11_orrery_3_dlg": DialogueTree(
        id="sq11_orrery_3_dlg",
        nodes={
            "sq11_o3": DialogueNode(
                id="sq11_o3",
                speaker_name="Melissa",
                speaker_id="melissa",
                text="Third celestial orrery aligned! The northern gate to the First Star Sanctum is open!",
                next_node_id=None,
                action_trigger="PUZZLE_NODE:sq11_orrery_3:sq11_orrery_:3:sq11_orrery_aligned",
            ),
        },
        start_node_id="sq11_o3",
    ),
    "sq11_echo_boss_encounter": DialogueTree(
        id="sq11_echo_boss_encounter",
        nodes={
            "sq11_eb_1": DialogueNode(
                id="sq11_eb_1",
                speaker_name="Echo of the First Star",
                speaker_id="echo_of_the_first_star",
                text="A THOUSAND WINTERS... AND STILL THE SUNWARDEN BLOOD RETURNS. TEST YOUR DAWN AGAINST STARLIGHT!",
                next_node_id=None,
                action_trigger="START_COMBAT:echo_of_the_first_star:celestial_hermit,stareater_wisp",
            ),
        },
        start_node_id="sq11_eb_1",
    ),
    "sq11_first_star_aftermath": DialogueTree(
        id="sq11_first_star_aftermath",
        nodes={
            "sq11_fa_1": DialogueNode(
                id="sq11_fa_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="The Echo fades into quiet starlight. Resting upon the mirror altar are the First Star Blade and the Crown of the First Dawn.",
                next_node_id=None,
            ),
        },
        start_node_id="sq11_fa_1",
    ),
    # Epilogue Wave 2 Cameos + SQ11 Tribute
    "epilogue_wave2_caelen": DialogueTree(
        id="epilogue_wave2_caelen",
        nodes={
            "ew2_c1": DialogueNode(
                id="ew2_c1",
                speaker_name="Caelen",
                speaker_id="caelen",
                text="The frontier pass is open and honest folk walk the highroad again. Need a scout on the royal payroll, Your Majesty?",
                next_node_id=None,
            ),
        },
        start_node_id="ew2_c1",
    ),
    "epilogue_wave2_goran": DialogueTree(
        id="epilogue_wave2_goran",
        nodes={
            "ew2_g1": DialogueNode(
                id="ew2_g1",
                speaker_name="Goran",
                speaker_id="goran",
                text="Deepforge's anvils are hammering plowshares and royal shields alike now. Long live King Rowan!",
                next_node_id=None,
            ),
        },
        start_node_id="ew2_g1",
    ),
    "epilogue_wave2_thaddeus": DialogueTree(
        id="epilogue_wave2_thaddeus",
        nodes={
            "ew2_t1": DialogueNode(
                id="ew2_t1",
                speaker_name="Thaddeus",
                speaker_id="thaddeus",
                text="Zero blight spores, pure leyline illumination! Wait until you see my peace-time streetlamps for the Capital!",
                next_node_id=None,
            ),
        },
        start_node_id="ew2_t1",
    ),
    "epilogue_wave2_zephyr": DialogueTree(
        id="epilogue_wave2_zephyr",
        nodes={
            "ew2_z1": DialogueNode(
                id="ew2_z1",
                speaker_name="Zephyr",
                speaker_id="zephyr",
                text="\"From Briarwood's ash to the Golden Throne, they shattered the night and made dawn their own!\" Still workshopping the chorus, Your Grace!",
                next_node_id=None,
            ),
        },
        start_node_id="ew2_z1",
    ),
    "epilogue_wave2_unrecruited": DialogueTree(
        id="epilogue_wave2_unrecruited",
        nodes={
            "ew2_u1": DialogueNode(
                id="ew2_u1",
                speaker_name="Royal Herald",
                speaker_id="elder",
                text="Citizens and provincial envoys fill the Coronation Hall, cheering for the new Dawn of Aethelgard!",
                next_node_id=None,
            ),
        },
        start_node_id="ew2_u1",
    ),
    "epilogue_first_star_tribute": DialogueTree(
        id="epilogue_first_star_tribute",
        nodes={
            "efst_1": DialogueNode(
                id="efst_1",
                speaker_name="Elder Tomas",
                speaker_id="elder",
                text="Word reached even Oakhaven—you silenced the Echo of the First Star itself before facing Vaelor. Aethelgard's skies have never shone clearer, Rowan!",
                next_node_id=None,
            ),
        },
        start_node_id="efst_1",
    ),
}
