"""Act I Closure (MQ3: The Seal in the Ashes) — quests, dialogues, and enemies."""

from __future__ import annotations

from typing import Final

from src.entities.actor import Stats
from src.entities.enemy import EnemyTier
from src.systems.dialogue.dialogue_models import DialogueChoice, DialogueNode, DialogueTree
from src.systems.quests.quest_models import (
    ObjectiveType,
    QuestCategory,
    QuestDefinition,
    QuestReward,
    QuestStep,
)

ACT1_QUESTS: Final[dict[str, QuestDefinition]] = {
    "the_seal_in_the_ashes": QuestDefinition(
        id="the_seal_in_the_ashes",
        title="The Seal in the Ashes",
        category=QuestCategory.MAIN,
        description=(
            "You uncovered the High Prelate's crest inside the Rooted Hollows' Blight Font. "
            "Report to Elder Tomas in Oakhaven Town Hall and break through the Council blockade at Amberfell Pass."
        ),
        auto_start=True,
        prereq_quests=("whispers_in_the_roots",),
        steps=(
            QuestStep(
                id="enter_townhall",
                description="Enter Oakhaven Town Hall to confer with Elder Tomas",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="townhall_interior_oakhaven",
            ),
            QuestStep(
                id="briefing_corin",
                description="Speak with Elder Tomas and the wounded messenger inside the Town Hall",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="townhall_war_council",
            ),
            QuestStep(
                id="enter_amberfell_pass",
                description="Take the western gate out of Oakhaven Village Main into Amberfell Pass South",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="amberfell_pass_south",
            ),
            QuestStep(
                id="defeat_captain_varrick",
                description="Defeat Captain Varrick's Council blockade in Amberfell Pass",
                objective_type=ObjectiveType.KILL_ENEMY,
                target_id="council_captain_varrick",
                required_count=1,
            ),
            QuestStep(
                id="reach_valley_overlook",
                description="Cross the bridge to Amberfell Pass North",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="amberfell_pass_north",
            ),
            QuestStep(
                id="overlook_camp_scene",
                description="Inspect the broken Sunwarden shrine at the Valley Overlook",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="amberfell_overlook_scene",
            ),
        ),
        reward=QuestReward(
            exp=350,
            gold=400,
            items={"vanguard_bastion_armor": 1, "elixir_of_dawn": 2},
            flags=("act1_complete", "amberfell_route_open"),
        ),
    ),
}

