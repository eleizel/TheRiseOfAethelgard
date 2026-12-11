"""Wave 2 Companion Recruitment Sidequests (SQ1-SQ4) — quests, dialogues, items, and enemies."""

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

SIDEQUEST_W2_QUESTS: Final[dict[str, QuestDefinition]] = {
    "sq1_smuggler_tunnels": QuestDefinition(
        id="sq1_smuggler_tunnels",
        title="Shadows Under the Pass",
        category=QuestCategory.SIDE,
        description=(
            "A wounded smuggler in Amberfell warned that Caelen's crew is pinned down inside the "
            "hidden tunnels beneath the pass. Clear the blockade to rescue Caelen and open a shortcut to Oakhaven."
        ),
        auto_start=False,
        steps=(
            QuestStep(
                id="enter_smuggler_tunnels",
                description="Descend into Smuggler's Pass via the eastern cellar hatch in Amberfell",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="smuggler_tunnels_pass",
            ),
            QuestStep(
                id="defeat_flayed_duelist",
                description="Defeat The Flayed Duelist cornering Caelen's smugglers",
                objective_type=ObjectiveType.KILL_ENEMY,
                target_id="flayed_duelist",
                required_count=1,
            ),
            QuestStep(
                id="recruit_caelen",
                description="Speak with Caelen in Smuggler's Pass to recruit him",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="sq1_caelen_recruit",
            ),
        ),
        reward=QuestReward(
            exp=350,
            gold=250,
            items={"shadowweave_cloak": 1},
            flags=("sq1_complete",),
        ),
    ),
    "sq2_deepforge_vein": QuestDefinition(
        id="sq2_deepforge_vein",
        title="Fire in the Deep Vein",
        category=QuestCategory.SIDE,
        description=(
            "Veteran miner Goran warns at the Golden Stag Inn that Council diggers breached a sealed "
            "magma vein beneath the Deepforge Mines. Purge the molten horrors and rescue the trapped miners."
        ),
        auto_start=False,
        steps=(
            QuestStep(
                id="enter_deepforge_mines",
                description="Enter Deepforge Mines west of Amberfell Town",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="deepforge_mines_entry",
            ),
            QuestStep(
                id="enter_molten_heart",
                description="Press deeper west into the Deepforge Molten Heart",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="deepforge_molten_heart",
            ),
            QuestStep(
                id="defeat_molten_sovereign",
                description="Defeat The Molten Sovereign at the colossal anvil",
                objective_type=ObjectiveType.KILL_ENEMY,
                target_id="molten_sovereign",
                required_count=1,
            ),
            QuestStep(
                id="recruit_goran",
                description="Speak with Goran in the Molten Heart to recruit him",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="sq2_goran_recruit",
            ),
        ),
        reward=QuestReward(
            exp=600,
            gold=400,
            items={"emberforged_greataxe": 1},
            flags=("sq2_complete",),
        ),
    ),
    "sq3_runaway_experiment": QuestDefinition(
        id="sq3_runaway_experiment",
        title="The Runaway Experiment",
        category=QuestCategory.SIDE,
        description=(
            "Eccentric inventor Thaddeus lost control of his ley-coil workshop west of the Lyceum. "
            "Stabilize both crystal coils and shut down his rogue Brass Tyrant prototype."
        ),
        auto_start=False,
        steps=(
            QuestStep(
                id="enter_thaddeus_workshop",
                description="Enter Thaddeus' Ley Workshop west of the Lyceum Courtyard",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="thaddeus_workshop_ruins",
            ),
            QuestStep(
                id="stabilize_ley_coils",
                description="Stabilize both unstable crystal coils in the workshop",
                objective_type=ObjectiveType.FLAG_SET,
                target_id="sq3_coils_stabilized",
            ),
            QuestStep(
                id="defeat_brass_tyrant",
                description="Defeat the rogue Brass Tyrant Mk. IV",
                objective_type=ObjectiveType.KILL_ENEMY,
                target_id="brass_tyrant_mk4",
                required_count=1,
            ),
            QuestStep(
                id="recruit_thaddeus",
                description="Speak with Thaddeus in the workshop to recruit him",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="sq3_thaddeus_recruit",
            ),
        ),
        reward=QuestReward(
            exp=750,
            gold=450,
            items={"leyline_capacitor": 1},
            flags=("sq3_complete",),
        ),
    ),
    "sq4_phantom_regent_ballad": QuestDefinition(
        id="sq4_phantom_regent_ballad",
        title="The Ballad of the Phantom Regent",
        category=QuestCategory.SIDE,
        description=(
            "Steppe minstrel Zephyr is besieged at the Highroad Waystation west of Lindenbrook after "
            "composing a satire exposing Vaelor's bribes. Break the crimson ambush and recover his lute."
        ),
        auto_start=False,
        steps=(
            QuestStep(
                id="enter_highroad_inn",
                description="Travel west from Lindenbrook to Highroad Waystation",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="highroad_waystation_inn",
            ),
            QuestStep(
                id="defeat_blood_god_avatar",
                description="Defeat the Crimson Pact Avatar summoned behind the waystation",
                objective_type=ObjectiveType.KILL_ENEMY,
                target_id="blood_god_avatar",
                required_count=1,
            ),
            QuestStep(
                id="recruit_zephyr",
                description="Speak with Zephyr at the waystation to recruit him",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="sq4_zephyr_recruit",
            ),
        ),
        reward=QuestReward(
            exp=1100,
            gold=650,
            items={"steppe_songbow": 1},
            flags=("sq4_complete",),
        ),
    ),
}

