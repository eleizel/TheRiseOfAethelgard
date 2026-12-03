"""Act III (MQ9-MQ13: Bloodline and Broken Faith) — quests, dialogues, and enemies."""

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

ACT3_QUESTS: Final[dict[str, QuestDefinition]] = {
    "priory_of_broken_light": QuestDefinition(
        id="priory_of_broken_light",
        title="Priory of the Broken Light",
        category=QuestCategory.MAIN,
        description=(
            "Ascend to the Priory of the Broken Light, meet Sister Valora, and gain entry "
            "to the sealed Sunwarden chapel and catacombs."
        ),
        auto_start=True,
        prereq_quests=("the_second_wellspring",),
        steps=(
            QuestStep(
                id="enter_priory",
                description="Travel east from the scarred wellspring to Broken Light Priory",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="broken_light_priory",
            ),
            QuestStep(
                id="talk_valora_priory",
                description="Speak with Sister Valora in the Priory cloister",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="valora_priory_intro",
            ),
            QuestStep(
                id="enter_priory_chapel",
                description="Step inside the Priory Chapel infirmary",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="priory_chapel_interior",
            ),
        ),
        reward=QuestReward(
            exp=450,
            gold=400,
            flags=("mq9_complete",),
        ),
    ),
    "chronicles_of_the_oath": QuestDefinition(
        id="chronicles_of_the_oath",
        title="Chronicles of the Oath",
        category=QuestCategory.MAIN,
        description=(
            "Descend beneath the Priory with Sister Valora to recover the Tome of Solar Vigil "
            "and learn the true bond between the Sunwardens and the Crown."
        ),
        auto_start=True,
        prereq_quests=("priory_of_broken_light",),
        steps=(
            QuestStep(
                id="enter_priory_catacombs",
                description="Descend from the chapel into the Oath Catacombs",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="priory_catacombs_upper",
            ),
            QuestStep(
                id="purify_censers",
                description="Purify the 2 profaned liturgical censers in the catacombs",
                objective_type=ObjectiveType.FLAG_SET,
                target_id="priory_censers_unlocked",
            ),
            QuestStep(
                id="enter_reliquary_sanctum",
                description="Enter the Reliquary Sanctum beyond the sealed gate",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="priory_reliquary_sanctum",
            ),
            QuestStep(
                id="defeat_crimson_gargoyle",
                description="Defeat the Crimson Gargoyle guarding the Solar Reliquary",
                objective_type=ObjectiveType.KILL_ENEMY,
                target_id="crimson_gargoyle",
                required_count=1,
            ),
            QuestStep(
                id="claim_solar_tome",
                description="Claim the Tome of Solar Vigil and inspect the oath mural",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="valora_join_dialogue",
            ),
        ),
        reward=QuestReward(
            exp=650,
            gold=600,
            items={"sanctified_mace": 1},
            flags=("mq10_complete",),
        ),
    ),
    "the_maids_letter": QuestDefinition(
        id="the_maids_letter",
        title="The Maid's Letter",
        category=QuestCategory.MAIN,
        description=(
            "Follow the Priory parish record to Lindenbrook Village and uncover the truth "
            "about Rowan's mother and his true heritage."
        ),
        auto_start=True,
        prereq_quests=("chronicles_of_the_oath",),
        steps=(
            QuestStep(
                id="enter_lindenbrook",
                description="Travel south from Broken Light Priory to Lindenbrook Village",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="lindenbrook_village",
            ),
            QuestStep(
                id="talk_marta_lindenbrook",
                description="Speak with Old Marta in Lindenbrook square",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="marta_lindenbrook_dlg",
            ),
            QuestStep(
                id="enter_mother_cottage",
                description="Enter Rowan's mother's cottage",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="rowan_mother_cottage",
            ),
            QuestStep(
                id="open_heirloom_chest",
                description="Open the locked heirloom chest inside the cottage",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="rowan_lineage_revelation",
            ),
            QuestStep(
                id="visit_mothers_grave",
                description="Visit your mother's grave on the western hill with Rachel",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="rowan_rachel_grave_scene",
            ),
        ),
        reward=QuestReward(
            exp=500,
            gold=450,
            flags=("mq11_complete",),
        ),
    ),
    "siege_of_the_priory": QuestDefinition(
        id="siege_of_the_priory",
        title="Siege of the Priory",
        category=QuestCategory.MAIN,
        description=(
            "Return to Broken Light Priory and repel High Inquisitor Malcor's night assault "
            "sent to erase the last records of the royal heir."
        ),
        auto_start=True,
        prereq_quests=("the_maids_letter",),
        steps=(
            QuestStep(
                id="enter_priory_siege",
                description="Return north to defend Broken Light Priory from the siege",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="broken_light_priory_siege",
            ),
            QuestStep(
                id="defeat_malcor",
                description="Defeat High Inquisitor Malcor in the cloister courtyard",
                objective_type=ObjectiveType.KILL_ENEMY,
                target_id="high_inquisitor_malcor",
                required_count=1,
            ),
            QuestStep(
                id="tend_priory_wounded",
                description="Check on the wounded inside the courtyard after breaking the siege",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="priory_siege_aftermath",
            ),
        ),
        reward=QuestReward(
            exp=700,
            gold=650,
            items={"elixir_of_dawn": 2},
            flags=("mq12_complete",),
        ),
    ),
    "highwatch_spire": QuestDefinition(
        id="highwatch_spire",
        title="Highwatch Spire",
        category=QuestCategory.MAIN,
        description=(
            "Ascend Highwatch Spire to confront High Prelate Aldric before the Third Wellspring "
            "opens a wider breach into the Astral Void."
        ),
        auto_start=True,
        prereq_quests=("siege_of_the_priory",),
        steps=(
            QuestStep(
                id="enter_highwatch_stair",
                description="Ascend the Highwatch Base Stair east of the Priory",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="highwatch_base_stair",
            ),
            QuestStep(
                id="align_highwatch_prisms",
                description="Align the 2 Sun Prisms in the Astral Nave to unseal the summit",
                objective_type=ObjectiveType.FLAG_SET,
                target_id="highwatch_prisms_unlocked",
            ),
            QuestStep(
                id="enter_highwatch_summit",
                description="Climb to the Highwatch Spire Summit",
                objective_type=ObjectiveType.ENTER_MAP,
                target_id="highwatch_spire_summit",
            ),
            QuestStep(
                id="defeat_high_prelate_aldric",
                description="Defeat High Prelate Aldric at the spire summit",
                objective_type=ObjectiveType.KILL_ENEMY,
                target_id="high_prelate_aldric",
                required_count=1,
            ),
            QuestStep(
                id="hear_aldrics_confession",
                description="Hear High Prelate Aldric's final confession",
                objective_type=ObjectiveType.TALK_TO_NPC,
                target_id="aldric_confession_dialogue",
            ),
        ),
        reward=QuestReward(
            exp=950,
            gold=900,
            items={"sunwarden_royal_plate": 1, "elixir_of_dawn": 2},
            flags=("act3_complete", "capital_route_open"),
        ),
    ),
}

