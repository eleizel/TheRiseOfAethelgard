"""Act V (MQ19-MQ22: The Rise of Aethelgard) — quests, dialogues, and final bosses."""

from __future__ import annotations

from typing import Final

from src.entities.actor import Stats
from src.entities.enemy import EnemyTier
from src.systems.dialogue.dialogue_models import DialogueNode, DialogueTree
from src.systems.quests.quest_models import (
    ObjectiveType,
    QuestCategory,
    QuestDefinition,
    QuestReward,
    QuestStep,
)

ACT5_QUESTS: Final[dict[str, QuestDefinition]] = {
    "the_terraformed_capital": QuestDefinition(
        id="the_terraformed_capital",
        title="The Terraformed Capital",
        category=QuestCategory.MAIN,
        description=(
            "Fight through the Astral-blighted avenues of the High Capital, "
            "regroup with Commander Garrick at the breached palace gates, and push inside."
        ),
        auto_start=True,
        prereq_quests=("trial_of_the_regent",),
        steps=(
            QuestStep(
                id="enter_blighted_avenue",
                description="March north from the Audience Hall onto the Terraformed Royal Avenue",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="capital_avenue_blighted",
            ),
            QuestStep(
                id="enter_palace_courtyard",
                description="Break through to the Palace Outer Courtyard",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="palace_outer_courtyard",
            ),
            QuestStep(
                id="rally_palace_gates",
                description="Speak with Commander Garrick beside the breached palace gates",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="palace_courtyard_push",
            ),
        ),
        reward=QuestReward(
            exp=900,
            gold=850,
            items={"elixir_of_dawn": 2},
            flags=("mq19_complete",),
        ),
    ),
    "sanctum_of_ancient_kings": QuestDefinition(
        id="sanctum_of_ancient_kings",
        title="Sanctum of Ancient Kings",
        category=QuestCategory.MAIN,
        description=(
            "Traverse the corrupted Grand Gallery, relight the 3 ancient royal braziers "
            "in the Sunwarden Sanctum, and defeat the Ashen Overseer guarding the abyssal threshold."
        ),
        auto_start=True,
        prereq_quests=("the_terraformed_capital",),
        steps=(
            QuestStep(
                id="enter_grand_gallery",
                description="Enter the Corrupted Grand Gallery inside the palace",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="palace_grand_gallery",
            ),
            QuestStep(
                id="enter_sunwarden_sanctum",
                description="Proceed into the Sanctum of Ancient Kings",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="palace_sunwarden_sanctum",
            ),
            QuestStep(
                id="light_royal_braziers",
                description="Relight the 3 Ancient King Braziers in the sanctum",
                objective_type=ObjectiveType.FLAG_SET,
                target_id="sanctum_braziers_unlocked",
            ),
            QuestStep(
                id="enter_sanctum_threshold",
                description="Step onto the Sanctum Threshold bridge",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="sanctum_threshold_arena",
            ),
            QuestStep(
                id="defeat_ashen_overseer",
                description="Defeat the Ashen Overseer",
                objective_type=ObjectiveType.KILL_ENEMY,
                target_id="ashen_overseer",
                required_count=1,
            ),
        ),
        reward=QuestReward(
            exp=1100,
            gold=1000,
            items={"crown_ward_circlet": 1},
            flags=("mq20_complete",),
        ),
    ),
    "pillars_of_the_void": QuestDefinition(
        id="pillars_of_the_void",
        title="Pillars of the Void",
        category=QuestCategory.MAIN,
        description=(
            "Descend toward the Primal Wellspring, shatter the 3 Void Anchor Pillars "
            "tethering the Astral Void sky, and destroy the Null Singularity."
        ),
        auto_start=True,
        prereq_quests=("sanctum_of_ancient_kings",),
        steps=(
            QuestStep(
                id="enter_void_approach",
                description="Descend into the Void Nexus Approach",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="void_nexus_approach",
            ),
            QuestStep(
                id="destroy_void_pillars",
                description="Shatter the 3 Void Anchor Pillars",
                objective_type=ObjectiveType.FLAG_SET,
                target_id="void_pillars_destroyed",
            ),
            QuestStep(
                id="enter_core_gate",
                description="Cross into the Singularity Core Gate",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="void_nexus_core_gate",
            ),
            QuestStep(
                id="defeat_null_singularity",
                description="Destroy the Null Singularity sealing the Primal Wellspring",
                objective_type=ObjectiveType.KILL_ENEMY,
                target_id="null_singularity",
                required_count=1,
            ),
        ),
        reward=QuestReward(
            exp=1200,
            gold=1100,
            items={"elixir_of_dawn": 3},
            flags=("mq21_complete",),
        ),
    ),
    "the_terraformed_throne": QuestDefinition(
        id="the_terraformed_throne",
        title="The Terraformed Throne",
        category=QuestCategory.MAIN,
        description=(
            "Confront Lord Chancellor Vaelor Thorne at the Primal Wellspring, "
            "banish his Astral Void essence, and accept the Crown of Aethelgard alongside Rachel."
        ),
        auto_start=True,
        prereq_quests=("pillars_of_the_void",),
        steps=(
            QuestStep(
                id="enter_terraformed_throne",
                description="Step onto the Terraformed Throne at the Primal Wellspring",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="primal_wellspring_throne",
            ),
            QuestStep(
                id="defeat_vaelor_phase1",
                description="Defeat Lord Chancellor Vaelor, Astral Regent",
                objective_type=ObjectiveType.KILL_ENEMY,
                target_id="vaelor_astral_regent",
                required_count=1,
            ),
            QuestStep(
                id="defeat_vaelor_phase2",
                description="Banish Vaelor's true form, the Devouring Constellation",
                objective_type=ObjectiveType.KILL_ENEMY,
                target_id="devouring_constellation",
                required_count=1,
            ),
            QuestStep(
                id="enter_coronation_hall",
                description="Return to the restored Aethelgard Coronation Hall",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="aethelgard_coronation_hall",
            ),
            QuestStep(
                id="accept_the_crown",
                description="Ascend the Throne of Aethelgard alongside Rachel",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="coronation_epilogue_ceremony",
            ),
        ),
        reward=QuestReward(
            exp=2000,
            gold=2500,
            flags=("act5_complete", "campaign_complete"),
        ),
    ),
}

