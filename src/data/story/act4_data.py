"""Act IV (MQ14-MQ18: Mask of the Regency) — quests, dialogues, and enemies."""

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

ACT4_QUESTS: Final[dict[str, QuestDefinition]] = {
    "gilded_city_in_shadow": QuestDefinition(
        id="gilded_city_in_shadow",
        title="Gilded City in Shadow",
        category=QuestCategory.MAIN,
        description=(
            "Infiltrate the High Capital's Lower District and meet Commander Garrick "
            "at the Broken Crown Tavern to gain access to the city aqueducts."
        ),
        auto_start=True,
        prereq_quests=("highwatch_spire",),
        steps=(
            QuestStep(
                id="enter_capital_lower",
                description="Travel east from Highwatch Summit to the Capital Lower District",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="capital_lower_district",
            ),
            QuestStep(
                id="enter_safehouse_tavern",
                description="Step inside the Broken Crown Tavern",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="capital_safehouse_tavern",
            ),
            QuestStep(
                id="briefing_garrick",
                description="Speak with Commander Garrick inside the Broken Crown Tavern",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="garrick_safehouse_briefing",
            ),
        ),
        reward=QuestReward(
            exp=550,
            gold=500,
            flags=("mq14_complete",),
        ),
    ),
    "veins_beneath_the_walls": QuestDefinition(
        id="veins_beneath_the_walls",
        title="Veins Beneath the Walls",
        category=QuestCategory.MAIN,
        description=(
            "Slip through the Capital Aqueducts, drain the sealed cistern, "
            "and reach the hidden entrance beneath the Royal Crypts."
        ),
        auto_start=True,
        prereq_quests=("gilded_city_in_shadow",),
        steps=(
            QuestStep(
                id="enter_aqueducts_west",
                description="Enter the Capital Aqueducts from the Lower District grate",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="capital_aqueducts_west",
            ),
            QuestStep(
                id="turn_sluice_valves",
                description="Turn both sluice valves to drain the eastern aqueduct gate",
                objective_type=ObjectiveType.FLAG_SET,
                target_id="aqueduct_valves_unlocked",
            ),
            QuestStep(
                id="enter_aqueduct_cistern",
                description="Cross east into the Blackwater Cistern",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="capital_aqueducts_cistern",
            ),
            QuestStep(
                id="defeat_drowned_patriarch",
                description="Defeat the Drowned Patriarch in the cistern",
                objective_type=ObjectiveType.KILL_ENEMY,
                target_id="drowned_patriarch",
                required_count=1,
            ),
            QuestStep(
                id="camp_lantern_confession",
                description="Rest by the camp lantern before ascending to the Royal Crypts",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="jack_lyra_confession_scene",
            ),
        ),
        reward=QuestReward(
            exp=800,
            gold=700,
            items={"whispering_bow": 1},
            flags=("mq15_complete",),
        ),
    ),
    "the_royal_crypts": QuestDefinition(
        id="the_royal_crypts",
        title="The Royal Crypts",
        category=QuestCategory.MAIN,
        description=(
            "Return to the Royal Crypts beneath the palace, unseal the bloodline gates, "
            "and recover proof of both the King's murder and Rowan's succession."
        ),
        auto_start=True,
        prereq_quests=("veins_beneath_the_walls",),
        steps=(
            QuestStep(
                id="enter_crypts_hall",
                description="Climb from the cistern into the Hall of Kings",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="royal_crypts_hall",
            ),
            QuestStep(
                id="enter_crypts_ossuary",
                description="Proceed deeper into the Abyssal Ossuary",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="royal_crypts_ossuary",
            ),
            QuestStep(
                id="unlock_bloodline_seals",
                description="Unseal the 2 royal bloodline gates using Rowan's signet",
                objective_type=ObjectiveType.FLAG_SET,
                target_id="crypt_seals_unlocked",
            ),
            QuestStep(
                id="enter_king_tomb",
                description="Enter the Tomb of the Fallen King",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="royal_crypts_king_tomb",
            ),
            QuestStep(
                id="defeat_carrion_behemoth",
                description="Defeat the Carrion Behemoth guarding the royal sarcophagus",
                objective_type=ObjectiveType.KILL_ENEMY,
                target_id="carrion_behemoth",
                required_count=1,
            ),
            QuestStep(
                id="inspect_kings_sarcophagus",
                description="Examine the King's sarcophagus for proof of regicide",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="kings_tomb_proof_dialogue",
            ),
        ),
        reward=QuestReward(
            exp=950,
            gold=850,
            items={"kingsguard_aegis": 1},
            flags=("mq16_complete",),
        ),
    ),
    "tower_of_the_veil": QuestDefinition(
        id="tower_of_the_veil",
        title="Tower of the Veil",
        category=QuestCategory.MAIN,
        description=(
            "Ascend the Tower of the Veil and shatter the golden illusion hiding "
            "the Astral Void's terraforming from the High Capital's nobles."
        ),
        auto_start=True,
        prereq_quests=("the_royal_crypts",),
        steps=(
            QuestStep(
                id="enter_veil_tower",
                description="Enter the Tower of the Veil from the Lower District",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="veil_tower_interior",
            ),
            QuestStep(
                id="enter_veil_chamber",
                description="Climb to the Veil Prism Chamber at the top of the tower",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="veil_tower_chamber",
            ),
            QuestStep(
                id="defeat_baroness_vespera",
                description="Defeat Baroness Vespera, Keeper of the Veil",
                objective_type=ObjectiveType.KILL_ENEMY,
                target_id="baroness_vespera",
                required_count=1,
            ),
            QuestStep(
                id="shatter_veil_prism",
                description="Shatter the Veil Illusion Prism",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="shatter_veil_prism_dialogue",
            ),
        ),
        reward=QuestReward(
            exp=950,
            gold=900,
            items={"elixir_of_dawn": 2},
            flags=("mq17_complete",),
        ),
    ),
    "trial_of_the_regent": QuestDefinition(
        id="trial_of_the_regent",
        title="Trial of the Regent",
        category=QuestCategory.MAIN,
        description=(
            "Storm the Grand Audience Hall, expose Lord Chancellor Vaelor Thorne "
            "before the royal court, and cut down his Astral Void vanguard."
        ),
        auto_start=True,
        prereq_quests=("tower_of_the_veil",),
        steps=(
            QuestStep(
                id="enter_audience_hall",
                description="Enter the Grand Audience Hall north of the Lower District",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="royal_audience_hall",
            ),
            QuestStep(
                id="unmask_vaelor_thorne",
                description="Confront Lord Chancellor Vaelor Thorne on the royal dais",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="trial_of_the_regent_dialogue",
            ),
            QuestStep(
                id="defeat_regent_vanguard",
                description="Defeat Vaelor's Astral Vanguard in the Audience Hall",
                objective_type=ObjectiveType.KILL_ENEMY,
                target_id="rift_warden",
                required_count=1,
            ),
            QuestStep(
                id="rally_with_garrick",
                description="Speak with Commander Garrick to launch the assault on the palace",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="trial_aftermath_dialogue",
            ),
        ),
        reward=QuestReward(
            exp=1200,
            gold=1100,
            items={"sovereign_sunblade": 1, "elixir_of_dawn": 3},
            flags=("act4_complete", "act5_palace_open"),
        ),
    ),
}