SIDEQUEST_W2_ITEMS: Final[dict[str, ItemDefinition]] = {
    "shadowweave_cloak": ItemDefinition(
        id="shadowweave_cloak",
        name="Shadowweave Cloak",
        description="Darkened frontier mantle stitched by Caelen's smugglers for silent passage.",
        item_type=ItemType.ARMOR,
        value=220,
        stat_bonus=Stats(defense=11, speed=6, crit_chance=0.06),
    ),
    "emberforged_greataxe": ItemDefinition(
        id="emberforged_greataxe",
        name="Emberforged Greataxe",
        description="Colossal Deepforge battleaxe tempered in etheric magma.",
        item_type=ItemType.WEAPON,
        value=320,
        stat_bonus=Stats(attack=24, max_hp=30, crit_chance=0.06),
    ),
    "leyline_capacitor": ItemDefinition(
        id="leyline_capacitor",
        name="Leyline Capacitor",
        description="Precision brass-and-quartz condenser amplifying spell output and mana reserves.",
        item_type=ItemType.ACCESSORY,
        value=340,
        stat_bonus=Stats(magic_attack=12, max_mp=35, speed=4),
    ),
    "steppe_songbow": ItemDefinition(
        id="steppe_songbow",
        name="Steppe Songbow",
        description="Resonant horn-and-ash recurve bow whose string hums in harmony with battle hymns.",
        item_type=ItemType.WEAPON,
        value=440,
        stat_bonus=Stats(attack=26, magic_attack=10, speed=8, crit_chance=0.10),
    ),
}