ACT1_DIALOGUES: Final[dict[str, DialogueTree]] = {
    "enter_townhall_oakhaven_open": DialogueTree(
        id="enter_townhall_oakhaven_open",
        nodes={
            "th_door_1": DialogueNode(
                id="th_door_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Elder Tomas unbarred the Town Hall doors for an emergency council. Step inside?",
                choices=[
                    DialogueChoice(text="Enter Oakhaven Town Hall", target_node_id="th_enter"),
                    DialogueChoice(text="Stay outside", target_node_id=None),
                ],
            ),
            "th_enter": DialogueNode(
                id="th_enter",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="You push open the oak doors and step into the council hall.",
                next_node_id=None,
                action_trigger="ENTER_MAP:townhall_interior_oakhaven:320:290",
            ),
        },
        start_node_id="th_door_1",
    ),
    "townhall_war_council": DialogueTree(
        id="townhall_war_council",
        nodes={
            "twc_1": DialogueNode(
                id="twc_1",
                speaker_name="Elder Tomas",
                speaker_id="elder",
                text="Captain Rowan, look upon what dragged itself across our northern ridge an hour ago—Corin, a courier out of Amberfell.",
                next_node_id="twc_2",
            ),
            "twc_2": DialogueNode(
                id="twc_2",
                speaker_name="Corin",
                speaker_id="corin",
                text="Captain... the High King is dead. Royal Counselor Vaelor Thorne declared a kingdom-wide quarantine and sealed every mountain pass.",
                next_node_id="twc_3",
            ),
            "twc_3": DialogueNode(
                id="twc_3",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Dead? And we pulled the High Prelate's own seal out of the Blight Font beneath Briarwood. This rot isn't an accident—they're feeding it.",
                next_node_id="twc_4",
            ),
            "twc_4": DialogueNode(
                id="twc_4",
                speaker_name="Rachel",
                speaker_id="rachel",
                text="Three seasons ago in the border wilds, you barely survived their ambush. Now they mean to lock this whole valley behind steel until the roots swallow it.",
                next_node_id="twc_5",
            ),
            "twc_5": DialogueNode(
                id="twc_5",
                speaker_name="Melissa",
                speaker_id="melissa",
                text="If the Council is behind those seals, our only hope of answers lies at the Lyceum and the inland cities—beyond Amberfell Pass.",
                next_node_id="twc_6",
            ),
            "twc_6": DialogueNode(
                id="twc_6",
                speaker_name="Elder Tomas",
                speaker_id="elder",
                text="I've unlocked the western gate of Oakhaven Village Main for you. Break through the blockade, Sunwardens, and uncover the truth.",
                next_node_id=None,
                action_trigger="SET_FLAG:oakhaven_north_unlocked",
            ),
        },
        start_node_id="twc_1",
    ),
    "townhall_war_council_after": DialogueTree(
        id="townhall_war_council_after",
        nodes={
            "twca_1": DialogueNode(
                id="twca_1",
                speaker_name="Corin",
                speaker_id="corin",
                text="My ribs still ache from crossing the ridge, Captain, but Elder Tomas has me patched up. Don't let Vaelor Thorne's quarantine bury the truth.",
                next_node_id="twca_2",
            ),
            "twca_2": DialogueNode(
                id="twca_2",
                speaker_name="Elder Tomas",
                speaker_id="elder",
                text="Oakhaven will hold the valley while you march west through Amberfell Pass. May the dawn watch over every Sunwarden in your company.",
                next_node_id=None,
            ),
        },
        start_node_id="twca_1",
    ),
    "oakhaven_north_locked": DialogueTree(
        id="oakhaven_north_locked",
        nodes={
            "onl_1": DialogueNode(
                id="onl_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="The western gate toward Amberfell Pass is barred. We should speak with Elder Tomas in the Town Hall after sealing the Rooted Hollows first.",
                next_node_id=None,
            ),
        },
        start_node_id="onl_1",
    ),
    "oakhaven_north_gate": DialogueTree(
        id="oakhaven_north_gate",
        nodes={
            "ong_1": DialogueNode(
                id="ong_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="The northern pass leads up into Amberfell Gorge. Once we cross, there may be no turning back soon. Head out?",
                choices=[
                    DialogueChoice(text="March into Amberfell Pass", target_node_id="ong_go"),
                    DialogueChoice(text="Prepare in Oakhaven first", target_node_id=None),
                ],
            ),
            "ong_go": DialogueNode(
                id="ong_go",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Stay sharp, everyone. Keep your weapons within reach.",
                next_node_id=None,
                action_trigger="CHECK_OAKHAVEN_PARTY:amberfell_pass_south:160:620",
            ),
        },
        start_node_id="ong_1",
    ),
    "pass_refugee_warning": DialogueTree(
        id="pass_refugee_warning",
        nodes={
            "prw_1": DialogueNode(
                id="prw_1",
                speaker_name="Trapped Traveler",
                speaker_id="elder",
                text="Turn back, travelers! Council troops locked the iron gate up northwest under Captain Varrick. Anyone trying to leave Oakhaven is arrested—or cut down on sight.",
                next_node_id=None,
            ),
        },
        start_node_id="prw_1",
    ),
    "royal_decree_sign": DialogueTree(
        id="royal_decree_sign",
        nodes={
            "rds_1": DialogueNode(
                id="rds_1",
                speaker_name="Royal Decree",
                speaker_id="rowan",
                text="\"By order of Royal Counselor Vaelor Thorne: Following the King's passing, Oakhaven Valley is placed under indefinite quarantine. Lethal force is authorized against violators.\"",
                next_node_id=None,
            ),
        },
        start_node_id="rds_1",
    ),
    "varrick_boss_encounter": DialogueTree(
        id="varrick_boss_encounter",
        nodes={
            "vbe_1": DialogueNode(
                id="vbe_1",
                speaker_name="Captain Varrick",
                speaker_id="varrick",
                text="Halt right there! Exiled Captain Rowan—my orders from Counselor Thorne's own hand are absolute. Not a single Sunwarden leaves this valley alive!",
                next_node_id="vbe_2",
            ),
            "vbe_2": DialogueNode(
                id="vbe_2",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="You're just a soldier following dirty ink, Varrick. Stand aside, or we'll cut our way through your barricade!",
                next_node_id="vbe_3",
            ),
            "vbe_3": DialogueNode(
                id="vbe_3",
                speaker_name="Captain Varrick",
                speaker_id="varrick",
                text="Lancers—form up! Cut them down for the Regency!",
                next_node_id=None,
                action_trigger="START_COMBAT:council_captain_varrick:council_halberdier,council_halberdier",
            ),
        },
        start_node_id="vbe_1",
    ),
    "amberfell_bridge_locked": DialogueTree(
        id="amberfell_bridge_locked",
        nodes={
            "abl_1": DialogueNode(
                id="abl_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Captain Varrick's barricade blocks the northern gate. We have to defeat his detachment first.",
                next_node_id=None,
            ),
        },
        start_node_id="abl_1",
    ),
    "amberfell_overlook_scene": DialogueTree(
        id="amberfell_overlook_scene",
        nodes={
            "aos_1": DialogueNode(
                id="aos_1",
                speaker_name="Rachel",
                speaker_id="rachel",
                text="Hold still, Rowan—let me bind that shoulder before the cold settles in. You still throw yourself in front of every blade.",
                next_node_id="aos_2",
            ),
            "aos_2": DialogueNode(
                id="aos_2",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="When you pulled me out of the border mire three seasons ago, I swore nothing would part us. Still holding me to that oath?",
                next_node_id="aos_3",
            ),
            "aos_3": DialogueNode(
                id="aos_3",
                speaker_name="Rachel",
                speaker_id="rachel",
                text="To the very end, Captain. Even if we have to march straight into the High Capital to keep it.",
                next_node_id="aos_4",
            ),
            "aos_4": DialogueNode(
                id="aos_4",
                speaker_name="Melissa",
                speaker_id="melissa",
                text="Look at the western horizon past the shrine... Do you see that faint violet shimmer in the sky? That isn't dawn light—something is thinning the veil over the inner kingdom.",
                next_node_id="aos_5",
            ),
            "aos_5": DialogueNode(
                id="aos_5",
                speaker_name="Lyra",
                speaker_id="lyra",
                text="The Sunwarden shrine's warmth still lingers here. Rest a moment—then Amberfell awaits west down the ridge.",
                next_node_id=None,
                action_trigger="HEAL_PARTY",
            ),
        },
        start_node_id="aos_1",
    ),
    "amberfell_milepost_sign": DialogueTree(
        id="amberfell_milepost_sign",
        nodes={
            "ams_1": DialogueNode(
                id="ams_1",
                speaker_name="Milestone",
                speaker_id="rowan",
                text="\"West: Amberfell — 2 Leagues  |  High Capital — 14 Leagues.\"",
                next_node_id=None,
            ),
        },
        start_node_id="ams_1",
    ),
}