ACT3_DIALOGUES: Final[dict[str, DialogueTree]] = {
    "east_altar_exit_locked": DialogueTree(
        id="east_altar_exit_locked",
        nodes={
            "eal_1": DialogueNode(
                id="eal_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="We can't leave the Second Wellspring until the Rift Warden is banished and we examine the basin.",
                next_node_id=None,
            ),
        },
        start_node_id="eal_1",
    ),
    "valora_priory_intro": DialogueTree(
        id="valora_priory_intro",
        nodes={
            "vpi_1": DialogueNode(
                id="vpi_1",
                speaker_name="Sister Valora",
                speaker_id="valora",
                text="Hold—you bear a Sunwarden crest, yet there is no blood on your cloaks from Whitebridge. Who are you?",
                next_node_id="vpi_2",
            ),
            "vpi_2": DialogueNode(
                id="vpi_2",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Captain Rowan. We stopped Solarius's purge and witnessed an Astral Void herald step out of the Eastern Wellspring.",
                next_node_id="vpi_3",
            ),
            "vpi_3": DialogueNode(
                id="vpi_3",
                speaker_name="Sister Valora",
                speaker_id="valora",
                text="Then my darkest fear is true... High Prelate Aldric has been led astray—or worse. The ancient Tome of Solar Vigil rests in the Oath Catacombs beneath our chapel, if you will help me recover it.",
                next_node_id=None,
                action_trigger="SET_FLAG:priory_catacombs_unlocked",
            ),
        },
        start_node_id="vpi_1",
    ),
    "priory_catacombs_locked": DialogueTree(
        id="priory_catacombs_locked",
        nodes={
            "pcl_1": DialogueNode(
                id="pcl_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="The chapel trapdoor to the Oath Catacombs is locked. Speak with Sister Valora in the cloister first.",
                next_node_id=None,
            ),
        },
        start_node_id="pcl_1",
    ),
    "priory_censer_1_dlg": DialogueTree(
        id="priory_censer_1_dlg",
        nodes={
            "pc1_1": DialogueNode(
                id="pc1_1",
                speaker_name="Sister Valora",
                speaker_id="valora",
                text="By the Dawn's Ember—I cleanse this western censer of violet taint.",
                next_node_id=None,
                action_trigger="PUZZLE_NODE:priory_censer_1:priory_censer_:2:priory_censers_unlocked",
            ),
        },
        start_node_id="pc1_1",
    ),
    "priory_censer_2_dlg": DialogueTree(
        id="priory_censer_2_dlg",
        nodes={
            "pc2_1": DialogueNode(
                id="pc2_1",
                speaker_name="Sister Valora",
                speaker_id="valora",
                text="The eastern censer burns gold again! The gate to the Reliquary Sanctum is unsealed.",
                next_node_id=None,
                action_trigger="PUZZLE_NODE:priory_censer_2:priory_censer_:2:priory_censers_unlocked",
            ),
        },
        start_node_id="pc2_1",
    ),
    "priory_reliquary_locked": DialogueTree(
        id="priory_reliquary_locked",
        nodes={
            "prl_1": DialogueNode(
                id="prl_1",
                speaker_name="Sister Valora",
                speaker_id="valora",
                text="Both liturgical censers in these catacombs must be purified before the Reliquary Sanctum opens.",
                next_node_id=None,
            ),
        },
        start_node_id="prl_1",
    ),
    "crimson_gargoyle_boss_dlg": DialogueTree(
        id="crimson_gargoyle_boss_dlg",
        nodes={
            "cgb_1": DialogueNode(
                id="cgb_1",
                speaker_name="Sister Valora",
                speaker_id="valora",
                text="The Crimson Gargoyle guarding the reliquary has awakened with abyssal malice! Stand behind my wards!",
                next_node_id=None,
                action_trigger="START_COMBAT:crimson_gargoyle:cathedral_imp,belltower_gargoyle",
            ),
        },
        start_node_id="cgb_1",
    ),
    "valora_join_dialogue": DialogueTree(
        id="valora_join_dialogue",
        nodes={
            "vjd_1": DialogueNode(
                id="vjd_1",
                speaker_name="Sister Valora",
                speaker_id="valora",
                text="Look at this carved oath mural—and how the Solar Reliquary hums when Rowan draws near! The Sunwardens answered only to the direct bloodline of the Crown.",
                next_node_id="vjd_2",
            ),
            "vjd_2": DialogueNode(
                id="vjd_2",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="That can't be—I was raised a soldier, and my mother was a humble village seamstress... wasn't she?",
                next_node_id="vjd_3",
            ),
            "vjd_3": DialogueNode(
                id="vjd_3",
                speaker_name="Sister Valora",
                speaker_id="valora",
                text="Wait... your mother's parish record is tucked inside this Tome: Lindenbrook Village, just south of here. Take the Tome of Solar Vigil, and let my prayers march beside you.",
                next_node_id="vjd_4",
                action_trigger="GIVE_ITEM:solar_vigil_tome:1",
            ),
            "vjd_4": DialogueNode(
                id="vjd_4",
                speaker_name="Sister Valora",
                speaker_id="valora",
                text="We'll uncover the truth of your birth in Lindenbrook together.",
                next_node_id=None,
                action_trigger="UNLOCK_CHAR:valora",
            ),
        },
        start_node_id="vjd_1",
    ),
    "priory_south_locked": DialogueTree(
        id="priory_south_locked",
        nodes={
            "psl_1": DialogueNode(
                id="psl_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Let's recover the Tome of Solar Vigil with Sister Valora before riding south.",
                next_node_id=None,
            ),
        },
        start_node_id="psl_1",
    ),
    "marta_lindenbrook_dlg": DialogueTree(
        id="marta_lindenbrook_dlg",
        nodes={
            "mld_1": DialogueNode(
                id="mld_1",
                speaker_name="Old Marta",
                speaker_id="elder",
                text="Rowan... bless my eyes, you have your mother's kindness and the late King's stubborn brow. She kept a locked chest in the old cottage before she passed.",
                next_node_id="mld_2",
            ),
            "mld_2": DialogueNode(
                id="mld_2",
                speaker_name="Old Marta",
                speaker_id="elder",
                text="Take this brass key. It is time you read what she hid from the Royal Council.",
                next_node_id=None,
                action_trigger="SET_FLAG:marta_cottage_key",
            ),
        },
        start_node_id="mld_1",
    ),
    "marta_cottage_locked": DialogueTree(
        id="marta_cottage_locked",
        nodes={
            "mcl_1": DialogueNode(
                id="mcl_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="The cottage door is locked. Let's speak with Old Marta in the village square.",
                next_node_id=None,
            ),
        },
        start_node_id="mcl_1",
    ),
    "rowan_lineage_revelation": DialogueTree(
        id="rowan_lineage_revelation",
        nodes={
            "rlr_1": DialogueNode(
                id="rlr_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="A false bottom in the chest... A sealed letter in my mother's hand, and a Royal Signet Ring bearing the King's personal crest.",
                next_node_id="rlr_2",
                action_trigger="GIVE_ITEM:maid_testament_letter:1",
            ),
            "rlr_2": DialogueNode(
                id="rlr_2",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="\"To my son Rowan: the King loved a simple palace maid, and you are his firstborn. We hid your name so the Council's daggers would never find you.\"",
                next_node_id="rlr_3",
                action_trigger="GIVE_ITEM:royal_signet_ring:1",
            ),
            "rlr_3": DialogueNode(
                id="rlr_3",
                speaker_name="Rachel",
                speaker_id="rachel",
                text="If the Council learned of this... No wonder Vaelor Thorne sent you to die on that border expedition! Step outside with me for a moment, Rowan—let's visit her grave.",
                next_node_id=None,
                action_trigger="SET_FLAG:lineage_revealed",
            ),
        },
        start_node_id="rlr_1",
    ),
    "rowan_rachel_grave_scene": DialogueTree(
        id="rowan_rachel_grave_scene",
        nodes={
            "rrg_1": DialogueNode(
                id="rrg_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="I'm no prince, Rachel. Just a bastard captain whose mother scrubbed stone floors so I could breathe.",
                next_node_id="rrg_2",
            ),
            "rrg_2": DialogueNode(
                id="rrg_2",
                speaker_name="Rachel",
                speaker_id="rachel",
                text="You were worthy of a crown long before you opened that chest, Rowan. Remember your oath to me? Whatever throne awaits—or whatever storm—we face it hand in hand.",
                next_node_id="rrg_3",
            ),
            "rrg_3": DialogueNode(
                id="rrg_3",
                speaker_name="Jack",
                speaker_id="jack",
                text="Rowan! Smoke on the northern ridge—inquisitors are marching on Broken Light Priory! We have to ride back now!",
                next_node_id=None,
                action_trigger="SET_FLAG:priory_siege_active",
            ),
        },
        start_node_id="rrg_1",
    ),
    "lindenbrook_north_locked": DialogueTree(
        id="lindenbrook_north_locked",
        nodes={
            "lnl_1": DialogueNode(
                id="lnl_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Let's check the heirloom chest in my mother's cottage and visit her grave before heading north.",
                next_node_id=None,
            ),
        },
        start_node_id="lnl_1",
    ),
    "malcor_siege_boss_dlg": DialogueTree(
        id="malcor_siege_boss_dlg",
        nodes={
            "msb_1": DialogueNode(
                id="msb_1",
                speaker_name="High Inquisitor Malcor",
                speaker_id="malcor",
                text="Burn every archive and cut down the traitor Valora! None may carry tales of the King's bastard to the capital!",
                next_node_id="msb_2",
            ),
            "msb_2": DialogueNode(
                id="msb_2",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="You're too late, Malcor! Tell us where High Prelate Aldric hides!",
                next_node_id=None,
                action_trigger="START_COMBAT:high_inquisitor_malcor:penitent_zealot,chorus_of_damned",
            ),
        },
        start_node_id="msb_1",
    ),
    "priory_siege_aftermath": DialogueTree(
        id="priory_siege_aftermath",
        nodes={
            "psa_1": DialogueNode(
                id="psa_1",
                speaker_name="Lyra",
                speaker_id="lyra",
                text="That's the last bandage, Jack. When those inquisitors surrounded the gate, I thought... I was terrified I'd lose you.",
                next_node_id="psa_2",
            ),
            "psa_2": DialogueNode(
                id="psa_2",
                speaker_name="Jack",
                speaker_id="jack",
                text="Lyra, listen to me—if we survive what's waiting up on Highwatch Spire, there's something I need to tell you...",
                next_node_id="psa_3",
            ),
            "psa_3": DialogueNode(
                id="psa_3",
                speaker_name="Sister Valora",
                speaker_id="valora",
                text="Forgive the interruption—Malcor carried orders to reinforce Highwatch Spire to the east. High Prelate Aldric is already opening the Third Wellspring!",
                next_node_id=None,
                action_trigger="HEAL_PARTY",
            ),
        },
        start_node_id="psa_1",
    ),
    "priory_east_locked": DialogueTree(
        id="priory_east_locked",
        nodes={
            "pel_1": DialogueNode(
                id="pel_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="We cannot march up Highwatch Spire until we break the siege and defeat High Inquisitor Malcor.",
                next_node_id=None,
            ),
        },
        start_node_id="pel_1",
    ),
    "hw_prism_1_dlg": DialogueTree(
        id="hw_prism_1_dlg",
        nodes={
            "hp1_1": DialogueNode(
                id="hp1_1",
                speaker_name="Melissa",
                speaker_id="melissa",
                text="The western Sun Prism locks into alignment, cutting through the violet haze.",
                next_node_id=None,
                action_trigger="PUZZLE_NODE:hw_prism_1:hw_prism_:2:highwatch_prisms_unlocked",
            ),
        },
        start_node_id="hp1_1",
    ),
    "hw_prism_2_dlg": DialogueTree(
        id="hw_prism_2_dlg",
        nodes={
            "hp2_1": DialogueNode(
                id="hp2_1",
                speaker_name="Melissa",
                speaker_id="melissa",
                text="Both Sun Prisms converge! The barrier to Highwatch Spire Summit is shattered!",
                next_node_id=None,
                action_trigger="PUZZLE_NODE:hw_prism_2:hw_prism_:2:highwatch_prisms_unlocked",
            ),
        },
        start_node_id="hp2_1",
    ),
    "highwatch_summit_locked": DialogueTree(
        id="highwatch_summit_locked",
        nodes={
            "hsl_1": DialogueNode(
                id="hsl_1",
                speaker_name="Melissa",
                speaker_id="melissa",
                text="A golden-violet seal blocks the stairs to the summit. Align both Sun Prisms in the Astral Nave.",
                next_node_id=None,
            ),
        },
        start_node_id="hsl_1",
    ),
    "aldric_boss_encounter": DialogueTree(
        id="aldric_boss_encounter",
        nodes={
            "abe_1": DialogueNode(
                id="abe_1",
                speaker_name="High Prelate Aldric",
                speaker_id="high_prelate",
                text="Blind fools! Do you not see the celestial chorus descending to save our dying realm? Kneel before the Astral Dawn!",
                next_node_id="abe_2",
            ),
            "abe_2": DialogueNode(
                id="abe_2",
                speaker_name="Sister Valora",
                speaker_id="valora",
                text="High Prelate! Those aren't angels—you're being hollowed out! Rowan, we have to break the astral trance binding his mind!",
                next_node_id=None,
                action_trigger="START_COMBAT:high_prelate_aldric:chorus_of_damned,void_mirror",
            ),
        },
        start_node_id="abe_1",
    ),
    "aldric_confession_dialogue": DialogueTree(
        id="aldric_confession_dialogue",
        nodes={
            "acd_1": DialogueNode(
                id="acd_1",
                speaker_name="High Prelate Aldric",
                speaker_id="high_prelate",
                text="Ngh... The blinding light... it's fading. What... what are those winged shadows in the sky? They aren't seraphim...",
                next_node_id="acd_2",
            ),
            "acd_2": DialogueNode(
                id="acd_2",
                speaker_name="Sister Valora",
                speaker_id="valora",
                text="Your Grace, who gave you the ritual scrolls? Who told you the Blight would save Aethelgard?",
                next_node_id="acd_3",
            ),
            "acd_3": DialogueNode(
                id="acd_3",
                speaker_name="High Prelate Aldric",
                speaker_id="high_prelate",
                text="Royal Counselor Vaelor Thorne... He whispered to me for years... He poisoned the King himself in the Royal Crypts so no heir could stop his Regency... Forgive me... stop Vaelor before the coronation...",
                next_node_id="acd_4",
            ),
            "acd_4": DialogueNode(
                id="acd_4",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="Rest in peace, Aldric. Vaelor Thorne used you—and now we march straight for the High Capital to unmask him.",
                next_node_id=None,
                action_trigger="SET_FLAG:aldric_confessed",
            ),
        },
        start_node_id="acd_1",
    ),
    "highwatch_capital_locked": DialogueTree(
        id="highwatch_capital_locked",
        nodes={
            "hcl_1": DialogueNode(
                id="hcl_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text="High Prelate Aldric still channels the spire's conduit. Defeat him and learn the truth before marching on the High Capital.",
                next_node_id=None,
            ),
        },
        start_node_id="hcl_1",
    ),
}