ACT5_DIALOGUES: Final[dict[str, DialogueTree]] = {
    "audience_north_locked": DialogueTree(
        id="audience_north_locked",
        nodes={
            "anl5_1": DialogueNode(
                id="anl5_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="We must expose Vaelor Thorne in the Audience Hall and rally with Garrick before marching down the blighted avenue.",
                next_node_id=None,
            ),
        },
        start_node_id="anl5_1",
    ),
    "palace_courtyard_push": DialogueTree(
        id="palace_courtyard_push",
        nodes={
            "pcp_1": DialogueNode(
                id="pcp_1",
                speaker_name="Commander Garrick",
                speaker_id="garrick",
                text="The outer gates are ours! Our scouts and the allies you helped across the realm are holding the perimeter behind you.",
                next_node_id="pcp_2",
            ),
            "pcp_2": DialogueNode(
                id="pcp_2",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Keep the breach clear, Garrick. We're heading into the Grand Gallery to finish Vaelor once and for all.",
                next_node_id=None,
                action_trigger="SET_FLAG:palace_inner_unlocked",
            ),
        },
        start_node_id="pcp_1",
    ),
    "palace_inner_locked": DialogueTree(
        id="palace_inner_locked",
        nodes={
            "pil_1": DialogueNode(
                id="pil_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Speak with Commander Garrick by the breached courtyard gates before entering the Grand Gallery.",
                next_node_id=None,
            ),
        },
        start_node_id="pil_1",
    ),
    "king_brazier_1_dlg": DialogueTree(
        id="king_brazier_1_dlg",
        nodes={
            "kb1_1": DialogueNode(
                id="kb1_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="The western King's Brazier bursts into golden flame, answering the royal signet.",
                next_node_id=None,
                action_trigger="PUZZLE_NODE:king_brazier_1:king_brazier_:3:sanctum_braziers_unlocked",
            ),
        },
        start_node_id="kb1_1",
    ),
    "king_brazier_2_dlg": DialogueTree(
        id="king_brazier_2_dlg",
        nodes={
            "kb2_1": DialogueNode(
                id="kb2_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="The central King's Brazier ignites—warm dawn light pushes back the palace chill.",
                next_node_id=None,
                action_trigger="PUZZLE_NODE:king_brazier_2:king_brazier_:3:sanctum_braziers_unlocked",
            ),
        },
        start_node_id="kb2_1",
    ),
    "king_brazier_3_dlg": DialogueTree(
        id="king_brazier_3_dlg",
        nodes={
            "kb3_1": DialogueNode(
                id="kb3_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="All three Ancient King Braziers blaze as one! The Sanctum Threshold lies open!",
                next_node_id=None,
                action_trigger="PUZZLE_NODE:king_brazier_3:king_brazier_:3:sanctum_braziers_unlocked",
            ),
        },
        start_node_id="kb3_1",
    ),
    "sanctum_threshold_locked": DialogueTree(
        id="sanctum_threshold_locked",
        nodes={
            "stl_1": DialogueNode(
                id="stl_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="An ancient Sunwarden ward bars the threshold. Relight all 3 Ancient King Braziers in this sanctum.",
                next_node_id=None,
            ),
        },
        start_node_id="stl_1",
    ),
    "ashen_overseer_boss_dlg": DialogueTree(
        id="ashen_overseer_boss_dlg",
        nodes={
            "aob_1": DialogueNode(
                id="aob_1",
                speaker_name="Ashen Overseer",
                speaker_id="ashen_overseer",
                text="NONE OF ROYAL BLOOD SHALL DESCEND TO THE WELLSPRING... ASH TO ASH...",
                next_node_id=None,
                action_trigger="START_COMBAT:ashen_overseer:chorus_of_damned,amalgam_of_veins",
            ),
        },
        start_node_id="aob_1",
    ),
    "sanctum_nexus_locked": DialogueTree(
        id="sanctum_nexus_locked",
        nodes={
            "snl_1": DialogueNode(
                id="snl_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="The Ashen Overseer blocks the descent into the Void Nexus. Defeat it first!",
                next_node_id=None,
            ),
        },
        start_node_id="snl_1",
    ),
    "void_pillar_1_dlg": DialogueTree(
        id="void_pillar_1_dlg",
        nodes={
            "vp1_1": DialogueNode(
                id="vp1_1",
                speaker_name="Rachel",
                speaker_id="rachel",
                text="First Void Anchor shattered! My witchfire burns right through their violet tether!",
                next_node_id=None,
                action_trigger="PUZZLE_NODE:void_pillar_1:void_pillar_:3:void_pillars_destroyed",
            ),
        },
        start_node_id="vp1_1",
    ),
    "void_pillar_2_dlg": DialogueTree(
        id="void_pillar_2_dlg",
        nodes={
            "vp2_1": DialogueNode(
                id="vp2_1",
                speaker_name="Melissa",
                speaker_id="melissa",
                text="Second Void Anchor collapsed! The astral pressure in the air is dropping!",
                next_node_id=None,
                action_trigger="PUZZLE_NODE:void_pillar_2:void_pillar_:3:void_pillars_destroyed",
            ),
        },
        start_node_id="vp2_1",
    ),
    "void_pillar_3_dlg": DialogueTree(
        id="void_pillar_3_dlg",
        nodes={
            "vp3_1": DialogueNode(
                id="vp3_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="All three Void Anchor Pillars are destroyed! The gate to the Singularity Core is open!",
                next_node_id=None,
                action_trigger="PUZZLE_NODE:void_pillar_3:void_pillar_:3:void_pillars_destroyed",
            ),
        },
        start_node_id="vp3_1",
    ),
    "void_core_locked": DialogueTree(
        id="void_core_locked",
        nodes={
            "vcl_1": DialogueNode(
                id="vcl_1",
                speaker_name="Melissa",
                speaker_id="melissa",
                text="A barrier fed by the 3 Void Anchor Pillars seals the Core Gate. Shatter all 3 pillars first.",
                next_node_id=None,
            ),
        },
        start_node_id="vcl_1",
    ),
    "dawn_crystal_rest": DialogueTree(
        id="dawn_crystal_rest",
        nodes={
            "dcr_1": DialogueNode(
                id="dcr_1",
                speaker_name="Sister Valora",
                speaker_id="valora",
                text="A pure Dawn Ember crystal still shines at the threshold. Let its warmth mend our wounds and restore our mana before the final battle.",
                next_node_id=None,
                action_trigger="HEAL_PARTY",
            ),
        },
        start_node_id="dcr_1",
    ),
    "null_singularity_boss_dlg": DialogueTree(
        id="null_singularity_boss_dlg",
        nodes={
            "nsb_1": DialogueNode(
                id="nsb_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="A living vortex of the Astral Void guards the Primal Wellspring! Ready everything you have!",
                next_node_id=None,
                action_trigger="START_COMBAT:null_singularity:stareater_wisp,comet_stalker",
            ),
        },
        start_node_id="nsb_1",
    ),
    "void_throne_locked": DialogueTree(
        id="void_throne_locked",
        nodes={
            "vtl_1": DialogueNode(
                id="vtl_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="The Null Singularity blocks the portal to the Terraformed Throne. Destroy it first.",
                next_node_id=None,
            ),
        },
        start_node_id="vtl_1",
    ),
    "vaelor_phase1_encounter": DialogueTree(
        id="vaelor_phase1_encounter",
        nodes={
            "vp1e_1": DialogueNode(
                id="vp1e_1",
                speaker_name="Vaelor Thorne",
                speaker_id="vaelor_astral",
                text="So the bastard prince reaches the Primal Wellspring at last! Look around, Rowan—every root, every star overhead bows to the Astral Regent!",
                next_node_id="vp1e_2",
            ),
            "vp1e_2": DialogueNode(
                id="vp1e_2",
                speaker_name="Rachel",
                speaker_id="rachel",
                text="You poisoned a King, broke an innocent Prelate, and tried to hollow out an entire world just to wear flesh!",
                next_node_id="vp1e_3",
            ),
            "vp1e_3": DialogueNode(
                id="vp1e_3",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="For my father, for Oakhaven, and for every soul in Aethelgard—your reign ends right here, Vaelor!",
                next_node_id=None,
                action_trigger="START_COMBAT:vaelor_astral_regent",
            ),
        },
        start_node_id="vp1e_1",
    ),
    "vaelor_phase2_transform": DialogueTree(
        id="vaelor_phase2_transform",
        nodes={
            "vp2t_1": DialogueNode(
                id="vp2t_1",
                speaker_name="Vaelor Thorne",
                speaker_id="vaelor_astral",
                text="Impossible... mortals wounding a Regent of the Void?! If this borrowed shell breaks, I shall drink the Primal Wellspring dry!",
                next_node_id="vp2t_2",
            ),
            "vp2t_2": DialogueNode(
                id="vp2t_2",
                speaker_name="Melissa",
                speaker_id="melissa",
                text="Careful! He's tearing off his physical form and absorbing the entire Wellspring—stand firm!",
                next_node_id="vp2t_3",
            ),
            "vp2t_3": DialogueNode(
                id="vp2t_3",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Together, Sunwardens! Strike the heart of the Devouring Constellation!",
                next_node_id=None,
                action_trigger="START_COMBAT:devouring_constellation",
            ),
        },
        start_node_id="vp2t_1",
    ),
    "vaelor_final_defeat_dialogue": DialogueTree(
        id="vaelor_final_defeat_dialogue",
        nodes={
            "vfdd_1": DialogueNode(
                id="vfdd_1",
                speaker_name="Devouring Constellation",
                speaker_id="vaelor_astral",
                text="NO... THE WELLSPRING... CLOSES... THIS REALM... BURNS TOO BRIGHT...",
                next_node_id="vfdd_2",
            ),
            "vfdd_2": DialogueNode(
                id="vfdd_2",
                speaker_name="Rachel",
                speaker_id="rachel",
                text="Look up—the violet rift is collapsing! Sunlight is breaking through over the High Capital!",
                next_node_id="vfdd_3",
            ),
            "vfdd_3": DialogueNode(
                id="vfdd_3",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="It is over. Come, my friends—let us return to the light of Aethelgard.",
                next_node_id=None,
                action_trigger="ENTER_MAP:aethelgard_coronation_hall:640:600",
            ),
        },
        start_node_id="vfdd_1",
    ),
    "epilogue_tomas_dlg": DialogueTree(
        id="epilogue_tomas_dlg",
        nodes={
            "etd_1": DialogueNode(
                id="etd_1",
                speaker_name="Elder Tomas",
                speaker_id="elder",
                text="Oakhaven's springs run crystal clear, Captain—Your Majesty. Even old Briarwood is sprouting clean green shoots again.",
                next_node_id=None,
            ),
        },
        start_node_id="etd_1",
    ),
    "epilogue_melissa_valora_dlg": DialogueTree(
        id="epilogue_melissa_valora_dlg",
        nodes={
            "emv_1": DialogueNode(
                id="emv_1",
                speaker_name="Melissa",
                speaker_id="melissa",
                text="With the Council purged, the Lyceum is opening its archives to rebuild the Wellspring wards across every province.",
                next_node_id="emv_2",
            ),
            "emv_2": DialogueNode(
                id="emv_2",
                speaker_name="Sister Valora",
                speaker_id="valora",
                text="And the Priory will stand beside the Crown—serving the living with compassion, never again in fear or fire.",
                next_node_id=None,
            ),
        },
        start_node_id="emv_1",
    ),
    "epilogue_jack_lyra_dlg": DialogueTree(
        id="epilogue_jack_lyra_dlg",
        nodes={
            "ejl_1": DialogueNode(
                id="ejl_1",
                speaker_name="Lyra",
                speaker_id="lyra",
                text="Jack already picked out the timber for our garden fence outside Oakhaven. Don't tell him, but I let him think he chose the spot himself.",
                next_node_id="ejl_2",
            ),
            "ejl_2": DialogueNode(
                id="ejl_2",
                speaker_name="Jack",
                speaker_id="jack",
                text="Hey—I heard that! Whenever the High Kingdom needs a bow, you know where to find us, Rowan.",
                next_node_id=None,
            ),
        },
        start_node_id="ejl_1",
    ),
    "coronation_epilogue_ceremony": DialogueTree(
        id="coronation_epilogue_ceremony",
        nodes={
            "cec_1": DialogueNode(
                id="cec_1",
                speaker_name="Commander Garrick",
                speaker_id="garrick",
                text="The court, the Lyceum, the Priory, and the frontier stand united. Prince Rowan, the Crown of Aethelgard awaits.",
                next_node_id="cec_2",
            ),
            "cec_2": DialogueNode(
                id="cec_2",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="I accept this crown not for blood alone, but for every companion who carried me here—and alongside the woman who saved my life and gave me a future.",
                next_node_id="cec_3",
            ),
            "cec_3": DialogueNode(
                id="cec_3",
                speaker_name="Rachel",
                speaker_id="rachel",
                text="Long live King Rowan... and together we shall guard this Golden Age of Aethelgard for as long as our stars shine.",
                next_node_id="cec_4",
            ),
            "cec_4": DialogueNode(
                id="cec_4",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="For Oakhaven. For the Sunwardens. For Aethelgard!",
                next_node_id=None,
                action_trigger="SET_FLAG:campaign_complete",
            ),
        },
        start_node_id="cec_1",
    ),
}