ACT1_ENEMIES: Final[dict[str, dict]] = {
    "rotting_woodwose": {
        "name": "Rotting Woodwose",
        "tier": EnemyTier.MINION,
        "level": 6,
        "max_hp": 115,
        "stats": Stats(
            max_hp=115,
            max_mp=35,
            attack=24,
            defense=14,
            magic_attack=14,
            magic_defense=12,
            speed=11,
            crit_chance=0.06,
        ),
        "weaknesses": ["FIRE", "HOLY"],
        "resistances": ["EARTH"],
        "abilities": ["briar_thorn", "basic_attack"],
        "exp_reward": 65,
        "gold_reward": 45,
        "loot_drops": [("healing_poultice", 0.45), ("frontier_scrap_iron", 0.50)],
        "growth_per_level": Stats(max_hp=16, max_mp=4, attack=3, defense=2, magic_attack=2, magic_defense=2, speed=1, crit_chance=0.003),
    },
    "council_halberdier": {
        "name": "Council Lancer",
        "tier": EnemyTier.MINION,
        "level": 6,
        "max_hp": 125,
        "stats": Stats(
            max_hp=125,
            max_mp=25,
            attack=26,
            defense=16,
            magic_attack=8,
            magic_defense=11,
            speed=13,
            crit_chance=0.07,
        ),
        "weaknesses": ["FIRE", "DARK"],
        "resistances": ["PHYSICAL"],
        "abilities": ["shield_slam", "basic_attack"],
        "exp_reward": 70,
        "gold_reward": 55,
        "loot_drops": [("healing_poultice", 0.35), ("frontier_scrap_iron", 0.50)],
        "growth_per_level": Stats(max_hp=18, max_mp=3, attack=3, defense=2, magic_attack=1, magic_defense=2, speed=1, crit_chance=0.004),
    },
    "council_crossbowman": {
        "name": "Council Scout",
        "tier": EnemyTier.MINION,
        "level": 6,
        "max_hp": 95,
        "stats": Stats(
            max_hp=95,
            max_mp=30,
            attack=28,
            defense=10,
            magic_attack=8,
            magic_defense=11,
            speed=16,
            crit_chance=0.12,
        ),
        "weaknesses": ["FIRE", "PHYSICAL"],
        "resistances": [],
        "abilities": ["aimed_shot", "piercing_arrow", "basic_attack"],
        "exp_reward": 68,
        "gold_reward": 52,
        "loot_drops": [("mana_draught", 0.35), ("frontier_scrap_iron", 0.50)],
        "growth_per_level": Stats(max_hp=14, max_mp=3, attack=4, defense=1, magic_attack=1, magic_defense=1, speed=2, crit_chance=0.005),
    },
    "verdant_abomination": {
        "name": "Verdant Abomination",
        "tier": EnemyTier.ELITE,
        "level": 8,
        "max_hp": 250,
        "stats": Stats(
            max_hp=250,
            max_mp=60,
            attack=31,
            defense=18,
            magic_attack=22,
            magic_defense=16,
            speed=12,
            crit_chance=0.08,
        ),
        "weaknesses": ["FIRE", "HOLY"],
        "resistances": ["EARTH", "PHYSICAL"],
        "abilities": ["root_slam", "spore_burst", "briar_thorn"],
        "exp_reward": 145,
        "gold_reward": 110,
        "loot_drops": [("panacea_herbs", 0.80), ("elixir_of_dawn", 0.35), ("frontier_scrap_iron", 0.50)],
        "growth_per_level": Stats(max_hp=32, max_mp=6, attack=4, defense=2, magic_attack=3, magic_defense=2, speed=1, crit_chance=0.004),
    },
    "council_captain_varrick": {
        "name": "Captain Varrick",
        "description": "A disciplined human officer enforcing the Royal Council's blockade at Amberfell Pass.",
        "tier": EnemyTier.BOSS,
        "level": 9,
        "max_hp": 480,
        "stats": Stats(
            max_hp=480,
            max_mp=80,
            attack=36,
            defense=22,
            magic_attack=12,
            magic_defense=16,
            speed=15,
            crit_chance=0.10,
        ),
        "weaknesses": ["DARK", "FIRE"],
        "resistances": ["PHYSICAL"],
        "abilities": ["shield_slam", "aegis_bash", "rally_guard", "basic_attack"],
        "exp_reward": 240,
        "gold_reward": 250,
        "loot_drops": [("elixir_of_dawn", 1.0)],
        "growth_per_level": Stats(max_hp=48, max_mp=8, attack=4, defense=3, magic_attack=1, magic_defense=2, speed=1, crit_chance=0.005),
    },
}
