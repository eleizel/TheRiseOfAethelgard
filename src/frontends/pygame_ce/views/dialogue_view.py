"""Interactive dialogue presentation view using pygame-gui HD overlay."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

import pygame
import pygame_gui
from pygame_gui.core import ObjectID
from pygame_gui.elements import UIButton, UIImage, UILabel, UIPanel, UITextBox

from src.core.events import AudioCue
from src.core.fsm import GameMode
from src.data.dialogues import get_dialogue_tree
from src.data.enemies import ENEMY_TEMPLATES, create_enemy, scaled_boss_level
from src.data.story.oakhaven_lore_data import resolve_oakhaven_lore_dialogue
from src.frontends.pygame_ce.combat_animator import EnemySpriteManager
from src.frontends.pygame_ce.music_engine import DynamicMusicEngine
from src.frontends.pygame_ce.ui_manager import (
    GameUIManager,
    attach_ornate_corners,
    set_button_selected,
)
from src.systems.combat.round_combat import RoundCombat
from src.systems.dialogue.dialogue_models import DialogueNode, DialogueTree

if TYPE_CHECKING:
    from src.core.session import GameSession


class DialogueView:
    """Dialogue and narrative choice interface rendered in the HD-2D pygame-gui overlay."""

    _SCRIPTED_COMBAT_GUARDS: dict[str, tuple[str, str]] = {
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
    _DEFEATED_ENCOUNTER_DIALOGUES: dict[str, tuple[str, str, str]] = {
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

    def __init__(
        self,
        session: GameSession,
        music_engine: DynamicMusicEngine | None = None,
        view_width: int = 640,
        view_height: int = 360,
        ui_manager: GameUIManager | None = None,
    ) -> None:
        self.session = session
        self.music_engine = music_engine
        self.view_width = view_width
        self.view_height = view_height
        self.ui_manager = ui_manager or GameUIManager()

        self.sprite_manager = EnemySpriteManager()

        self.current_tree: DialogueTree | None = None
        self.current_node: DialogueNode | None = None
        self.choice_index = 0
        self.displayed_chars = 0
        self.typewriter_speed = 45.0
        self.time_sec = 0.0

        # pygame-gui widgets
        self._box_panel: UIPanel | None = None
        self._portrait_img: UIImage | None = None
        self._speaker_label: UILabel | None = None
        self._text_box: UITextBox | None = None
        self._hint_label: UILabel | None = None
        self._choices_panel: UIPanel | None = None
        self._choice_buttons: list[UIButton] = []
        self._choices_shown = False
        self._rest_fade_timer = 0.0
        self._rest_fade_duration = 1.5

    def _show_single_node_message(self, tree_id: str, text: str) -> None:
        self.current_tree = DialogueTree(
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
        self.current_node = self.current_tree.get_node("msg_1")
        self.choice_index = 0
        self.displayed_chars = 0
        self.time_sec = 0.0
        self._choices_shown = False
        self._rebuild_node_ui()

    def _resolve_dialogue_tree_id(self, tree_id: str) -> str:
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
        turnin_routes = {
            "sq5_bounty_intro": ("sq5_hunt_briarwood_stalker", "turnin_sq5", "sq5_bounty_turnin"),
            "sq6_bounty_intro": ("sq6_hunt_priory_gargoyle", "turnin_sq6", "sq6_bounty_turnin"),
            "sq7_bounty_intro": ("sq7_hunt_aqueduct_leviathan", "turnin_sq7", "sq7_bounty_turnin"),
            "sq8_oakhaven_intro": ("sq8_oakhaven_letters", "turnin_sq8", "sq8_oakhaven_turnin"),
            "sq9_psalter_intro": ("sq9_torn_psalter", "turnin_sq9", "sq9_psalter_turnin"),
            "sq10_lanterns_intro": ("sq10_lanterns_of_the_lower_ward", "turnin_sq10", "sq10_lanterns_turnin"),
        }
        if tree_id in turnin_routes:
            qid, step_id, turnin_id = turnin_routes[tree_id]
            if qm.is_step_active(qid, step_id):
                return turnin_id
        epilogue_cameos = {
            "epilogue_wave2_caelen": ("caelen", "sq1_complete"),
            "epilogue_wave2_goran": ("goran", "sq2_complete"),
            "epilogue_wave2_thaddeus": ("thaddeus", "sq3_complete"),
            "epilogue_wave2_zephyr": ("zephyr", "sq4_complete"),
        }
        if tree_id in epilogue_cameos:
            cid, flag = epilogue_cameos[tree_id]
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
        return tree_id

    def start_dialogue(self, tree_id: str) -> None:
        """Begin a dialogue sequence from tree_id."""
        tree_id = self._resolve_dialogue_tree_id(tree_id)
        if tree_id == "seal_blight_font_dialogue":
            qm = self.session.quest_manager
            if qm.is_quest_completed("whispers_in_the_roots"):
                self._show_single_node_message(
                    "seal_blight_font_done",
                    "The Blight Font lies silent, sealed in radiant amber.",
                )
                return
            if not qm.is_step_completed("whispers_in_the_roots", "defeat_root_guardian"):
                self._show_single_node_message(
                    "seal_blight_font_locked",
                    "A barrier of living roots shields the Blight Font. The Root Goliath must be defeated first!",
                )
                return
        defeated_info = self._DEFEATED_ENCOUNTER_DIALOGUES.get(tree_id)
        if defeated_info is not None:
            quest_id, step_id, defeated_text = defeated_info
            if self.session.quest_manager.is_step_completed(quest_id, step_id):
                self._show_single_node_message(f"{tree_id}_defeated", defeated_text)
                return
        if tree_id == "sq3_brass_tyrant_boss" and not self.session.party.quest_flags.get("sq3_coils_stabilized"):
            self._show_single_node_message(
                "sq3_coils_locked",
                "An arcane barrier shields the Brass Tyrant Mk. IV. Stabilize both unstable crystal coils first!",
            )
            return
        hunt_guards = {
            "sq5_blightmane_encounter": ("sq5_started", "Fresh claw marks scar the stone here, but the beast isn't out yet. Check the Amberfell bounty clerk."),
            "sq6_warden_encounter": ("sq6_started", "An obsidian gargoyle statue looms motionless beside the ossuary."),
            "sq7_maw_encounter": ("sq7_started", "Deep ripples stir the cistern water. Ask the Safehouse resistance broker about rumors here."),
        }
        if tree_id in hunt_guards:
            req_flag, hint_msg = hunt_guards[tree_id]
            if not self.session.party.quest_flags.get(req_flag):
                self._show_single_node_message(f"{tree_id}_unstarted", hint_msg)
                return
        if tree_id == "sq11_first_star_aftermath" and not self.session.quest_manager.is_step_completed(
            "sq11_echo_of_the_first_star", "defeat_echo_first_star"
        ):
            self._show_single_node_message(
                "sq11_relics_locked",
                "The Echo of the First Star still guards the Mirror Altar. Defeat it first!",
            )
            return
        recruit_guards = {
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
        if tree_id in recruit_guards:
            qid, boss_step, char_id, pre_msg, post_msg = recruit_guards[tree_id]
            if not self.session.quest_manager.is_step_completed(qid, boss_step):
                self._show_single_node_message(f"{tree_id}_locked", pre_msg)
                return
            if self.session.has_character(char_id) and self.session.quest_manager.is_quest_completed(qid):
                self._show_single_node_message(f"{tree_id}_done", post_msg)
                return
        try:
            self.current_tree = get_dialogue_tree(tree_id)
        except ValueError:
            self.current_tree = DialogueTree(
                id=tree_id,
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
        self.current_node = self.current_tree.get_node(self.current_tree.start_node_id)
        self.session.quest_manager.on_dialogue_started(self.current_tree.id)
        self.choice_index = 0
        self.displayed_chars = 0
        self.time_sec = 0.0
        self._choices_shown = False
        self._rebuild_node_ui()

    def on_enter(self) -> None:
        self.choice_index = 0
        self.displayed_chars = 0
        if self.current_node is not None:
            self._rebuild_node_ui()

    def on_exit(self) -> None:
        for attr in ("_box_panel", "_choices_panel"):
            widget = getattr(self, attr, None)
            if widget is not None:
                widget.kill()
                setattr(self, attr, None)
        self._portrait_img = None
        self._speaker_label = None
        self._text_box = None
        self._hint_label = None
        self._choice_buttons.clear()
        self._choices_shown = False

    def on_resize(self, width: int, height: int) -> None:
        if self.current_node is not None:
            self._rebuild_node_ui()

    def _rebuild_node_ui(self) -> None:
        self.on_exit()
        if not self.current_node:
            return

        mgr = self.ui_manager.manager
        r = self.ui_manager.rect

        self._box_panel = UIPanel(
            relative_rect=r(40, 492, 1200, 200),
            starting_height=2,
            manager=mgr,
            object_id=ObjectID(class_id="@rpg_panel_gold"),
        )
        attach_ornate_corners(self._box_panel, self.ui_manager)

        # Portrait on left
        p_surf = self._build_portrait_surface(self.current_node.speaker_id, size=144)
        self._portrait_img = UIImage(
            relative_rect=r(24, 28, 144, 144),
            image_surface=p_surf,
            manager=mgr,
            container=self._box_panel,
        )

        # Speaker badge
        self._speaker_label = UILabel(
            relative_rect=r(190, 20, 700, 34),
            text=self.current_node.speaker_name,
            manager=mgr,
            container=self._box_panel,
            object_id=ObjectID(class_id="@header_label"),
        )

        # Rich text box with native typewriter effect
        self._text_box = UITextBox(
            html_text=self.current_node.text,
            relative_rect=r(186, 56, 980, 108),
            manager=mgr,
            container=self._box_panel,
            object_id=ObjectID(class_id="@dialogue_textbox"),
        )
        self._text_box.set_active_effect(
            pygame_gui.TEXT_EFFECT_TYPING_APPEAR,
            params={"time_per_letter": 1.0 / self.typewriter_speed},
        )

        hint = "[SPACE / ENTER] Continue" if not self.current_node.choices else "[ARROWS] Choose   [ENTER] Confirm"
        self._hint_label = UILabel(
            relative_rect=r(750, 162, 390, 28),
            text=hint,
            manager=mgr,
            container=self._box_panel,
            object_id=ObjectID(class_id="@footer_label"),
        )

    def _build_choices_ui(self) -> None:
        if self._choices_panel is not None:
            self._choices_panel.kill()
            self._choices_panel = None
        self._choice_buttons.clear()

        if not self.current_node or not self.current_node.choices:
            return

        mgr = self.ui_manager.manager
        r = self.ui_manager.rect
        choices = self.current_node.choices
        row_h = 46
        panel_h = len(choices) * row_h + 24
        panel_w = 560
        panel_x = 230
        panel_y = 482 - panel_h

        self._choices_panel = UIPanel(
            relative_rect=r(panel_x, panel_y, panel_w, panel_h),
            starting_height=3,
            manager=mgr,
            object_id=ObjectID(class_id="@rpg_panel_gold"),
        )
        attach_ornate_corners(self._choices_panel, self.ui_manager)

        for idx, choice in enumerate(choices):
            is_sel = idx == self.choice_index
            btn = UIButton(
                relative_rect=r(38, 12 + idx * row_h, panel_w - 76, 40),
                text=f"> {choice.text}" if is_sel else f"  {choice.text}",
                manager=mgr,
                container=self._choices_panel,
                object_id=ObjectID(
                    class_id="@rpg_button_selected" if is_sel else "@rpg_button"
                ),
            )
            self._choice_buttons.append(btn)
        self._choices_shown = True

    def _refresh_choice_selection(self) -> None:
        if not self.current_node:
            return
        for idx, btn in enumerate(self._choice_buttons):
            is_sel = idx == self.choice_index
            text = self.current_node.choices[idx].text
            btn.set_text(f"> {text}" if is_sel else f"  {text}")
            set_button_selected(btn, is_sel)

    def handle_event(self, event: pygame.event.Event) -> None:
        if not self.current_node or event.type != pygame.KEYDOWN:
            return

        has_choices = len(self.current_node.choices) > 0
        full_text_shown = self.displayed_chars >= len(self.current_node.text)

        if has_choices and full_text_shown:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.choice_index = (self.choice_index - 1) % len(self.current_node.choices)
                self._refresh_choice_selection()
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.choice_index = (self.choice_index + 1) % len(self.current_node.choices)
                self._refresh_choice_selection()
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                choice = self.current_node.choices[self.choice_index]
                if self.current_tree:
                    self.session.quest_manager.on_dialogue_choice(
                        self.current_tree.id, self.current_node.id, self.choice_index
                    )
                self._advance_to_node(choice.target_node_id)
        else:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                if not full_text_shown:
                    self.displayed_chars = len(self.current_node.text)
                    if self._text_box is not None:
                        self._text_box.set_active_effect(None)
                    if has_choices and not self._choices_shown:
                        self._build_choices_ui()
                else:
                    self._advance_node()

    def _advance_node(self) -> None:
        if not self.current_node or not self.current_tree:
            self._close_dialogue()
            return

        if self.current_node.action_trigger:
            prev_node_id = self.current_node.id
            self._execute_action_trigger(self.current_node.action_trigger)
            if self.current_node is None or self.current_node.id != prev_node_id:
                return

        next_id = self.current_node.next_node_id
        if next_id:
            self._advance_to_node(next_id)
        else:
            self._close_dialogue()

    def _advance_to_node(self, node_id: str) -> None:
        if not self.current_tree:
            return
        next_node = self.current_tree.get_node(node_id)
        if next_node:
            self.current_node = next_node
            self.displayed_chars = 0
            self.choice_index = 0
            self._choices_shown = False
            self.session.event_bus.emit_audio(AudioCue.CLICK)
            self._rebuild_node_ui()
        else:
            self._close_dialogue()

    def _execute_action_trigger(self, trigger: str) -> None:
        guard = self._SCRIPTED_COMBAT_GUARDS.get(trigger)
        if guard is not None:
            quest_id, step_id = guard
            if self.session.quest_manager.is_step_completed(quest_id, step_id):
                return
        if trigger == "FLAG_MET_ELDER":
            self.session.party.quest_flags["met_elder"] = True
            self.session.quest_manager.on_flag_set("met_elder")
        elif trigger == "START_BOSS_COMBAT":
            avg_lvl = self.session.party.average_active_level
            treant = create_enemy(
                "corrupted_treant",
                "treant_boss",
                level=scaled_boss_level(ENEMY_TEMPLATES["corrupted_treant"]["level"], avg_lvl),
            )
            self.session.combat = RoundCombat(
                party=self.session.party,
                enemies=[treant],
                event_bus=self.session.event_bus,
                seed=self.session.rng.randint(1, 100000),
            )
            self.session.transition_to(GameMode.COMBAT)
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
            self.session.combat = RoundCombat(
                party=self.session.party,
                enemies=[hound1, abomination, hound2],
                event_bus=self.session.event_bus,
                seed=self.session.rng.randint(1, 100000),
            )
            self.session.transition_to(GameMode.COMBAT)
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
                self._rest_fade_timer = self._rest_fade_duration
                self._advance_to_node("inn_rest_success")
            else:
                self._advance_to_node("inn_rest_failure")
        elif trigger == "START_QUEST_WHISPERS_IN_THE_ROOTS":
            qm = self.session.quest_manager
            qm.start_quest("whispers_in_the_roots")
            if qm.is_step_active("whispers_in_the_roots", "talk_elder_tomas"):
                qm.on_dialogue_choice("elder_tomas_whispers", "elder_whispers_choices", 0)
        elif trigger == "START_ROOT_GOLIATH_COMBAT":
            avg_lvl = self.session.party.average_active_level
            goliath = create_enemy(
                "root_goliath",
                "root_goliath",
                level=scaled_boss_level(ENEMY_TEMPLATES["root_goliath"]["level"], avg_lvl),
            )
            self.session.combat = RoundCombat(
                party=self.session.party,
                enemies=[goliath],
                event_bus=self.session.event_bus,
                seed=self.session.rng.randint(1, 100000),
            )
            self.session.transition_to(GameMode.COMBAT)
        elif trigger == "SEAL_ROOT_FONT":
            if self.session.quest_manager.is_step_completed("whispers_in_the_roots", "defeat_root_guardian"):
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
            enemies = []
            boss_lvl = scaled_boss_level(ENEMY_TEMPLATES[boss_id]["level"], avg_lvl)
            enemies.append(create_enemy(boss_id, boss_id, level=boss_lvl))
            for idx, add_id in enumerate(add_ids, start=1):
                add_lvl = scaled_boss_level(ENEMY_TEMPLATES[add_id]["level"], avg_lvl)
                enemies.append(create_enemy(add_id, f"{add_id}_{idx}", level=add_lvl))
            self.session.combat = RoundCombat(
                party=self.session.party,
                enemies=enemies,
                event_bus=self.session.event_bus,
                seed=self.session.rng.randint(1, 100000),
            )
            self.session.transition_to(GameMode.COMBAT)
        elif trigger.startswith("ENTER_MAP_IF:"):
            parts = trigger.split(":")
            if len(parts) == 6:
                _, req_flag, target_map_id, sx_str, sy_str, locked_dlg = parts
                if self.session.party.quest_flags.get(req_flag):
                    self.session.pending_map_transition = (target_map_id, float(sx_str), float(sy_str))
                else:
                    self.start_dialogue(locked_dlg)
        elif trigger.startswith("CHECK_OAKHAVEN_PARTY:"):
            parts = trigger.split(":")
            if len(parts) == 4:
                _, target_map_id, sx_str, sy_str = parts
                if self.session.has_character("lyra") and self.session.has_character("melissa"):
                    self.session.pending_map_transition = (target_map_id, float(sx_str), float(sy_str))
                else:
                    self._show_single_node_message(
                        "oakhaven_party_incomplete",
                        "Wait—Lyra and Melissa should be with us before we leave Oakhaven behind. Let's make sure we've rescued Lyra and investigated the Briarwood monolith.",
                    )

    def _close_dialogue(self) -> None:
        finished_tree_id = self.current_tree.id if self.current_tree else None
        self.current_tree = None
        self.current_node = None
        self.on_exit()
        if finished_tree_id:
            quest_tree_id = "elder_tomas" if finished_tree_id == "elder_tomas_complete" else finished_tree_id
            self.session.quest_manager.on_dialogue_finished(quest_tree_id)
        if self.session.current_mode == GameMode.DIALOGUE:
            self.session.transition_to(GameMode.EXPLORATION)

    def update(self, dt: float) -> None:
        self.time_sec += dt
        if self._rest_fade_timer > 0.0:
            self._rest_fade_timer = max(0.0, self._rest_fade_timer - dt)
        if self.current_node and self.displayed_chars < len(self.current_node.text):
            self.displayed_chars += int(self.typewriter_speed * dt) + 1
            self.displayed_chars = min(self.displayed_chars, len(self.current_node.text))
            if (
                self.displayed_chars >= len(self.current_node.text)
                and self.current_node.choices
                and not self._choices_shown
            ):
                self._build_choices_ui()

    def draw(self, surface: pygame.Surface) -> None:
        """Draw optional rest fade overlay; dialogue UI renders via HD pygame-gui."""
        if self._rest_fade_timer > 0.0 and self._rest_fade_duration > 0.0:
            ratio = self._rest_fade_timer / self._rest_fade_duration
            alpha = int(200 * math.sin(ratio * math.pi))
            if alpha > 0:
                fade = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
                fade.fill((10, 8, 18, alpha))
                surface.blit(fade, (0, 0))

    def _build_portrait_surface(self, speaker_id: str, size: int = 144) -> pygame.Surface:
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        prt = self.sprite_manager.get_portrait(speaker_id, size=size)
        if prt is not None:
            surf.blit(prt, (0, 0))
            return surf

        # Crisp fallback portrait badge
        cx, cy = size // 2, size // 2
        pygame.draw.circle(surf, (45, 55, 80), (cx, cy), size // 2 - 4)
        pygame.draw.circle(surf, (212, 175, 55), (cx, cy), size // 2 - 4, 2)
        if speaker_id == "rowan":
            pygame.draw.circle(surf, (170, 175, 185), (cx, cy - 8), size // 4)
        elif speaker_id == "lyra":
            pygame.draw.circle(surf, (50, 130, 70), (cx, cy - 8), size // 4)
        else:
            pygame.draw.circle(surf, (200, 185, 165), (cx, cy - 8), size // 4)
        return surf