ACT4_DIALOGUES: Final[dict[str, DialogueTree]] = {
    "aqueduct_crypts_locked": DialogueTree(
        id="aqueduct_crypts_locked",
        nodes={
            "acl_1": DialogueNode(
                id="acl_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="The floodgate into the Royal Crypts lies beyond the Drowned Patriarch's chamber. We need to clear the cistern and regroup with Jack and Lyra first.",
                next_node_id=None,
            ),
        },
        start_node_id="acl_1",
    ),
    "capital_herald_dlg": DialogueTree(
        id="capital_herald_dlg",
        nodes={
            "chd_1": DialogueNode(
                id="chd_1",
                speaker_name="Council Herald",
                speaker_id="vaelor_human",
                text="Hear ye! With no recognized heir to the Crown, Lord Chancellor Vaelor Thorne ascends as Supreme Regent at dusk!",
                next_node_id=None,
            ),
        },
        start_node_id="chd_1",
    ),
    "garrick_safehouse_briefing": DialogueTree(
        id="garrick_safehouse_briefing",
        nodes={
            "gsb_1": DialogueNode(
                id="gsb_1",
                speaker_name="Commander Garrick",
                speaker_id="garrick",
                text="Captain Rowan—and you've brought Sunwardens! We heard Vaelor sent you to die on the frontier after you reported blight in the Royal Crypts.",
                next_node_id="gsb_2",
            ),
            "gsb_2": DialogueNode(
                id="gsb_2",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Vaelor Thorne killed the King and is tearing open the sky for the Astral Void. If we can reach the Royal Crypts beneath the palace, we can bring back proof of both his treason and my birthright.",
                next_node_id="gsb_3",
            ),
            "gsb_3": DialogueNode(
                id="gsb_3",
                speaker_name="Commander Garrick",
                speaker_id="garrick",
                text="Take my master key to the western aqueduct grate. Slip under the walls, gather your proof, and shatter the Veil Tower's mirage before Vaelor's Regency ceremony.",
                next_node_id=None,
                action_trigger="SET_FLAG:garrick_aqueduct_key",
            ),
        },
        start_node_id="gsb_1",
    ),
    "capital_aqueduct_locked": DialogueTree(
        id="capital_aqueduct_locked",
        nodes={
            "cal_1": DialogueNode(
                id="cal_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="The aqueduct grate is padlocked by the city watch. Speak with Commander Garrick inside the Broken Crown Tavern first.",
                next_node_id=None,
            ),
        },
        start_node_id="cal_1",
    ),
    "capital_veil_tower_locked": DialogueTree(
        id="capital_veil_tower_locked",
        nodes={
            "cvtl_1": DialogueNode(
                id="cvtl_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="We shouldn't storm the Tower of the Veil until we have the King's proof from the Royal Crypts.",
                next_node_id=None,
            ),
        },
        start_node_id="cvtl_1",
    ),
    "capital_audience_locked": DialogueTree(
        id="capital_audience_locked",
        nodes={
            "cadl_1": DialogueNode(
                id="cadl_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="The Grand Audience Hall doors are guarded by the Regency. We must shatter the Veil Tower's illusion first so the court sees the sky.",
                next_node_id=None,
            ),
        },
        start_node_id="cadl_1",
    ),
    "aq_valve_1_dlg": DialogueTree(
        id="aq_valve_1_dlg",
        nodes={
            "av1_1": DialogueNode(
                id="av1_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="The northern sluice wheel groans open, diverting blackwater away from the eastern gate.",
                next_node_id=None,
                action_trigger="PUZZLE_NODE:aq_valve_1:aq_valve_:2:aqueduct_valves_unlocked",
            ),
        },
        start_node_id="av1_1",
    ),
    "aq_valve_2_dlg": DialogueTree(
        id="aq_valve_2_dlg",
        nodes={
            "av2_1": DialogueNode(
                id="av2_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="The southern sluice wheel turns! Water drains away from the cistern gate to the east.",
                next_node_id=None,
                action_trigger="PUZZLE_NODE:aq_valve_2:aq_valve_:2:aqueduct_valves_unlocked",
            ),
        },
        start_node_id="av2_1",
    ),
    "aqueduct_cistern_locked": DialogueTree(
        id="aqueduct_cistern_locked",
        nodes={
            "acl_1": DialogueNode(
                id="acl_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Floodwater blocks the eastern passage. Open both sluice valves in the aqueducts first.",
                next_node_id=None,
            ),
        },
        start_node_id="acl_1",
    ),
    "drowned_patriarch_boss_dlg": DialogueTree(
        id="drowned_patriarch_boss_dlg",
        nodes={
            "dpb_1": DialogueNode(
                id="dpb_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Something ancient and drowned rose from Vaelor's alchemical runoff! Brace yourselves!",
                next_node_id=None,
                action_trigger="START_COMBAT:drowned_patriarch:drowned_skulls,retching_alchemist",
            ),
        },
        start_node_id="dpb_1",
    ),
    "jack_lyra_confession_scene": DialogueTree(
        id="jack_lyra_confession_scene",
        nodes={
            "jlc_1": DialogueNode(
                id="jlc_1",
                speaker_name="Jack",
                speaker_id="jack",
                text="Before we climb into the Royal Crypts... Lyra, back at the Priory I never got to finish my sentence.",
                next_node_id="jlc_2",
            ),
            "jlc_2": DialogueNode(
                id="jlc_2",
                speaker_name="Lyra",
                speaker_id="lyra",
                text="You don't have to be nervous around me, Jack. Tell me.",
                next_node_id="jlc_3",
            ),
            "jlc_3": DialogueNode(
                id="jlc_3",
                speaker_name="Jack",
                speaker_id="jack",
                text="When all this is over—when the sky is clear again—I'd like to build a cabin near Oakhaven's edge, with a garden big enough for your herbs... if you'd have me.",
                next_node_id="jlc_4",
            ),
            "jlc_4": DialogueNode(
                id="jlc_4",
                speaker_name="Lyra",
                speaker_id="lyra",
                text="I thought you'd never ask, you silly marksman. Just promise you'll come back alive with me.",
                next_node_id="jlc_5",
            ),
            "jlc_5": DialogueNode(
                id="jlc_5",
                speaker_name="Rachel",
                speaker_id="rachel",
                text="(Smiling softly) About time. Rest up by the lantern, everyone—next stop is the Royal Crypts.",
                next_node_id=None,
                action_trigger="HEAL_PARTY",
            ),
        },
        start_node_id="jlc_1",
    ),
    "crypt_seal_1_dlg": DialogueTree(
        id="crypt_seal_1_dlg",
        nodes={
            "cs1_1": DialogueNode(
                id="cs1_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="My father's signet ring answers the western bloodline gate with a warm golden chime.",
                next_node_id=None,
                action_trigger="PUZZLE_NODE:crypt_seal_1:crypt_seal_:2:crypt_seals_unlocked",
            ),
        },
        start_node_id="cs1_1",
    ),
    "crypt_seal_2_dlg": DialogueTree(
        id="crypt_seal_2_dlg",
        nodes={
            "cs2_1": DialogueNode(
                id="cs2_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="The eastern bloodline seal gives way! The Tomb of the Fallen King lies straight ahead.",
                next_node_id=None,
                action_trigger="PUZZLE_NODE:crypt_seal_2:crypt_seal_:2:crypt_seals_unlocked",
            ),
        },
        start_node_id="cs2_1",
    ),
    "crypt_tomb_locked": DialogueTree(
        id="crypt_tomb_locked",
        nodes={
            "ctl_1": DialogueNode(
                id="ctl_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Two Sunwarden bloodline seals ward the King's Tomb. Unseal both in the ossuary.",
                next_node_id=None,
            ),
        },
        start_node_id="ctl_1",
    ),
    "carrion_behemoth_boss_dlg": DialogueTree(
        id="carrion_behemoth_boss_dlg",
        nodes={
            "cbb_1": DialogueNode(
                id="cbb_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="That's the same abyssal blight I saw in these crypts months ago—now grown into a monster guarding my father's tomb! Bring it down!",
                next_node_id=None,
                action_trigger="START_COMBAT:carrion_behemoth:crypt_lurker,amalgam_of_veins",
            ),
        },
        start_node_id="cbb_1",
    ),
    "kings_tomb_proof_dialogue": DialogueTree(
        id="kings_tomb_proof_dialogue",
        nodes={
            "ktp_1": DialogueNode(
                id="ktp_1",
                speaker_name="Sister Valora",
                speaker_id="valora",
                text="Look at the King's chalice and shroud—violet astral crystals fused straight into the veins. He did not die of illness; he was poisoned with concentrated Void essence.",
                next_node_id="ktp_2",
                action_trigger="GIVE_ITEM:astral_regicide_proof:1",
            ),
            "ktp_2": DialogueNode(
                id="ktp_2",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="And tucked beneath his gauntlet... a signed Royal Succession Decree naming his concealed firstborn son Rowan as heir should treachery strike the throne.",
                next_node_id="ktp_3",
                action_trigger="GIVE_ITEM:royal_succession_decree:1",
            ),
            "ktp_3": DialogueNode(
                id="ktp_3",
                speaker_name="Rachel",
                speaker_id="rachel",
                text="We have everything we need to ruin Vaelor's Regency. Now back to the Lower District—and up the Tower of the Veil!",
                next_node_id=None,
                action_trigger="SET_FLAG:veil_tower_unlocked",
            ),
        },
        start_node_id="ktp_1",
    ),
    "vespera_boss_encounter": DialogueTree(
        id="vespera_boss_encounter",
        nodes={
            "vbe4_1": DialogueNode(
                id="vbe4_1",
                speaker_name="Baroness Vespera",
                speaker_id="vespera",
                text="How quaint—the dead King's bastard crawls out of the sewers to spoil our gilded illusion! Your Sunwardens won't touch the Prism while I draw breath!",
                next_node_id=None,
                action_trigger="START_COMBAT:baroness_vespera:hemomancer_acolyte,sanguine_thrall",
            ),
        },
        start_node_id="vbe4_1",
    ),
    "shatter_veil_prism_dialogue": DialogueTree(
        id="shatter_veil_prism_dialogue",
        nodes={
            "svp_1": DialogueNode(
                id="svp_1",
                speaker_name="Melissa",
                speaker_id="melissa",
                text="With Vespera fallen, one strike shatters the Veil Illusion Prism! Look out across the High Capital!",
                next_node_id="svp_2",
            ),
            "svp_2": DialogueNode(
                id="svp_2",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="The false golden sky is gone—the whole city can see the violet rift above the palace now. To the Grand Audience Hall!",
                next_node_id=None,
                action_trigger="SET_FLAG:audience_hall_unlocked",
            ),
        },
        start_node_id="svp_1",
    ),
    "trial_of_the_regent_dialogue": DialogueTree(
        id="trial_of_the_regent_dialogue",
        nodes={
            "totr_1": DialogueNode(
                id="totr_1",
                speaker_name="Vaelor Thorne",
                speaker_id="vaelor_human",
                text="Guards! Seize these intruders! Who dares disrupt the Regency coronation?!",
                next_node_id="totr_2",
            ),
            "totr_2": DialogueNode(
                id="totr_2",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="I am Rowan, firstborn son of the late King! Here stands his Royal Succession Decree—and proof that you murdered him with Astral Void poison!",
                next_node_id="totr_3",
            ),
            "totr_3": DialogueNode(
                id="totr_3",
                speaker_name="Sister Valora",
                speaker_id="valora",
                text="By the Tome of Solar Vigil, let every borrowed mask burn to ash! Behold the creature seated beside your throne!",
                next_node_id="totr_4",
            ),
            "totr_4": DialogueNode(
                id="totr_4",
                speaker_name="Vaelor Thorne",
                speaker_id="vaelor_human",
                text="Tch... Meddling Sunwardens! Very well—let the nobles choke on the truth! Vanguard of the Void, slaughter them while I ascend to the Primal Wellspring!",
                next_node_id=None,
                action_trigger="START_COMBAT:rift_warden:celestial_hermit,comet_stalker",
            ),
        },
        start_node_id="totr_1",
    ),
    "trial_aftermath_dialogue": DialogueTree(
        id="trial_aftermath_dialogue",
        nodes={
            "tad_1": DialogueNode(
                id="tad_1",
                speaker_name="Commander Garrick",
                speaker_id="garrick",
                text="Every noble in the hall saw Vaelor's inhuman shadow tear open the sky! The loyal Royal Guard is rallying behind you, Prince Rowan!",
                next_node_id="tad_2",
            ),
            "tad_2": DialogueNode(
                id="tad_2",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Hold the lower gates, Garrick. Vaelor fled into the inner palace to force full terraformation at the Primal Wellspring. We end this tonight!",
                next_node_id=None,
                action_trigger="HEAL_PARTY",
            ),
        },
        start_node_id="tad_1",
    ),
    "capital_tavern_host": DialogueTree(
        id="capital_tavern_host",
        nodes={
            "cth_welcome": DialogueNode(
                id="cth_welcome",
                speaker_name="Barkeep Maren",
                speaker_id="elder",
                text="Keep your voices low and your blades dry. The Broken Crown Tavern is the last safe hearth in the Lower District.",
                next_node_id="cth_choices",
            ),
            "cth_choices": DialogueNode(
                id="cth_choices",
                speaker_name="Barkeep Maren",
                speaker_id="elder",
                text="What does your company need?",
                choices=[
                    DialogueChoice(
                        text="Rest for the night (50 Gold)",
                        target_node_id="cth_rest_attempt",
                    ),
                    DialogueChoice(
                        text="Manage Party Roster",
                        target_node_id="cth_party_mgmt",
                    ),
                    DialogueChoice(
                        text="Leave",
                        target_node_id="cth_farewell",
                    ),
                ],
            ),
            "cth_rest_attempt": DialogueNode(
                id="cth_rest_attempt",
                speaker_name="Barkeep Maren",
                speaker_id="elder",
                text="I'll bar the cellar door and ready the bunks upstairs...",
                action_trigger="open_inn_rest",
                next_node_id=None,
            ),
            "inn_rest_success": DialogueNode(
                id="inn_rest_success",
                speaker_name="Barkeep Maren",
                speaker_id="elder",
                text="You rested behind locked shutters. Your party's HP, MP, and vigor are fully restored.",
                next_node_id="cth_choices",
            ),
            "inn_rest_failure": DialogueNode(
                id="inn_rest_failure",
                speaker_name="Barkeep Maren",
                speaker_id="elder",
                text="Even the Resistance has to pay for lamp oil and clean straw, Captain. Come back with fifty gold.",
                next_node_id="cth_choices",
            ),
            "cth_party_mgmt": DialogueNode(
                id="cth_party_mgmt",
                speaker_name="Barkeep Maren",
                speaker_id="elder",
                text="Your reserve companions are waiting in the back room whenever you want to rotate the squad.",
                action_trigger="open_party_management",
                next_node_id=None,
            ),
            "cth_farewell": DialogueNode(
                id="cth_farewell",
                speaker_name="Barkeep Maren",
                speaker_id="elder",
                text="Watch the shadows out there, Captain.",
                next_node_id=None,
            ),
        },
        start_node_id="cth_welcome",
    ),
}