ACT5_ENEMIES: Final[dict[str, dict]] = {
    "ashen_overseer": {
        "name": "Ashen Overseer",
        "description": "Executioner of the Sanctum Threshold guarding the descent toward the Void Nexus.",
        "tier": EnemyTier.BOSS,
        "level": 25,
        "max_hp": 2350,
        "stats": Stats(max_hp=2350, max_mp=180, attack=72, defense=40, magic_attack=52, magic_defense=36, speed=20, crit_chance=0.12),
        "weaknesses": ["HOLY", "FROST"],
        "resistances": ["FIRE", "DARK"],
        "abilities": ["aegis_bash", "wisteria_blaze", "rally_guard", "basic_attack"],
        "exp_reward": 1350,
        "gold_reward": 1200,
        "loot_drops": [("elixir_of_dawn", 1.0)],
        "growth_per_level": Stats(max_hp=125, max_mp=15, attack=6, defense=4, magic_attack=5, magic_defense=3, speed=1, crit_chance=0.005),
    },
    "null_singularity": {
        "name": "Null Singularity",
        "description": "A living astral vortex sealing the approach to the Primal Wellspring.",
        "tier": EnemyTier.BOSS,
        "level": 26,
        "max_hp": 2600,
        "stats": Stats(max_hp=2600, max_mp=260, attack=60, defense=38, magic_attack=76, magic_defense=46, speed=22, crit_chance=0.12),
        "weaknesses": ["HOLY", "FIRE"],
        "resistances": ["DARK", "FROST"],
        "abilities": ["orchid_inferno", "petal_hex", "smoke_screen", "arcane_ward"],
        "exp_reward": 1500,
        "gold_reward": 1350,
        "loot_drops": [("elixir_of_dawn", 1.0)],
        "growth_per_level": Stats(max_hp=135, max_mp=20, attack=5, defense=4, magic_attack=7, magic_defense=4, speed=2, crit_chance=0.005),
    },
    "vaelor_astral_regent": {
        "name": "Lord Chancellor Vaelor",
        "description": "Supreme Astral Void infiltrator wielding borrowed royal regency and cosmic sorcery.",
        "tier": EnemyTier.BOSS,
        "level": 27,
        "max_hp": 2850,
        "stats": Stats(max_hp=2850, max_mp=300, attack=66, defense=40, magic_attack=80, magic_defense=48, speed=24, crit_chance=0.14),
        "weaknesses": ["HOLY", "FIRE"],
        "resistances": ["DARK", "FROST"],
        "abilities": ["wisteria_blaze", "petal_hex", "arcane_ward", "aegis_bash"],
        "exp_reward": 1700,
        "gold_reward": 1500,
        "loot_drops": [("elixir_of_dawn", 1.0)],
        "growth_per_level": Stats(max_hp=145, max_mp=22, attack=6, defense=4, magic_attack=7, magic_defense=4, speed=2, crit_chance=0.005),
    },
    "devouring_constellation": {
        "name": "Devouring Constellation",
        "description": "True Astral Void form of Vaelor Thorne fused with the Primal Wellspring.",
        "tier": EnemyTier.BOSS,
        "level": 28,
        "max_hp": 3400,
        "stats": Stats(max_hp=3400, max_mp=400, attack=76, defense=44, magic_attack=90, magic_defense=52, speed=25, crit_chance=0.15),
        "weaknesses": ["HOLY"],
        "resistances": ["DARK", "EARTH", "FROST"],
        "abilities": ["supernova", "orchid_inferno", "petal_hex", "root_slam"],
        "exp_reward": 2500,
        "gold_reward": 2500,
        "loot_drops": [("elixir_of_dawn", 1.0)],
        "growth_per_level": Stats(max_hp=160, max_mp=25, attack=7, defense=4, magic_attack=8, magic_defense=5, speed=2, crit_chance=0.005),
    },
}