SIDEQUEST_W2_ENEMIES: Final[dict[str, dict]] = {
    "flayed_duelist": {
        "name": "The Flayed Duelist",
        "tier": EnemyTier.BOSS,
        "level": 7,
        "max_hp": 340,
        "stats": Stats(
            max_hp=340,
            max_mp=60,
            attack=27,
            defense=14,
            magic_attack=16,
            magic_defense=12,
            speed=18,
            crit_chance=0.12,
        ),
        "weaknesses": ["HOLY", "EARTH"],
        "resistances": ["DARK"],
        "abilities": ["basic_attack", "venomous_lash", "shadow_step"],
        "exp_reward": 240,
        "gold_reward": 180,
        "loot_drops": [("panacea_herbs", 0.75)],
        "growth_per_level": Stats(max_hp=24, max_mp=6, attack=4, defense=2, magic_attack=2, magic_defense=2, speed=2, crit_chance=0.004),
    },
    "slag_homunculus": {
        "name": "Slag Homunculus",
        "tier": EnemyTier.MINION,
        "level": 9,
        "max_hp": 165,
        "stats": Stats(
            max_hp=165,
            max_mp=35,
            attack=24,
            defense=16,
            magic_attack=18,
            magic_defense=12,
            speed=12,
            crit_chance=0.05,
        ),
        "weaknesses": ["FROST"],
        "resistances": ["FIRE"],
        "abilities": ["basic_attack", "flame_lance"],
        "exp_reward": 85,
        "gold_reward": 55,
        "loot_drops": [("healing_poultice", 0.45)],
        "growth_per_level": Stats(max_hp=18, max_mp=4, attack=3, defense=2, magic_attack=2, magic_defense=2, speed=1, crit_chance=0.003),
    },
    "furnace_warden": {
        "name": "Furnace Warden",
        "tier": EnemyTier.ELITE,
        "level": 10,
        "max_hp": 290,
        "stats": Stats(
            max_hp=290,
            max_mp=50,
            attack=30,
            defense=21,
            magic_attack=20,
            magic_defense=16,
            speed=11,
            crit_chance=0.06,
        ),
        "weaknesses": ["FROST", "EARTH"],
        "resistances": ["FIRE"],
        "abilities": ["basic_attack", "flame_lance", "shield_slam"],
        "exp_reward": 160,
        "gold_reward": 110,
        "loot_drops": [("elixir_of_dawn", 0.35)],
        "growth_per_level": Stats(max_hp=24, max_mp=5, attack=4, defense=3, magic_attack=3, magic_defense=2, speed=1, crit_chance=0.003),
    },
    "ironforge_tyrant": {
        "name": "Ironforge Tyrant",
        "tier": EnemyTier.ELITE,
        "level": 11,
        "max_hp": 360,
        "stats": Stats(
            max_hp=360,
            max_mp=60,
            attack=34,
            defense=24,
            magic_attack=22,
            magic_defense=18,
            speed=12,
            crit_chance=0.07,
        ),
        "weaknesses": ["FROST"],
        "resistances": ["FIRE", "PHYSICAL"],
        "abilities": ["basic_attack", "earthshatter_blow", "molten_rampage"],
        "exp_reward": 210,
        "gold_reward": 140,
        "loot_drops": [("elixir_of_dawn", 0.45)],
        "growth_per_level": Stats(max_hp=28, max_mp=6, attack=4, defense=3, magic_attack=3, magic_defense=2, speed=1, crit_chance=0.003),
    },
    "molten_sovereign": {
        "name": "The Molten Sovereign",
        "tier": EnemyTier.BOSS,
        "level": 11,
        "max_hp": 620,
        "stats": Stats(
            max_hp=620,
            max_mp=90,
            attack=38,
            defense=24,
            magic_attack=32,
            magic_defense=20,
            speed=14,
            crit_chance=0.09,
        ),
        "weaknesses": ["FROST", "EARTH"],
        "resistances": ["FIRE"],
        "abilities": ["basic_attack", "molten_rampage", "earthshatter_blow", "flame_lance"],
        "exp_reward": 420,
        "gold_reward": 300,
        "loot_drops": [("elixir_of_dawn", 1.0)],
        "growth_per_level": Stats(max_hp=36, max_mp=8, attack=5, defense=3, magic_attack=4, magic_defense=3, speed=2, crit_chance=0.004),
    },
    "brass_tyrant_mk4": {
        "name": "Brass Tyrant Mk. IV",
        "tier": EnemyTier.BOSS,
        "level": 13,
        "max_hp": 740,
        "stats": Stats(
            max_hp=740,
            max_mp=100,
            attack=40,
            defense=26,
            magic_attack=34,
            magic_defense=22,
            speed=15,
            crit_chance=0.09,
        ),
        "weaknesses": ["FROST", "DARK"],
        "resistances": ["FIRE"],
        "abilities": ["basic_attack", "clockwork_turret", "pyro_flask", "shrapnel_barrage"],
        "exp_reward": 500,
        "gold_reward": 350,
        "loot_drops": [("mana_draught", 1.0)],
        "growth_per_level": Stats(max_hp=40, max_mp=8, attack=5, defense=3, magic_attack=4, magic_defense=3, speed=2, crit_chance=0.004),
    },
    "blood_god_avatar": {
        "name": "Crimson Pact Avatar",
        "tier": EnemyTier.BOSS,
        "level": 16,
        "max_hp": 1050,
        "stats": Stats(
            max_hp=1050,
            max_mp=120,
            attack=46,
            defense=28,
            magic_attack=44,
            magic_defense=28,
            speed=19,
            crit_chance=0.11,
        ),
        "weaknesses": ["HOLY", "FROST"],
        "resistances": ["DARK"],
        "abilities": ["basic_attack", "venomous_lash", "nightshade_miasma", "withering_pollen"],
        "exp_reward": 750,
        "gold_reward": 500,
        "loot_drops": [("elixir_of_dawn", 1.0)],
        "growth_per_level": Stats(max_hp=46, max_mp=10, attack=5, defense=3, magic_attack=5, magic_defense=3, speed=2, crit_chance=0.004),
    },
}