ACT3_ENEMIES: Final[dict[str, dict]] = {
    "cathedral_imp": {
        "name": "Cathedral Imp",
        "tier": EnemyTier.MINION,
        "level": 14,
        "max_hp": 195,
        "stats": Stats(max_hp=195, max_mp=55, attack=36, defense=18, magic_attack=30, magic_defense=22, speed=20, crit_chance=0.11),
        "weaknesses": ["HOLY", "FROST"],
        "resistances": ["DARK", "FIRE"],
        "abilities": ["petal_hex", "violet_ember", "basic_attack"],
        "exp_reward": 135,
        "gold_reward": 105,
        "loot_drops": [("mana_draught", 0.50), ("tarnished_censer_fragment", 0.50)],
        "growth_per_level": Stats(max_hp=20, max_mp=5, attack=4, defense=2, magic_attack=4, magic_defense=2, speed=2, crit_chance=0.004),
    },
    "belltower_gargoyle": {
        "name": "Belltower Gargoyle",
        "tier": EnemyTier.MINION,
        "level": 15,
        "max_hp": 240,
        "stats": Stats(max_hp=240, max_mp=40, attack=42, defense=28, magic_attack=18, magic_defense=20, speed=15, crit_chance=0.08),
        "weaknesses": ["EARTH", "HOLY"],
        "resistances": ["PHYSICAL", "FIRE"],
        "abilities": ["shield_slam", "aegis_bash", "basic_attack"],
        "exp_reward": 148,
        "gold_reward": 118,
        "loot_drops": [("healing_poultice", 0.55), ("tarnished_censer_fragment", 0.50)],
        "growth_per_level": Stats(max_hp=24, max_mp=4, attack=4, defense=3, magic_attack=2, magic_defense=2, speed=1, crit_chance=0.004),
    },
    "crimson_gargoyle": {
        "name": "Crimson Gargoyle",
        "tier": EnemyTier.BOSS,
        "level": 16,
        "max_hp": 1050,
        "stats": Stats(max_hp=1050, max_mp=120, attack=52, defense=32, magic_attack=34, magic_defense=26, speed=17, crit_chance=0.11),
        "weaknesses": ["HOLY", "FROST"],
        "resistances": ["PHYSICAL", "FIRE"],
        "abilities": ["aegis_bash", "flame_lance", "rally_guard", "basic_attack"],
        "exp_reward": 520,
        "gold_reward": 480,
        "loot_drops": [("elixir_of_dawn", 1.0)],
        "growth_per_level": Stats(max_hp=75, max_mp=12, attack=5, defense=3, magic_attack=4, magic_defense=3, speed=1, crit_chance=0.005),
    },
    "chorus_of_damned": {
        "name": "Chorus of the Damned",
        "tier": EnemyTier.MINION,
        "level": 16,
        "max_hp": 225,
        "stats": Stats(max_hp=225, max_mp=95, attack=28, defense=20, magic_attack=46, magic_defense=30, speed=18, crit_chance=0.09),
        "weaknesses": ["HOLY", "PHYSICAL"],
        "resistances": ["DARK", "FROST"],
        "abilities": ["wisteria_blaze", "petal_hex", "smoke_screen"],
        "exp_reward": 160,
        "gold_reward": 130,
        "loot_drops": [("panacea_herbs", 0.50), ("tarnished_censer_fragment", 0.50)],
        "growth_per_level": Stats(max_hp=22, max_mp=8, attack=3, defense=2, magic_attack=5, magic_defense=3, speed=1, crit_chance=0.004),
    },
    "high_inquisitor_malcor": {
        "name": "High Inquisitor Malcor",
        "description": "Ruthless human commander dispatched to raze Broken Light Priory.",
        "tier": EnemyTier.BOSS,
        "level": 18,
        "max_hp": 1220,
        "stats": Stats(max_hp=1220, max_mp=140, attack=58, defense=34, magic_attack=40, magic_defense=30, speed=18, crit_chance=0.12),
        "weaknesses": ["DARK", "FIRE"],
        "resistances": ["HOLY", "PHYSICAL"],
        "abilities": ["holy_brand", "aegis_bash", "sunwarden_bastion", "basic_attack"],
        "exp_reward": 620,
        "gold_reward": 560,
        "loot_drops": [("elixir_of_dawn", 1.0)],
        "growth_per_level": Stats(max_hp=80, max_mp=12, attack=5, defense=4, magic_attack=4, magic_defense=3, speed=1, crit_chance=0.005),
    },
    "high_prelate_aldric": {
        "name": "High Prelate Aldric",
        "description": "The human High Prelate manipulated into channeling the Astral Void atop Highwatch Spire.",
        "tier": EnemyTier.BOSS,
        "level": 20,
        "max_hp": 1480,
        "stats": Stats(max_hp=1480, max_mp=220, attack=50, defense=34, magic_attack=62, magic_defense=38, speed=19, crit_chance=0.11),
        "weaknesses": ["DARK", "PHYSICAL"],
        "resistances": ["HOLY", "FROST"],
        "abilities": ["holy_brand", "orchid_inferno", "arcane_ward", "petal_hex"],
        "exp_reward": 820,
        "gold_reward": 750,
        "loot_drops": [("elixir_of_dawn", 1.0)],
        "growth_per_level": Stats(max_hp=90, max_mp=18, attack=5, defense=3, magic_attack=6, magic_defense=4, speed=1, crit_chance=0.005),
    },
}
