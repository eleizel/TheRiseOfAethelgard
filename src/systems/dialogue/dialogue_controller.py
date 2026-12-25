"""Pure-domain controller for dialogue state routing, encounter guards, and action triggers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Final

from src.core.fsm import GameMode
from src.data.dialogues import get_dialogue_tree
from src.data.enemies import ENEMY_TEMPLATES, create_enemy, scaled_boss_level
from src.data.story.amberfell_lore_data import resolve_amberfell_lore_dialogue
from src.data.story.oakhaven_lore_data import resolve_oakhaven_lore_dialogue
from src.systems.combat.round_combat import RoundCombat
from src.systems.dialogue.dialogue_models import DialogueNode, DialogueTree

if TYPE_CHECKING:
    from src.core.session import GameSession


SCRIPTED_COMBAT_GUARDS: Final[dict[str, tuple[str, str]]] = {
    "START_BOSS_COMBAT": ("shadow_in_briarwood", "kill_corrupted_treant"),
    "START_SPECIAL_COMBAT": ("briarwood_monolith", "kill_mandragora_matron"),
    "START_ROOT_GOLIATH_COMBAT": ("whispers_in_the_roots", "defeat_root_guardian"),
    "START_COMBAT:council_captain_varrick:council_halberdier,council_halberdier": (
        "the_seal_in_the_ashes",
        "defeat_captain_varrick",
    ),
    "START_COMBAT:verdant_abomination:mire_ghoul,leech_husk": (
        "tracks_in_greywood",
        "defeat_verdant_abomination",
    ),
    "START_COMBAT:inquisitor_automaton:clockwork_flayer,possessed_grimoire": (
        "lyceum_archive",
        "defeat_inquisitor_automaton",
    ),
    "START_COMBAT:inquisitor_solarius:penitent_zealot,penitent_zealot": (
        "purge_of_whitebridge",
        "defeat_solarius",
    ),
    "START_COMBAT:rift_warden:stareater_wisp,comet_stalker": (
        "the_second_wellspring",
        "defeat_rift_warden",
    ),
    "START_COMBAT:crimson_gargoyle:cathedral_imp,belltower_gargoyle": (
        "chronicles_of_the_oath",
        "defeat_crimson_gargoyle",
    ),
    "START_COMBAT:high_inquisitor_malcor:penitent_zealot,chorus_of_damned": (
        "siege_of_the_priory",
        "defeat_malcor",
    ),
    "START_COMBAT:high_prelate_aldric:chorus_of_damned,void_mirror": (
        "highwatch_spire",
        "defeat_high_prelate_aldric",
    ),
    "START_COMBAT:drowned_patriarch:drowned_skulls,retching_alchemist": (
        "veins_beneath_the_walls",
        "defeat_drowned_patriarch",
    ),
    "START_COMBAT:carrion_behemoth:crypt_lurker,amalgam_of_veins": (
        "the_royal_crypts",
        "defeat_carrion_behemoth",
    ),
    "START_COMBAT:baroness_vespera:hemomancer_acolyte,sanguine_thrall": (
        "tower_of_the_veil",
        "defeat_baroness_vespera",
    ),
    "START_COMBAT:rift_warden:celestial_hermit,comet_stalker": (
        "trial_of_the_regent",
        "defeat_regent_vanguard",
    ),
    "START_COMBAT:ashen_overseer:chorus_of_damned,amalgam_of_veins": (
        "sanctum_of_ancient_kings",
        "defeat_ashen_overseer",
    ),
    "START_COMBAT:null_singularity:stareater_wisp,comet_stalker": (
        "pillars_of_the_void",
        "defeat_null_singularity",
    ),
    "START_COMBAT:vaelor_astral_regent": (
        "the_terraformed_throne",
        "defeat_vaelor_phase1",
    ),
    "START_COMBAT:devouring_constellation": (
        "the_terraformed_throne",
        "defeat_vaelor_phase2",
    ),
    "START_COMBAT:flayed_duelist:council_halberdier,crypt_lurker": (
        "sq1_smuggler_tunnels",
        "defeat_flayed_duelist",
    ),
    "START_COMBAT:molten_sovereign:slag_homunculus,furnace_warden": (
        "sq2_deepforge_vein",
        "defeat_molten_sovereign",
    ),
    "START_COMBAT:brass_tyrant_mk4:clockwork_flayer,possessed_grimoire": (
        "sq3_runaway_experiment",
        "defeat_brass_tyrant",
    ),
    "START_COMBAT:blood_god_avatar:hemomancer_acolyte,sanguine_thrall": (
        "sq4_phantom_regent_ballad",
        "defeat_blood_god_avatar",
    ),
    "START_COMBAT:blightmane_alpha:rotting_woodwose": (
        "sq5_hunt_briarwood_stalker",
        "defeat_blightmane_alpha",
    ),
    "START_COMBAT:obsidian_reliquary_warden:belltower_gargoyle": (
        "sq6_hunt_priory_gargoyle",
        "defeat_obsidian_warden",
    ),
    "START_COMBAT:abyssal_cistern_maw:drowned_skulls": (
        "sq7_hunt_aqueduct_leviathan",
        "defeat_abyssal_maw",
    ),
    "START_COMBAT:echo_of_the_first_star:celestial_hermit,stareater_wisp": (
        "sq11_echo_of_the_first_star",
        "defeat_echo_first_star",
    ),
}

DEFEATED_ENCOUNTER_DIALOGUES: Final[dict[str, tuple[str, str, str]]] = {
    "treant_boss": (
        "shadow_in_briarwood",
        "kill_corrupted_treant",
        "The corrupted treant has already been felled. Only quiet, blackened roots remain.",
    ),
    "special_encounter": (
        "briarwood_monolith",
        "kill_mandragora_matron",
        "The ancient monolith stands silent now, its foul energy completely dissipated.",
    ),
    "root_goliath_boss": (
        "whispers_in_the_roots",
        "defeat_root_guardian",
        "The Root Goliath lies shattered among the granite roots. The way to the Blight Font is clear.",
    ),
    "varrick_boss_encounter": (
        "the_seal_in_the_ashes",
        "defeat_captain_varrick",
        "Captain Varrick's detachment has been routed. The bridge into Amberfell Pass stands open.",
    ),
    "greywood_boss_encounter": (
        "tracks_in_greywood",
        "defeat_verdant_abomination",
        "The Verdant Abomination lies slain beneath the dormant Seeding Spire.",
    ),
    "lyceum_automaton_boss": (
        "lyceum_archive",
        "defeat_inquisitor_automaton",
        "The shattered Inquisitor Automaton sparks quietly beside the Astral Orrery.",
    ),
    "whitebridge_solarius_boss": (
        "purge_of_whitebridge",
        "defeat_solarius",
        "Inquisitor Solarius has been defeated and the fires of Whitebridge are dying down.",
    ),
    "rift_warden_boss_dlg": (
        "the_second_wellspring",
        "defeat_rift_warden",
        "The Rift Warden has been banished back beyond the veil, leaving the scarred basin quiet.",
    ),
    "crimson_gargoyle_boss_dlg": (
        "chronicles_of_the_oath",
        "defeat_crimson_gargoyle",
        "The Crimson Gargoyle lies shattered before the Solar Reliquary.",
    ),
    "malcor_siege_boss_dlg": (
        "siege_of_the_priory",
        "defeat_malcor",
        "High Inquisitor Malcor's siege force has been broken in the cloister.",
    ),
    "aldric_boss_encounter": (
        "highwatch_spire",
        "defeat_high_prelate_aldric",
        "High Prelate Aldric lies fallen beneath the violet spire, freed at last from the Astral Void's trance.",
    ),
    "drowned_patriarch_boss_dlg": (
        "veins_beneath_the_walls",
        "defeat_drowned_patriarch",
        "The Drowned Patriarch has been felled; the blackwater cistern lies still.",
    ),
    "carrion_behemoth_boss_dlg": (
        "the_royal_crypts",
        "defeat_carrion_behemoth",
        "The Carrion Behemoth lies destroyed beside the King's sarcophagus.",
    ),
    "vespera_boss_encounter": (
        "tower_of_the_veil",
        "defeat_baroness_vespera",
        "Baroness Vespera has fallen; the Veil Illusion Prism awaits shattering.",
    ),
    "trial_of_the_regent_dialogue": (
        "trial_of_the_regent",
        "defeat_regent_vanguard",
        "Vaelor Thorne's mask has been burned away before the court and his vanguard destroyed.",
    ),
    "ashen_overseer_boss_dlg": (
        "sanctum_of_ancient_kings",
        "defeat_ashen_overseer",
        "The Ashen Overseer lies broken upon the threshold bridge.",
    ),
    "null_singularity_boss_dlg": (
        "pillars_of_the_void",
        "defeat_null_singularity",
        "The Null Singularity has collapsed, leaving the portal to the Primal Wellspring clear.",
    ),
    "vaelor_phase1_encounter": (
        "the_terraformed_throne",
        "defeat_vaelor_phase1",
        "Lord Chancellor Vaelor has already been banished from the Primal Wellspring.",
    ),
    "sq1_flayed_duelist_boss": (
        "sq1_smuggler_tunnels",
        "defeat_flayed_duelist",
        "The Flayed Duelist lies defeated. Smuggler's Pass is clear.",
    ),
    "sq2_molten_sovereign_boss": (
        "sq2_deepforge_vein",
        "defeat_molten_sovereign",
        "The Molten Sovereign has cooled to slag beside the Deepforge anvil.",
    ),
    "sq3_brass_tyrant_boss": (
        "sq3_runaway_experiment",
        "defeat_brass_tyrant",
        "The Brass Tyrant Mk. IV lies powered down amid the ley ruins.",
    ),
    "sq4_blood_avatar_boss": (
        "sq4_phantom_regent_ballad",
        "defeat_blood_god_avatar",
        "The Crimson Pact Avatar has been banished from the Highroad Waystation.",
    ),
    "sq5_blightmane_encounter": (
        "sq5_hunt_briarwood_stalker",
        "defeat_blightmane_alpha",
        "The Blightmane Alpha has already been slain along the southern pass.",
    ),
    "sq6_warden_encounter": (
        "sq6_hunt_priory_gargoyle",
        "defeat_obsidian_warden",
        "The Obsidian Reliquary Warden lies shattered outside the ossuary.",
    ),
    "sq7_maw_encounter": (
        "sq7_hunt_aqueduct_leviathan",
        "defeat_abyssal_maw",
        "The Abyssal Cistern Maw has been felled; the blackwater is still.",
    ),
    "sq11_echo_boss_encounter": (
        "sq11_echo_of_the_first_star",
        "defeat_echo_first_star",
        "The Echo of the First Star has dissolved into quiet starlight.",
    ),
}

_TURNIN_ROUTES: Final[dict[str, tuple[str, str, str]]] = {
    "sq5_bounty_intro": ("sq5_hunt_briarwood_stalker", "turnin_sq5", "sq5_bounty_turnin"),
    "sq6_bounty_intro": ("sq6_hunt_priory_gargoyle", "turnin_sq6", "sq6_bounty_turnin"),
    "sq7_bounty_intro": ("sq7_hunt_aqueduct_leviathan", "turnin_sq7", "sq7_bounty_turnin"),
    "sq8_oakhaven_intro": ("sq8_oakhaven_letters", "turnin_sq8", "sq8_oakhaven_turnin"),
    "sq9_psalter_intro": ("sq9_torn_psalter", "turnin_sq9", "sq9_psalter_turnin"),
    "sq10_lanterns_intro": ("sq10_lanterns_of_the_lower_ward", "turnin_sq10", "sq10_lanterns_turnin"),
}

_EPILOGUE_CAMEOS: Final[dict[str, tuple[str, str]]] = {
    "epilogue_wave2_caelen": ("caelen", "sq1_complete"),
    "epilogue_wave2_goran": ("goran", "sq2_complete"),
    "epilogue_wave2_thaddeus": ("thaddeus", "sq3_complete"),
    "epilogue_wave2_zephyr": ("zephyr", "sq4_complete"),
}

_HUNT_GUARDS: Final[dict[str, tuple[str, str]]] = {
    "sq5_blightmane_encounter": (
        "sq5_started",
        "Fresh claw marks scar the stone here, but the beast isn't out yet. Check the Amberfell bounty clerk.",
    ),
    "sq6_warden_encounter": (
        "sq6_started",
        "An obsidian gargoyle statue looms motionless beside the ossuary.",
    ),
    "sq7_maw_encounter": (
        "sq7_started",
        "Deep ripples stir the cistern water. Ask the Safehouse resistance broker about rumors here.",
    ),
}

_RECRUIT_GUARDS: Final[dict[str, tuple[str, str, str, str, str]]] = {
    "sq1_caelen_recruit": (
        "sq1_smuggler_tunnels",
        "defeat_flayed_duelist",
        "caelen",
        "We're pinned down! Clear The Flayed Duelist in the tunnel first, then we can talk.",
        "The secret passage between Amberfell and Oakhaven is open whenever you need it.",
    ),
    "sq2_goran_recruit": (
        "sq2_deepforge_vein",
        "defeat_molten_sovereign",
        "goran",
        "The Molten Sovereign is still raging by the anvil! Bring it down first!",
        "The Deepforge miners are safe and heading back to Amberfell.",
    ),
    "sq3_thaddeus_recruit": (
        "sq3_runaway_experiment",
        "defeat_brass_tyrant",
        "thaddeus",
        "Whoa—my Brass Tyrant Mk. IV is still rampaging! Shut it down first!",
        "My leyline flasks are packed and ready whenever you need them.",
    ),
    "sq4_zephyr_recruit": (
        "sq4_phantom_regent_ballad",
        "defeat_blood_god_avatar",
        "zephyr",
        "Those cultists summoned a Crimson Pact Avatar! Defeat it first so I can grab my lute!",
        "My lute's tuned and my bow's strung—onward to the capital!",
    ),
}


def make_single_node_tree(tree_id: str, text: str) -> DialogueTree:
    """Create a transient single-node Rowan narrator/message dialogue tree."""
    return DialogueTree(
        id=tree_id,
        nodes={
            "msg_1": DialogueNode(
                id="msg_1",
                speaker_name="Rowan",
                speaker_id="rowan",
                text=text,
                next_node_id=None,
            )
        },
        start_node_id="msg_1",
    )


@dataclass(frozen=True)
class DialogueStartOutcome:
    """Result of resolving and guarding a dialogue start request."""

    tree: DialogueTree
    is_single_node_guard: bool = False


@dataclass(frozen=True)
class TriggerOutcome:
    """Side-effect instructions returned to the view after executing a domain trigger."""

    blocked_by_guard: bool = False
    advance_to_node_id: str | None = None
    start_rest_fade: bool = False
    single_node_message: tuple[str, str] | None = None


class DialogueController:
    """Pure-domain service for dialogue resolution, progression guards, and action triggers."""

    def __init__(self, session: GameSession) -> None:
        self.session = session

    def resolve_tree_id(self, tree_id: str) -> str:
        qm = self.session.quest_manager
        if tree_id == "elder_tomas":
            if qm.is_step_active("shadow_in_briarwood", "report_to_tomas"):
                return "elder_tomas_complete"
            if qm.is_quest_completed("shadow_in_briarwood"):
                if qm.is_quest_completed("whispers_in_the_roots"):
                    return "elder_tomas_whispers_done"
                if qm.is_quest_active("whispers_in_the_roots") and not qm.is_step_active(
                    "whispers_in_the_roots", "talk_elder_tomas"
                ):
                    return "elder_tomas_whispers_active"
                return "elder_tomas_whispers"
        elif tree_id == "enter_townhall_oakhaven":
            if qm.is_quest_completed("whispers_in_the_roots"):
                return "enter_townhall_oakhaven_open"
        elif tree_id == "oakhaven_north_gate":
            if not self.session.party.quest_flags.get("oakhaven_north_unlocked"):
                return "oakhaven_north_locked"
        elif tree_id == "oakhaven_forager_hounds":
            if qm.is_quest_completed("bramble_hound_cull"):
                return "oakhaven_forager_hounds_done"
            if qm.is_step_active("bramble_hound_cull", "return_to_forager"):
                return "oakhaven_forager_hounds_turnin"
            if qm.is_quest_active("bramble_hound_cull"):
                return "oakhaven_forager_hounds_active"

        if tree_id in _TURNIN_ROUTES:
            qid, step_id, turnin_id = _TURNIN_ROUTES[tree_id]
            if qm.is_step_active(qid, step_id):
                return turnin_id

        if tree_id in _EPILOGUE_CAMEOS:
            cid, flag = _EPILOGUE_CAMEOS[tree_id]
            if self.session.has_character(cid) or self.session.party.quest_flags.get(flag):
                return tree_id
            return "epilogue_wave2_unrecruited"

        if tree_id == "epilogue_tomas_dlg" and self.session.party.quest_flags.get("sq11_complete"):
            return "epilogue_first_star_tribute"

        resolved_oakhaven = resolve_oakhaven_lore_dialogue(
            tree_id,
            qm,
            self.session.party.quest_flags,
            self.session.has_character,
        )
        if resolved_oakhaven is not None:
            return resolved_oakhaven
        resolved_amberfell = resolve_amberfell_lore_dialogue(
            tree_id,
            qm,
            self.session.party.quest_flags,
        )
        if resolved_amberfell is not None:
            return resolved_amberfell
        return tree_id

    def prepare_dialogue(self, tree_id: str) -> DialogueStartOutcome:
        """Resolve state-dependent tree_id, evaluate domain guards, and return the DialogueTree."""
        resolved_id = self.resolve_tree_id(tree_id)
        qm = self.session.quest_manager

        if resolved_id.startswith("bounty_board_"):
            from src.systems.combat.boss_rush import build_bounty_board_dialogue

            hub_id = resolved_id.removeprefix("bounty_board_")
            return DialogueStartOutcome(
                build_bounty_board_dialogue(self.session, hub_id),
                is_single_node_guard=True,
            )

        if resolved_id == "sanctum_boss_rush_altar":
            from src.systems.combat.boss_rush import build_boss_rush_dialogue

            return DialogueStartOutcome(
                build_boss_rush_dialogue(self.session),
                is_single_node_guard=True,
            )

        if resolved_id == "seal_blight_font_dialogue":
            if qm.is_quest_completed("whispers_in_the_roots"):
                return DialogueStartOutcome(
                    make_single_node_tree(
                        "seal_blight_font_done",
                        "The Blight Font lies silent, sealed in radiant amber.",
                    ),
                    is_single_node_guard=True,
                )
            if not qm.is_step_completed("whispers_in_the_roots", "defeat_root_guardian"):
                return DialogueStartOutcome(
                    make_single_node_tree(
                        "seal_blight_font_locked",
                        "A barrier of living roots shields the Blight Font. The Root Goliath must be defeated first!",
                    ),
                    is_single_node_guard=True,
                )

        defeated_info = DEFEATED_ENCOUNTER_DIALOGUES.get(resolved_id)
        if defeated_info is not None:
            quest_id, step_id, defeated_text = defeated_info
            if qm.is_step_completed(quest_id, step_id):
                return DialogueStartOutcome(
                    make_single_node_tree(f"{resolved_id}_defeated", defeated_text),
                    is_single_node_guard=True,
                )

        if resolved_id == "sq3_brass_tyrant_boss" and not self.session.party.quest_flags.get(
            "sq3_coils_stabilized"
        ):
            return DialogueStartOutcome(
                make_single_node_tree(
                    "sq3_coils_locked",
                    "An arcane barrier shields the Brass Tyrant Mk. IV. Stabilize both unstable crystal coils first!",
                ),
                is_single_node_guard=True,
            )

        if resolved_id in _HUNT_GUARDS:
            req_flag, hint_msg = _HUNT_GUARDS[resolved_id]
            if not self.session.party.quest_flags.get(req_flag):
                return DialogueStartOutcome(
                    make_single_node_tree(f"{resolved_id}_unstarted", hint_msg),
                    is_single_node_guard=True,
                )

        if resolved_id == "sq11_first_star_aftermath" and not qm.is_step_completed(
            "sq11_echo_of_the_first_star", "defeat_echo_first_star"
        ):
            return DialogueStartOutcome(
                make_single_node_tree(
                    "sq11_relics_locked",
                    "The Echo of the First Star still guards the Mirror Altar. Defeat it first!",
                ),
                is_single_node_guard=True,
            )

        if resolved_id in _RECRUIT_GUARDS:
            qid, boss_step, char_id, pre_msg, post_msg = _RECRUIT_GUARDS[resolved_id]
            if not qm.is_step_completed(qid, boss_step):
                return DialogueStartOutcome(
                    make_single_node_tree(f"{resolved_id}_locked", pre_msg),
                    is_single_node_guard=True,
                )
            if self.session.has_character(char_id) and qm.is_quest_completed(qid):
                return DialogueStartOutcome(
                    make_single_node_tree(f"{resolved_id}_done", post_msg),
                    is_single_node_guard=True,
                )

        try:
            tree = get_dialogue_tree(resolved_id)
        except ValueError:
            tree = DialogueTree(
                id=resolved_id,
                nodes={
                    "fallback_1": DialogueNode(
                        id="fallback_1",
                        speaker_name="Rowan",
                        speaker_id="rowan",
                        text="There is nothing of note here right now.",
                        next_node_id=None,
                    )
                },
                start_node_id="fallback_1",
            )
        return DialogueStartOutcome(tree=tree, is_single_node_guard=False)

    def execute_action_trigger(self, trigger: str) -> TriggerOutcome:
        """Execute a declarative dialogue action_trigger in pure domain."""
        guard = SCRIPTED_COMBAT_GUARDS.get(trigger)
        if guard is not None:
            quest_id, step_id = guard
            if self.session.quest_manager.is_step_completed(quest_id, step_id):
                return TriggerOutcome(blocked_by_guard=True)

        if trigger == "FLAG_MET_ELDER":
            self.session.party.quest_flags["met_elder"] = True
            self.session.quest_manager.on_flag_set("met_elder")
        elif trigger == "START_BOSS_COMBAT":
            self._start_combat("corrupted_treant", "treant_boss")
        elif trigger == "START_SPECIAL_COMBAT":
            avg_lvl = self.session.party.average_active_level
            abomination = create_enemy(
                "mandragora_matron",
                "mandragora_matron",
                level=scaled_boss_level(ENEMY_TEMPLATES["mandragora_matron"]["level"], avg_lvl),
            )
            hound_lvl = scaled_boss_level(ENEMY_TEMPLATES["bramble_hound"]["level"], avg_lvl)
            hound1 = create_enemy("bramble_hound", "bramble_hound_1", level=hound_lvl)
            hound2 = create_enemy("bramble_hound", "bramble_hound_2", level=hound_lvl)
            self._launch_combat([hound1, abomination, hound2])
        elif trigger == "COMPLETE_PROLOGUE":
            self.session.party.quest_flags["prologue_complete"] = True
            self.session.party.gold += 150
            for char in self.session.party.active_members:
                char.skill_points += 2
        elif trigger in ("OPEN_PARTY_COMPOSITION", "open_party_management"):
            self.session.transition_to(GameMode.PARTY)
        elif trigger.startswith("OPEN_SHOP:"):
            shop_id = trigger.split(":", 1)[1].strip()
            self.session.pending_shop_id = shop_id
            self.session.transition_to(GameMode.SHOP)
        elif trigger == "open_inn_rest":
            if self.session.rest_at_inn(50):
                return TriggerOutcome(advance_to_node_id="inn_rest_success", start_rest_fade=True)
            return TriggerOutcome(advance_to_node_id="inn_rest_failure")
        elif trigger == "START_QUEST_WHISPERS_IN_THE_ROOTS":
            qm = self.session.quest_manager
            qm.start_quest("whispers_in_the_roots")
            if qm.is_step_active("whispers_in_the_roots", "talk_elder_tomas"):
                qm.on_dialogue_choice("elder_tomas_whispers", "elder_whispers_choices", 0)
        elif trigger == "START_ROOT_GOLIATH_COMBAT":
            self._start_combat("root_goliath", "root_goliath")
        elif trigger == "SEAL_ROOT_FONT":
            if self.session.quest_manager.is_step_completed(
                "whispers_in_the_roots", "defeat_root_guardian"
            ):
                self.session.party.quest_flags["root_font_sealed"] = True
                self.session.quest_manager.on_flag_set("root_font_sealed")
        elif trigger == "START_QUEST_FIND_LYRA":
            if not self.session.has_character("lyra"):
                self.session.quest_manager.start_quest("find_lyra")
        elif trigger.startswith("UNLOCK_CHAR:"):
            char_id = trigger.split(":", 1)[1].strip()
            self.session.unlock_character(char_id)
            if char_id == "lyra":
                self.session.party.quest_flags["lyra_rescued"] = True
                self.session.quest_manager.on_flag_set("lyra_rescued")
        elif trigger.startswith("ENTER_MAP:"):
            parts = trigger.split(":")
            if len(parts) == 4:
                _, target_map_id, sx_str, sy_str = parts
                self.session.pending_map_transition = (target_map_id, float(sx_str), float(sy_str))
        elif trigger.startswith("SET_FLAG:"):
            flag = trigger.split(":", 1)[1].strip()
            if flag:
                self.session.party.quest_flags[flag] = True
                self.session.quest_manager.on_flag_set(flag)
        elif trigger.startswith("START_QUEST:"):
            quest_id = trigger.split(":", 1)[1].strip()
            if quest_id:
                self.session.quest_manager.start_quest(quest_id)
        elif trigger.startswith("GIVE_ITEM:"):
            parts = trigger.split(":")
            item_id = parts[1].strip()
            qty = int(parts[2]) if len(parts) > 2 else 1
            if item_id and qty > 0:
                self.session.party.add_item(item_id, qty)
                self.session.quest_manager.on_inventory_changed()
        elif trigger == "HEAL_PARTY":
            for member in self.session.party.active_members + self.session.party.reserve_members:
                eff = member.effective_stats
                member.current_hp = eff.max_hp
                member.current_mp = eff.max_mp
                member.clear_negative_statuses()
        elif trigger.startswith("PUZZLE_NODE:"):
            parts = trigger.split(":")
            if len(parts) == 5:
                _, node_flag, group_prefix, req_str, unlock_flag = parts
                self.session.party.quest_flags[node_flag] = True
                active_count = sum(
                    1
                    for k, v in self.session.party.quest_flags.items()
                    if v and k.startswith(group_prefix)
                )
                if active_count >= int(req_str):
                    self.session.party.quest_flags[unlock_flag] = True
                    self.session.quest_manager.on_flag_set(unlock_flag)
        elif trigger.startswith("START_COMBAT:"):
            parts = trigger.split(":")
            boss_id = parts[1].strip()
            add_ids = [a.strip() for a in parts[2].split(",") if a.strip()] if len(parts) > 2 else []
            avg_lvl = self.session.party.average_active_level
            boss_lvl = scaled_boss_level(ENEMY_TEMPLATES[boss_id]["level"], avg_lvl)
            enemies = [create_enemy(boss_id, boss_id, level=boss_lvl)]
            for idx, add_id in enumerate(add_ids, start=1):
                add_lvl = scaled_boss_level(ENEMY_TEMPLATES[add_id]["level"], avg_lvl)
                enemies.append(create_enemy(add_id, f"{add_id}_{idx}", level=add_lvl))
            self._launch_combat(enemies)
        elif trigger.startswith("ENTER_MAP_IF:"):
            parts = trigger.split(":")
            if len(parts) == 6:
                _, req_flag, target_map_id, sx_str, sy_str, locked_dlg = parts
                if self.session.party.quest_flags.get(req_flag):
                    self.session.pending_map_transition = (target_map_id, float(sx_str), float(sy_str))
                else:
                    return TriggerOutcome(advance_to_node_id=None, single_node_message=(locked_dlg, ""))
        elif trigger.startswith("CHECK_OAKHAVEN_PARTY:"):
            parts = trigger.split(":")
            if len(parts) == 4:
                _, target_map_id, sx_str, sy_str = parts
                if self.session.has_character("lyra") and self.session.has_character("melissa"):
                    self.session.pending_map_transition = (target_map_id, float(sx_str), float(sy_str))
                else:
                    return TriggerOutcome(
                        single_node_message=(
                            "oakhaven_party_incomplete",
                            "Wait—Lyra and Melissa should be with us before we leave Oakhaven behind. Let's make sure we've rescued Lyra and investigated the Briarwood monolith.",
                        )
                    )
        elif trigger == "SHOW_DYNAMIC_EPILOGUE":
            from src.systems.dialogue.epilogue_service import build_epilogue_dialogue_tree

            self.session.pending_banter_tree = build_epilogue_dialogue_tree(self.session)
            self.session.pending_dialogue_id = "dynamic_epilogue"
        elif trigger == "START_BOSS_RUSH":
            from src.systems.combat.boss_rush import BossRushManager

            enemies = BossRushManager.start_rush(self.session)
            self._launch_combat(enemies)
        elif trigger.startswith("ACCEPT_BOUNTY:"):
            from src.systems.combat.boss_rush import BountyManager

            b_id = trigger.split(":", 1)[1]
            BountyManager.accept_contract(self.session, b_id)
        elif trigger.startswith("CLAIM_BOUNTY:"):
            from src.systems.combat.boss_rush import BountyManager

            b_id = trigger.split(":", 1)[1]
            BountyManager.claim_contract(self.session, b_id)
        return TriggerOutcome()

    def notify_dialogue_finished(self, finished_tree_id: str | None) -> None:
        if finished_tree_id:
            quest_tree_id = (
                "elder_tomas" if finished_tree_id == "elder_tomas_complete" else finished_tree_id
            )
            self.session.quest_manager.on_dialogue_finished(quest_tree_id)

    def _start_combat(self, template_id: str, instance_id: str) -> None:
        avg_lvl = self.session.party.average_active_level
        boss = create_enemy(
            template_id,
            instance_id,
            level=scaled_boss_level(ENEMY_TEMPLATES[template_id]["level"], avg_lvl),
        )
        self._launch_combat([boss])

    def _launch_combat(self, enemies: list) -> None:
        if getattr(self.session, "ng_plus_cycle", 0) > 0:
            from src.core.new_game_plus import ASTRAL_MASTERY_MULT
            from src.entities.actor import Stats

            mult = ASTRAL_MASTERY_MULT ** min(3, self.session.ng_plus_cycle)
            for e in enemies:
                e.stats = Stats(
                    max_hp=int(round(e.stats.max_hp * mult)),
                    max_mp=e.stats.max_mp,
                    attack=int(round(e.stats.attack * mult)),
                    defense=int(round(e.stats.defense * mult)),
                    magic_attack=int(round(e.stats.magic_attack * mult)),
                    magic_defense=int(round(e.stats.magic_defense * mult)),
                    speed=e.stats.speed,
                    crit_chance=e.stats.crit_chance,
                )
                e.current_hp = e.stats.max_hp
        self.session.capture_combat_snapshot(enemies)
        self.session.combat = RoundCombat(
            party=self.session.party,
            enemies=enemies,
            event_bus=self.session.event_bus,
            seed=self.session.rng.randint(1, 100000),
            difficulty=self.session.difficulty,
        )
        self.session.transition_to(GameMode.COMBAT)