SIDEQUEST_W2_DIALOGUES: Final[dict[str, DialogueTree]] = {
    # SQ1 — Caelen
    "sq1_courier_intro": DialogueTree(
        id="sq1_courier_intro",
        nodes={
            "sq1_1": DialogueNode(
                id="sq1_1",
                speaker_name="Injured Smuggler",
                speaker_id="elder",
                text="Hey—you look like fighters! Caelen's crew was guiding Oakhaven families through the old pass tunnels when a Council assassin cut us off!",
                choices=[
                    DialogueChoice(text="Where is the tunnel entrance?", target_node_id="sq1_accept_1"),
                    DialogueChoice(text="Not right now.", target_node_id=None),
                ],
            ),
            "sq1_accept_1": DialogueNode(
                id="sq1_accept_1",
                speaker_name="Injured Smuggler",
                speaker_id="elder",
                text="Just east of the blacksmith shop—the iron door besides it. I've unlocked it for you. Please bright Caelen back.",
                next_node_id="sq1_accept_2",
                action_trigger="SET_FLAG:sq1_started",
            ),
            "sq1_accept_2": DialogueNode(
                id="sq1_accept_2",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Hold on. We'll clear the Smuggler's Pass and bring Caelen out.",
                next_node_id=None,
                action_trigger="START_QUEST:sq1_smuggler_tunnels",
            ),
        },
        start_node_id="sq1_1",
    ),
    "sq1_hatch_locked": DialogueTree(
        id="sq1_hatch_locked",
        nodes={
            "sq1_hl_1": DialogueNode(
                id="sq1_hl_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="A heavy iron cellar hatch. The injured smuggler nearby probably has the key.",
                next_node_id=None,
            ),
        },
        start_node_id="sq1_hl_1",
    ),
    "sq1_oakhaven_exit_locked": DialogueTree(
        id="sq1_oakhaven_exit_locked",
        nodes={
            "sq1_oel_1": DialogueNode(
                id="sq1_oel_1",
                speaker_name="Caelen",
                speaker_id="caelen",
                text="That ladder leads straight back to Oakhaven, but we can't unbar it until the Flayed Duelist is dealt with!",
                next_node_id=None,
            ),
        },
        start_node_id="sq1_oel_1",
    ),
    "sq1_oakhaven_hatch_locked": DialogueTree(
        id="sq1_oakhaven_hatch_locked",
        nodes={
            "sq1_ohl_1": DialogueNode(
                id="sq1_ohl_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="A rusted cellar grate bolted from underneath. Someone on the Amberfell side would know where it leads.",
                next_node_id=None,
            ),
        },
        start_node_id="sq1_ohl_1",
    ),
    "sq1_flayed_duelist_boss": DialogueTree(
        id="sq1_flayed_duelist_boss",
        nodes={
            "sq1_fdb_1": DialogueNode(
                id="sq1_fdb_1",
                speaker_name="The Flayed Duelist",
                speaker_id="rowan",
                text="No smugglers leave this tunnel breathing. Step into the lantern light and bleed for the Regency!",
                next_node_id=None,
                action_trigger="START_COMBAT:flayed_duelist:council_halberdier,crypt_lurker",
            ),
        },
        start_node_id="sq1_fdb_1",
    ),
    "sq1_caelen_recruit": DialogueTree(
        id="sq1_caelen_recruit",
        nodes={
            "sq1_cr_1": DialogueNode(
                id="sq1_cr_1",
                speaker_name="Caelen",
                speaker_id="caelen",
                text="Clean bladework! You just saved half of Oakhaven's lifeline—and opened our secret passage straight back to the village.",
                next_node_id="sq1_cr_2",
            ),
            "sq1_cr_2": DialogueNode(
                id="sq1_cr_2",
                speaker_name="Caelen",
                speaker_id="caelen",
                text="The name's Caelen. If you're taking the fight to the Council, count my daggers in.",
                next_node_id=None,
                action_trigger="UNLOCK_CHAR:caelen",
            ),
        },
        start_node_id="sq1_cr_1",
    ),
    # SQ2 — Goran
    "sq2_goran_inn_intro": DialogueTree(
        id="sq2_goran_inn_intro",
        nodes={
            "sq2_1": DialogueNode(
                id="sq2_1",
                speaker_name="Goran",
                speaker_id="goran",
                text="Listen up! Council overseers forced my crew to bore into the sealed Deepforge vein west of town. Magma beasts poured out—and half my miners are still down there!",
                choices=[
                    DialogueChoice(text="We'll help you clear Deepforge Mines.", target_node_id="sq2_accept_1"),
                    DialogueChoice(text="Maybe later.", target_node_id=None),
                ],
            ),
            "sq2_accept_1": DialogueNode(
                id="sq2_accept_1",
                speaker_name="Goran",
                speaker_id="goran",
                text="Good! I'll unlock the western mine gate and meet you inside the Molten Heart.",
                next_node_id="sq2_accept_2",
                action_trigger="SET_FLAG:sq2_started",
            ),
            "sq2_accept_2": DialogueNode(
                id="sq2_accept_2",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Head west out of Amberfell Town—we're right behind you, Goran.",
                next_node_id=None,
                action_trigger="START_QUEST:sq2_deepforge_vein",
            ),
        },
        start_node_id="sq2_1",
    ),
    "sq2_mines_locked": DialogueTree(
        id="sq2_mines_locked",
        nodes={
            "sq2_ml_1": DialogueNode(
                id="sq2_ml_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="The western gate to Deepforge Mines is chained shut. Check inside the Golden Stag Inn if anyone knows the way.",
                next_node_id=None,
            ),
        },
        start_node_id="sq2_ml_1",
    ),
    "sq2_molten_sovereign_boss": DialogueTree(
        id="sq2_molten_sovereign_boss",
        nodes={
            "sq2_msb_1": DialogueNode(
                id="sq2_msb_1",
                speaker_name="Goran",
                speaker_id="goran",
                text="By the anvil—that's the Molten Sovereign! Bring frost or steel, and shatter it!",
                next_node_id=None,
                action_trigger="START_COMBAT:molten_sovereign:slag_homunculus,furnace_warden",
            ),
        },
        start_node_id="sq2_msb_1",
    ),
    "sq2_goran_recruit": DialogueTree(
        id="sq2_goran_recruit",
        nodes={
            "sq2_gr_1": DialogueNode(
                id="sq2_gr_1",
                speaker_name="Goran",
                speaker_id="goran",
                text="Ha! The Sovereign's cooled to slag, and the miners are safe. Take this emberforged greataxe—and take me with you!",
                next_node_id=None,
                action_trigger="UNLOCK_CHAR:goran",
            ),
        },
        start_node_id="sq2_gr_1",
    ),
    # SQ3 — Thaddeus
    "sq3_thaddeus_intro": DialogueTree(
        id="sq3_thaddeus_intro",
        nodes={
            "sq3_1": DialogueNode(
                id="sq3_1",
                speaker_name="Thaddeus",
                speaker_id="thaddeus",
                text="Aha! Sunwardens! My ley-workshop just west of the courtyard overloaded while distilling Root Blight countermeasures. My Brass Tyrant Mk. IV went completely haywire!",
                choices=[
                    DialogueChoice(text="We'll stabilize your workshop.", target_node_id="sq3_accept_1"),
                    DialogueChoice(text="Stay safe for now.", target_node_id=None),
                ],
            ),
            "sq3_accept_1": DialogueNode(
                id="sq3_accept_1",
                speaker_name="Thaddeus",
                speaker_id="thaddeus",
                text="Splendid! I've unlatched the western ruin gate. Remember—stabilize both crystal coils before tackling the Tyrant!",
                next_node_id="sq3_accept_2",
                action_trigger="SET_FLAG:sq3_started",
            ),
            "sq3_accept_2": DialogueNode(
                id="sq3_accept_2",
                speaker_name="Melissa",
                speaker_id="melissa",
                text="Two ley coils and a runaway automaton. Let's make it quick.",
                next_node_id=None,
                action_trigger="START_QUEST:sq3_runaway_experiment",
            ),
        },
        start_node_id="sq3_1",
    ),
    "sq3_workshop_locked": DialogueTree(
        id="sq3_workshop_locked",
        nodes={
            "sq3_wl_1": DialogueNode(
                id="sq3_wl_1",
                speaker_name="Melissa",
                speaker_id="melissa",
                text="That side gate leads to Thaddeus' Ley Workshop. Speak with him in the courtyard first.",
                next_node_id=None,
            ),
        },
        start_node_id="sq3_wl_1",
    ),
    "sq3_coil_a_dlg": DialogueTree(
        id="sq3_coil_a_dlg",
        nodes={
            "sq3_ca_1": DialogueNode(
                id="sq3_ca_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="You vent the excess ether from the northern crystal coil. Its frantic humming drops to a steady glow.",
                next_node_id=None,
                action_trigger="PUZZLE_NODE:sq3_coil_a:sq3_coil_:2:sq3_coils_stabilized",
            ),
        },
        start_node_id="sq3_ca_1",
    ),
    "sq3_coil_b_dlg": DialogueTree(
        id="sq3_coil_b_dlg",
        nodes={
            "sq3_cb_1": DialogueNode(
                id="sq3_cb_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="You ground the southern crystal coil. The protective barrier around the Brass Tyrant sparks and fades!",
                next_node_id=None,
                action_trigger="PUZZLE_NODE:sq3_coil_b:sq3_coil_:2:sq3_coils_stabilized",
            ),
        },
        start_node_id="sq3_cb_1",
    ),
    "sq3_brass_tyrant_boss": DialogueTree(
        id="sq3_brass_tyrant_boss",
        nodes={
            "sq3_btb_1": DialogueNode(
                id="sq3_btb_1",
                speaker_name="Brass Tyrant Mk. IV",
                speaker_id="thaddeus",
                text="CONTAINMENT BREACH. PURGING WORKSHOP INTRUDERS.",
                next_node_id=None,
                action_trigger="START_COMBAT:brass_tyrant_mk4:clockwork_flayer,possessed_grimoire",
            ),
        },
        start_node_id="sq3_btb_1",
    ),
    "sq3_thaddeus_recruit": DialogueTree(
        id="sq3_thaddeus_recruit",
        nodes={
            "sq3_tr_1": DialogueNode(
                id="sq3_tr_1",
                speaker_name="Thaddeus",
                speaker_id="thaddeus",
                text="Magnificent field test! With my flasks and turrets backing your vanguard, Vaelor's puppets won't stand a chance.",
                next_node_id=None,
                action_trigger="UNLOCK_CHAR:thaddeus",
            ),
        },
        start_node_id="sq3_tr_1",
    ),
    # SQ4 — Zephyr
    "sq4_stagehand_intro": DialogueTree(
        id="sq4_stagehand_intro",
        nodes={
            "sq4_1": DialogueNode(
                id="sq4_1",
                speaker_name="Travelling Stagehand",
                speaker_id="elder",
                text="Thank goodness—armed travelers! Crimson cultists cornered the minstrel Zephyr at the Highroad Waystation west of Lindenbrook over a ballad mocking Lord Vaelor!",
                choices=[
                    DialogueChoice(text="We'll rescue Zephyr at the Waystation.", target_node_id="sq4_accept_1"),
                    DialogueChoice(text="We have other business first.", target_node_id=None),
                ],
            ),
            "sq4_accept_1": DialogueNode(
                id="sq4_accept_1",
                speaker_name="Travelling Stagehand",
                speaker_id="elder",
                text="Bless you! The western road from Lindenbrook leads straight to the waystation yard.",
                next_node_id="sq4_accept_2",
                action_trigger="SET_FLAG:sq4_started",
            ),
            "sq4_accept_2": DialogueNode(
                id="sq4_accept_2",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Any enemy of Vaelor's spies is a friend to us. Let's ride west.",
                next_node_id=None,
                action_trigger="START_QUEST:sq4_phantom_regent_ballad",
            ),
        },
        start_node_id="sq4_1",
    ),
    "sq4_waystation_locked": DialogueTree(
        id="sq4_waystation_locked",
        nodes={
            "sq4_wl_1": DialogueNode(
                id="sq4_wl_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="The western road toward the Highroad Waystation is quiet for now. Ask around Lindenbrook if anyone needs aid there.",
                next_node_id=None,
            ),
        },
        start_node_id="sq4_wl_1",
    ),
    "sq4_blood_avatar_boss": DialogueTree(
        id="sq4_blood_avatar_boss",
        nodes={
            "sq4_bab_1": DialogueNode(
                id="sq4_bab_1",
                speaker_name="Crimson Pact Avatar",
                speaker_id="zephyr",
                text="THE MINSTREL'S TONGUE AND LEDGER BELONG TO THE PACT. KNEEL!",
                next_node_id=None,
                action_trigger="START_COMBAT:blood_god_avatar:hemomancer_acolyte,sanguine_thrall",
            ),
        },
        start_node_id="sq4_bab_1",
    ),
    "sq4_zephyr_recruit": DialogueTree(
        id="sq4_zephyr_recruit",
        nodes={
            "sq4_zr_1": DialogueNode(
                id="sq4_zr_1",
                speaker_name="Zephyr",
                speaker_id="zephyr",
                text="My lute—without a scratch! And with the bribed nobles' ledger intact, I owe you a song worthy of legends.",
                next_node_id="sq4_zr_2",
            ),
            "sq4_zr_2": DialogueNode(
                id="sq4_zr_2",
                speaker_name="Zephyr",
                speaker_id="zephyr",
                text="I'm Zephyr. Lead on, Captain—let's play the final verse in the capital.",
                next_node_id=None,
                action_trigger="UNLOCK_CHAR:zephyr",
            ),
        },
        start_node_id="sq4_zr_1",
    ),
}