ACT4_ENEMIES: Final[dict[str, dict]] = {
    "drowned_skulls": {
        "name": "Drowned Skulls",
        "tier": EnemyTier.MINION,
        "level": 19,
        "max_hp": 265,
        "stats": Stats(max_hp=265, max_mp=45, attack=48, defense=22, magic_attack=26, magic_defense=24, speed=20, crit_chance=0.10),
        "weaknesses": ["HOLY", "FIRE"],
        "resistances": ["FROST", "DARK"],
        "abilities": ["twin_daggers", "basic_attack"],
        "exp_reward": 185,
        "gold_reward": 145,
        "loot_drops": [("healing_poultice", 0.50), ("crypt_silver_filigree", 0.50)],
        "growth_per_level": Stats(max_hp=24, max_mp=4, attack=5, defense=2, magic_attack=3, magic_defense=2, speed=2, crit_chance=0.004),
    },
    "tide_gravekeeper": {
        "name": "Tide Gravekeeper",
        "tier": EnemyTier.MINION,
        "level": 20,
        "max_hp": 310,
        "stats": Stats(max_hp=310, max_mp=60, attack=50, defense=28, magic_attack=32, magic_defense=28, speed=16, crit_chance=0.08),
        "weaknesses": ["FIRE", "HOLY"],
        "resistances": ["FROST", "PHYSICAL"],
        "abilities": ["shield_slam", "smoke_screen", "basic_attack"],
        "exp_reward": 195,
        "gold_reward": 155,
        "loot_drops": [("panacea_herbs", 0.45), ("crypt_silver_filigree", 0.50)],
        "growth_per_level": Stats(max_hp=28, max_mp=5, attack=5, defense=3, magic_attack=3, magic_defense=3, speed=1, crit_chance=0.004),
    },
    "retching_alchemist": {
        "name": "Blight Alchemist",
        "tier": EnemyTier.MINION,
        "level": 20,
        "max_hp": 270,
        "stats": Stats(max_hp=270, max_mp=95, attack=30, defense=22, magic_attack=52, magic_defense=32, speed=18, crit_chance=0.09),
        "weaknesses": ["FIRE", "PHYSICAL"],
        "resistances": ["DARK", "EARTH"],
        "abilities": ["spore_burst", "orchid_mist", "basic_attack"],
        "exp_reward": 200,
        "gold_reward": 160,
        "loot_drops": [("mana_draught", 0.55), ("crypt_silver_filigree", 0.50)],
        "growth_per_level": Stats(max_hp=24, max_mp=8, attack=3, defense=2, magic_attack=5, magic_defense=3, speed=1, crit_chance=0.004),
    },
    "drowned_patriarch": {
        "name": "Drowned Patriarch",
        "tier": EnemyTier.BOSS,
        "level": 21,
        "max_hp": 1620,
        "stats": Stats(max_hp=1620, max_mp=180, attack=58, defense=34, magic_attack=56, magic_defense=38, speed=18, crit_chance=0.10),
        "weaknesses": ["FIRE", "HOLY"],
        "resistances": ["FROST", "EARTH"],
        "abilities": ["blizzard_surge", "aegis_bash", "spore_burst", "basic_attack"],
        "exp_reward": 880,
        "gold_reward": 800,
        "loot_drops": [("elixir_of_dawn", 1.0)],
        "growth_per_level": Stats(max_hp=95, max_mp=15, attack=5, defense=3, magic_attack=5, magic_defense=3, speed=1, crit_chance=0.005),
    },
    "crypt_lurker": {
        "name": "Crypt Lurker",
        "tier": EnemyTier.MINION,
        "level": 20,
        "max_hp": 285,
        "stats": Stats(max_hp=285, max_mp=40, attack=54, defense=24, magic_attack=22, magic_defense=24, speed=22, crit_chance=0.13),
        "weaknesses": ["HOLY", "FIRE"],
        "resistances": ["DARK"],
        "abilities": ["ambush", "venom_blade", "basic_attack"],
        "exp_reward": 205,
        "gold_reward": 162,
        "loot_drops": [("healing_poultice", 0.50), ("crypt_silver_filigree", 0.50)],
        "growth_per_level": Stats(max_hp=25, max_mp=4, attack=5, defense=2, magic_attack=2, magic_defense=2, speed=2, crit_chance=0.005),
    },
    "amalgam_of_veins": {
        "name": "Amalgam of Veins",
        "tier": EnemyTier.MINION,
        "level": 21,
        "max_hp": 335,
        "stats": Stats(max_hp=335, max_mp=60, attack=52, defense=28, magic_attack=40, magic_defense=28, speed=15, crit_chance=0.08),
        "weaknesses": ["FIRE", "HOLY"],
        "resistances": ["PHYSICAL", "DARK"],
        "abilities": ["briar_thorn", "root_slam", "basic_attack"],
        "exp_reward": 218,
        "gold_reward": 170,
        "loot_drops": [("panacea_herbs", 0.50), ("crypt_silver_filigree", 0.50)],
        "growth_per_level": Stats(max_hp=30, max_mp=5, attack=5, defense=3, magic_attack=4, magic_defense=3, speed=1, crit_chance=0.004),
    },
    "scylla_bone_weaver": {
        "name": "Scylla Bone Weaver",
        "tier": EnemyTier.ELITE,
        "level": 22,
        "max_hp": 620,
        "stats": Stats(max_hp=620, max_mp=130, attack=54, defense=30, magic_attack=58, magic_defense=36, speed=19, crit_chance=0.11),
        "weaknesses": ["HOLY", "FIRE"],
        "resistances": ["DARK", "PHYSICAL"],
        "abilities": ["petal_hex", "wisteria_blaze", "aegis_bash"],
        "exp_reward": 360,
        "gold_reward": 290,
        "loot_drops": [("elixir_of_dawn", 0.50), ("crypt_silver_filigree", 0.50)],
        "growth_per_level": Stats(max_hp=52, max_mp=10, attack=5, defense=3, magic_attack=5, magic_defense=3, speed=1, crit_chance=0.004),
    },
    "carrion_behemoth": {
        "name": "Carrion Behemoth",
        "tier": EnemyTier.BOSS,
        "level": 23,
        "max_hp": 1950,
        "stats": Stats(max_hp=1950, max_mp=140, attack=68, defense=38, magic_attack=38, magic_defense=32, speed=16, crit_chance=0.10),
        "weaknesses": ["FIRE", "HOLY"],
        "resistances": ["PHYSICAL", "DARK"],
        "abilities": ["root_slam", "aegis_bash", "spore_burst", "basic_attack"],
        "exp_reward": 1050,
        "gold_reward": 920,
        "loot_drops": [("elixir_of_dawn", 1.0)],
        "growth_per_level": Stats(max_hp=110, max_mp=12, attack=6, defense=4, magic_attack=3, magic_defense=3, speed=1, crit_chance=0.005),
    },
    "hemomancer_acolyte": {
        "name": "Hemomancer Acolyte",
        "tier": EnemyTier.MINION,
        "level": 21,
        "max_hp": 295,
        "stats": Stats(max_hp=295, max_mp=110, attack=34, defense=24, magic_attack=56, magic_defense=34, speed=19, crit_chance=0.10),
        "weaknesses": ["HOLY", "FROST"],
        "resistances": ["DARK"],
        "abilities": ["petal_hex", "wisteria_blaze", "basic_attack"],
        "exp_reward": 225,
        "gold_reward": 180,
        "loot_drops": [("mana_draught", 0.55), ("crypt_silver_filigree", 0.50)],
        "growth_per_level": Stats(max_hp=26, max_mp=10, attack=3, defense=2, magic_attack=5, magic_defense=3, speed=1, crit_chance=0.004),
    },
    "sanguine_thrall": {
        "name": "Sanguine Thrall",
        "tier": EnemyTier.MINION,
        "level": 22,
        "max_hp": 345,
        "stats": Stats(max_hp=345, max_mp=50, attack=58, defense=28, magic_attack=26, magic_defense=26, speed=21, crit_chance=0.12),
        "weaknesses": ["HOLY", "FIRE"],
        "resistances": ["DARK"],
        "abilities": ["phantom_flurry", "venom_blade", "basic_attack"],
        "exp_reward": 235,
        "gold_reward": 185,
        "loot_drops": [("healing_poultice", 0.55), ("crypt_silver_filigree", 0.50)],
        "growth_per_level": Stats(max_hp=30, max_mp=4, attack=5, defense=3, magic_attack=2, magic_defense=2, speed=2, crit_chance=0.005),
    },
    "baroness_vespera": {
        "name": "Baroness Vespera",
        "description": "Noble accomplice maintaining the Veil Illusion Prism over the High Capital.",
        "tier": EnemyTier.BOSS,
        "level": 24,
        "max_hp": 2100,
        "stats": Stats(max_hp=2100, max_mp=220, attack=56, defense=34, magic_attack=68, magic_defense=42, speed=22, crit_chance=0.13),
        "weaknesses": ["HOLY", "FIRE"],
        "resistances": ["DARK", "FROST"],
        "abilities": ["wisteria_blaze", "petal_hex", "orchid_inferno", "smoke_screen"],
        "exp_reward": 1150,
        "gold_reward": 1000,
        "loot_drops": [("elixir_of_dawn", 1.0)],
        "growth_per_level": Stats(max_hp=115, max_mp=18, attack=5, defense=3, magic_attack=6, magic_defense=4, speed=2, crit_chance=0.005),
    },
}
