"""Turn-based 4-member party combat view with classic SNES layout and HD-2D aesthetics."""

from __future__ import annotations

import html
import math
from typing import TYPE_CHECKING, Any

import pygame
import pygame_gui
from pygame_gui.core import ObjectID

from src.core.fsm import GameMode
from src.core.i18n import t
from src.data.abilities import ABILITY_REGISTRY, TargetScope
from src.entities.character import Character
from src.entities.enemy import Enemy, EnemyTier
from src.frontends.pygame_ce.combat_animator import CombatantAnimState, EnemySpriteManager
from src.frontends.pygame_ce.combat_background import CombatBackgroundManager
from src.frontends.pygame_ce.font_utils import get_font
from src.frontends.pygame_ce.input_handler import (
    get_mouse_wheel_delta,
    is_ui_button_hovered,
    is_ui_button_pressed,
)
from src.frontends.pygame_ce.music_engine import DynamicMusicEngine, resolve_music_context
from src.frontends.pygame_ce.skill_vfx import SkillVFXConfig, get_skill_vfx_config
from src.frontends.pygame_ce.ui_manager import (
    GameUIManager,
    StatBar,
    attach_ornate_corners,
    get_status_icon,
    set_button_selected,
    set_fitted_text,
    truncate_text_to_width,
)
from src.systems.combat.action import ActionType
from src.systems.combat.combat_service import CombatCommandService, CombatCursorMemory
from src.systems.combat.round_combat import CombatPhase, RoundCombat
from src.systems.combat.victory_hooks import apply_combat_victory_hooks

if TYPE_CHECKING:
    from src.core.session import GameSession


_ELEMENT_BADGES: dict[str, tuple[str, tuple[int, int, int]]] = {
    "PHYSICAL": ("PHY", (180, 185, 200)),
    "FIRE": ("FIR", (245, 120, 55)),
    "FROST": ("ICE", (95, 200, 245)),
    "EARTH": ("EAR", (120, 200, 95)),
    "HOLY": ("HLY", (250, 220, 95)),
    "DARK": ("DRK", (185, 110, 240)),
}

BOSS_TITLE_CARDS: dict[str, tuple[str, str]] = {
    "council_captain_varrick": ("CAPTAIN VARRICK", "Enforcer of the Border Blockade"),
    "verdant_abomination": ("VERDANT ABOMINATION", "Spore-Forged Horror of Greywood"),
    "inquisitor_automaton": ("INQUISITOR AUTOMATON", "Sentinel of the Sealed Archive"),
    "inquisitor_solarius": ("INQUISITOR SOLARIUS", "Zealot of the Sunwarden Purge"),
    "rift_warden": ("RIFT WARDEN", "Harbinger of the Second Wellspring"),
    "high_prelate_aldric": ("HIGH PRELATE ALDRIC", "The Blind Shepherd"),
    "baroness_vespera": ("BARONESS VESPERA", "Mistress of the Crimson Veil"),
    "vaelor_astral_regent": ("LORD CHANCELLOR VAELOR THORNE", "Usurper of the High Kingdom"),
    "devouring_constellation": ("DEVOURING CONSTELLATION", "Avatar of the Astral Void"),
    "echo_of_the_first_star": ("ECHO OF THE FIRST STAR", "Relic of the Sunken Observatory"),
}


class CombatView:
    """SNES-style 4-member party combat presentation screen with HD pygame-gui overlay."""

    def __init__(
        self,
        session: GameSession,
        music_engine: DynamicMusicEngine | None = None,
        view_width: int = 640,
        view_height: int = 360,
        ui_manager: GameUIManager | None = None,
        gamepad: Any = None,
    ) -> None:
        self.session = session
        self.music_engine = music_engine
        self.view_width = view_width
        self.view_height = view_height
        self.ui_manager = ui_manager or GameUIManager()
        self.gamepad = gamepad

        # Kept for world-canvas floating damage popups & enemy nameplates
        self.font = get_font(11)
        self.font_large = get_font(12, bold=True)

        # UI Navigation States
        self.menu_mode = "MAIN"  # "MAIN", "SKILLS", "ITEMS", "TARGET", "SWAP"
        self.main_options = ["Attack", "Skills", "Item", "Defend", "Flee", "Swap"]
        self.main_index = 0
        self.skill_index = 0
        self.item_index = 0
        self.swap_index = 0
        self.target_index = 0
        self.selected_action_type: ActionType | None = None
        self.selected_ability_id: str | None = None
        self.selected_item_id: str | None = None

        self.time_sec = 0.0
        self.hitstop_timer = 0.0
        self.shake_timer = 0.0
        self.shake_intensity = 0.0
        self.execution_timer = 0.0
        self.defeat_index = 0
        self.auto_battle_active = False
        if self.combat and getattr(self.session, "pre_combat_snapshot", None) is None:
            self.session.capture_combat_snapshot(self.combat.enemies)
        if getattr(self.session, "settings_manager", None) is not None:
            self.combat_speed_multiplier = float(self.session.settings_manager.settings.combat_speed)
        self.execution_delay = 0.15  # Brief pause between queued combat actions
        self.combat_speed_multiplier = float(
            getattr(getattr(session, "settings_manager", None), "settings", None).combat_speed
            if getattr(session, "settings_manager", None) is not None
            else 1.0
        )
        self.auto_battle_active = False
        self.cursor_memory = CombatCursorMemory()
        self.defeat_index = 0
        self._defeat_buttons: list[pygame_gui.elements.UIButton] = []
        self.boss_intro_timer = 0.0
        self.boss_intro_card: tuple[str, str] | None = None
        self._turn_strip_rect: pygame.Rect | None = None
        self._action_banner_rect: pygame.Rect | None = None
        self._boss_intro_rect: pygame.Rect | None = None
        self.floating_texts: list[dict] = []
        self.active_vfx_instances: list[dict[str, Any]] = []
        self._active_action_anim: dict[str, Any] | None = None
        self._pending_prev_log: str = ""

        # Sprite Manager & Procedural Animation States
        self.sprite_manager = EnemySpriteManager()
        self.enemy_anim_states: dict[str, CombatantAnimState] = {}
        self.party_anim_states: dict[str, CombatantAnimState] = {}

        # Combat Background Art Manager
        self.bg_manager = CombatBackgroundManager(view_width=view_width, view_height=view_height)
        self.current_background: pygame.Surface | None = None

        # pygame-gui overlay widgets
        self._ui_widgets: list = []
        self._main_buttons: list[pygame_gui.elements.UIButton] = []
        self._skill_buttons: list[tuple[pygame_gui.elements.UIButton, int]] = []
        self._item_buttons: list[tuple[pygame_gui.elements.UIButton, int]] = []
        self._swap_buttons: list[tuple[pygame_gui.elements.UIButton, int]] = []
        self._back_btn: pygame_gui.elements.UIButton | None = None
        self._target_confirm_btn: pygame_gui.elements.UIButton | None = None
        self._party_card_targets: list[tuple[pygame.Rect, str]] = []
        self._last_ui_signature: tuple | None = None

    @property
    def combat(self) -> RoundCombat | None:
        return self.session.combat

    @property
    def _effective_ui_phase(self) -> CombatPhase | None:
        """Keep execution UI visible until the final action presentation finishes."""
        if not self.combat:
            return None
        if self._active_action_anim is not None and self.combat.phase in (
            CombatPhase.VICTORY,
            CombatPhase.DEFEAT,
            CombatPhase.ESCAPED,
        ):
            return CombatPhase.ACTION_EXECUTION
        return self.combat.phase

    def on_enter(self) -> None:
        self.menu_mode = "MAIN"
        self.main_index = 0
        self.skill_index = 0
        self.target_index = 0
        self.floating_texts.clear()
        self.active_vfx_instances.clear()
        self._active_action_anim = None
        self._pending_prev_log = ""
        self.execution_timer = 0.0
        self.defeat_index = 0
        self.auto_battle_active = False
        if self.combat and getattr(self.session, "pre_combat_snapshot", None) is None:
            self.session.capture_combat_snapshot(self.combat.enemies)
        if getattr(self.session, "settings_manager", None) is not None:
            self.combat_speed_multiplier = float(self.session.settings_manager.settings.combat_speed)

        # Initialize animation states
        self.enemy_anim_states.clear()
        self.party_anim_states.clear()
        if self.combat:
            from src.systems.codex.codex_service import CodexService

            CodexService.record_enemies_seen(
                self.session, [e.sprite_id or e.id for e in self.combat.enemies]
            )
            self.boss_intro_timer = 0.0
            self.boss_intro_card = None
            for idx, enemy in enumerate(self.combat.enemies):
                self.enemy_anim_states[self._enemy_anim_key(enemy)] = CombatantAnimState(
                    phase_offset=idx * 0.9, is_player=False
                )
                if enemy.tier == EnemyTier.BOSS and self.boss_intro_card is None:
                    key = enemy.sprite_id or enemy.id
                    self.boss_intro_card = BOSS_TITLE_CARDS.get(
                        key, (enemy.name.upper(), "Guardian of the Realm")
                    )
                    self.boss_intro_timer = 2.6
        for idx, char in enumerate(self.session.party.active_members):
            self.party_anim_states[char.id] = CombatantAnimState(
                phase_offset=idx * 0.7, is_player=True
            )

        # Music context resolution (regular combat vs boss)
        if self.music_engine and self.combat and self.combat.enemies:
            highest_tier = max((e.tier for e in self.combat.enemies), key=lambda t: t.value)
            ctx = resolve_music_context(GameMode.COMBAT, enemy_tier=highest_tier)
            self.music_engine.set_context(ctx)

        # Select random combat background for current map
        map_name = ""
        map_id = getattr(self.session, "map_id", "")
        try:
            from src.systems.exploration.map_data import MAP_REGISTRY
            if map_id in MAP_REGISTRY:
                map_name = MAP_REGISTRY[map_id]().name
        except Exception:
            pass
        self.current_background = self.bg_manager.get_random_background(map_id=map_id, map_name=map_name)
        self._victory_quests_notified = False
        self._sync_ui(force=True)

    def on_exit(self) -> None:
        self._clear_ui()

    def on_resize(self, width: int, height: int) -> None:
        self._sync_ui(force=True)

    @staticmethod
    def _enemy_anim_key(enemy: Enemy) -> str:
        return f"{enemy.id}#{id(enemy)}"

    def _is_enemy_targeted(self, enemy: Enemy) -> bool:
        """Check if this specific enemy is the currently selected target."""
        if self.menu_mode != "TARGET" or not self.combat or not self.combat.living_enemies:
            return False

        # If action targets allies, enemy is not targeted
        ab = ABILITY_REGISTRY.get(self.selected_ability_id or "basic_attack")
        if self.selected_action_type == ActionType.ITEM:
            return False
        if ab and ab.scope in (TargetScope.SINGLE_ALLY, TargetScope.ALL_ALLIES, TargetScope.SELF):
            return False
        if ab and ab.scope == TargetScope.ALL_ENEMIES:
            return enemy.is_alive

        living = self.combat.living_enemies
        target_idx = self.target_index % len(living)
        return living[target_idx] is enemy

    def _is_party_member_targeted(self, char: Character) -> bool:
        """Check if this specific party member is the currently selected target."""
        if self.menu_mode != "TARGET" or not self.combat or not self.combat.living_party:
            return False

        ab = ABILITY_REGISTRY.get(self.selected_ability_id or "basic_attack")
        is_ally_action = (
            self.selected_action_type == ActionType.ITEM
            or (ab and ab.scope in (TargetScope.SINGLE_ALLY, TargetScope.ALL_ALLIES, TargetScope.SELF))
        )
        if not is_ally_action:
            return False

        if self.selected_action_type != ActionType.ITEM and ab:
            if ab.scope == TargetScope.ALL_ALLIES:
                return char.is_alive
            if ab.scope == TargetScope.SELF:
                return char is self.combat.active_input_character

        living = self.combat.living_party
        target_idx = self.target_index % len(living)
        return living[target_idx] is char

    def handle_event(self, event: pygame.event.Event) -> None:
        if not self.combat:
            return

        # Battle End confirmation (wait until final action presentation finishes)
        ui_phase = self._effective_ui_phase
        if ui_phase in (CombatPhase.VICTORY, CombatPhase.ESCAPED):
            if (
                (event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE))
                or (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1)
            ):
                if ui_phase == CombatPhase.VICTORY:
                    enemy_ids = {e.sprite_id for e in self.combat.enemies}
                    apply_combat_victory_hooks(self.session, enemy_ids)
                    rush_state = getattr(self.session, "boss_rush_state", None)
                    if isinstance(rush_state, dict) and rush_state.get("active"):
                        from src.systems.combat.boss_rush import BossRushManager

                        advanced, next_enemies, rush_msg = BossRushManager.advance_stage(self.session)
                        if advanced and next_enemies:
                            self.session.combat = RoundCombat(
                                party=self.session.party,
                                enemies=next_enemies,
                                event_bus=self.session.event_bus,
                                seed=self.session.rng.randint(1, 100000),
                                difficulty=self.session.difficulty,
                            )
                            self.session.capture_combat_snapshot(next_enemies)
                            self.on_enter()
                            self.session.combat.combat_log.append(rush_msg)
                            return
                self.session.transition_to(GameMode.EXPLORATION)
            return

        if ui_phase == CombatPhase.DEFEAT:
            if is_ui_button_hovered(event):
                for idx, btn in enumerate(self._defeat_buttons):
                    if event.ui_element == btn:
                        self.defeat_index = idx
                        for b_idx, b in enumerate(self._defeat_buttons):
                            set_button_selected(b, b_idx == idx)
                        return
            if is_ui_button_pressed(event):
                for idx, btn in enumerate(self._defeat_buttons):
                    if event.ui_element == btn:
                        self.defeat_index = idx
                        self._execute_defeat_choice()
                        return
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_w):
                    self.defeat_index = (self.defeat_index - 1) % 3
                    for b_idx, b in enumerate(self._defeat_buttons):
                        set_button_selected(b, b_idx == self.defeat_index)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    self.defeat_index = (self.defeat_index + 1) % 3
                    for b_idx, b in enumerate(self._defeat_buttons):
                        set_button_selected(b, b_idx == self.defeat_index)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self._execute_defeat_choice()
            return

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                self.toggle_combat_speed()
                return
            if event.key == pygame.K_f and self.combat.phase == CombatPhase.COMMAND_INPUT:
                self.trigger_auto_battle()
                return

        if self.combat.phase != CombatPhase.COMMAND_INPUT:
            return

        if is_ui_button_hovered(event):
            if self.menu_mode == "MAIN":
                for idx, btn in enumerate(self._main_buttons):
                    if event.ui_element == btn:
                        self.main_index = idx
                        for b_idx, b in enumerate(self._main_buttons):
                            set_button_selected(b, b_idx == idx)
                        self._last_ui_signature = self._ui_signature()
                        return
            elif self.menu_mode == "SKILLS":
                for btn, ab_idx in self._skill_buttons:
                    if event.ui_element == btn:
                        self.skill_index = ab_idx
                        for b, a_idx in self._skill_buttons:
                            set_button_selected(b, a_idx == ab_idx)
                        self._last_ui_signature = self._ui_signature()
                        return
            elif self.menu_mode == "ITEMS":
                for btn, item_idx in self._item_buttons:
                    if event.ui_element == btn:
                        self.item_index = item_idx
                        for b, i_idx in self._item_buttons:
                            set_button_selected(b, i_idx == item_idx)
                        self._last_ui_signature = self._ui_signature()
                        return
            return

        if is_ui_button_pressed(event):
            if self._back_btn is not None and event.ui_element == self._back_btn:
                self._dispatch_combat_key(pygame.K_ESCAPE)
                return
            if getattr(self, "_toggle_fused_btn", None) is not None and event.ui_element == self._toggle_fused_btn:
                self._dispatch_combat_key(pygame.K_TAB)
                return
            if self._target_confirm_btn is not None and event.ui_element == self._target_confirm_btn:
                self._dispatch_combat_key(pygame.K_RETURN)
                return
            if self.menu_mode == "MAIN":
                for idx, btn in enumerate(self._main_buttons):
                    if event.ui_element == btn:
                        self.main_index = idx
                        self._dispatch_combat_key(pygame.K_RETURN)
                        return
            elif self.menu_mode == "SKILLS":
                for btn, ab_idx in self._skill_buttons:
                    if event.ui_element == btn:
                        self.skill_index = ab_idx
                        self._dispatch_combat_key(pygame.K_RETURN)
                        return
            elif self.menu_mode == "ITEMS":
                for btn, item_idx in self._item_buttons:
                    if event.ui_element == btn:
                        self.item_index = item_idx
                        self._dispatch_combat_key(pygame.K_RETURN)
                        return
            elif self.menu_mode == "SWAP":
                for btn, res_idx in self._swap_buttons:
                    if event.ui_element == btn:
                        self.swap_index = res_idx
                        self._dispatch_combat_key(pygame.K_RETURN)
                        return
            return

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 3:
                self._dispatch_combat_key(pygame.K_ESCAPE)
                return
            if event.button == 1 and self.menu_mode == "TARGET":
                self._handle_target_click(event.pos)
                return
            return

        wheel = get_mouse_wheel_delta(event)
        if wheel != 0:
            self._dispatch_combat_key(pygame.K_UP if wheel > 0 else pygame.K_DOWN)
            return

        if event.type != pygame.KEYDOWN:
            return

        self._dispatch_combat_key(event.key)

    def _dispatch_combat_key(self, key: int) -> None:
        ev = pygame.event.Event(pygame.KEYDOWN, key=key)
        if self.menu_mode == "MAIN":
            self._handle_main_menu_input(ev)
        elif self.menu_mode == "SKILLS":
            self._handle_skills_menu_input(ev)
        elif self.menu_mode == "ITEMS":
            self._handle_items_menu_input(ev)
        elif self.menu_mode == "SWAP":
            self._handle_swap_menu_input(ev)
        elif self.menu_mode == "TARGET":
            self._handle_target_input(ev)

    def _handle_target_click(self, pos: tuple[int, int]) -> None:
        if not self.combat:
            return
        if self._back_btn is not None and self._back_btn.get_abs_rect().collidepoint(pos):
            return
        if self._target_confirm_btn is not None and self._target_confirm_btn.get_abs_rect().collidepoint(pos):
            return
        targets = CombatCommandService.get_valid_targets(
            self.combat, self.selected_action_type, self.selected_ability_id
        )
        if not targets:
            return
        if CombatCommandService.is_fixed_scope(self.selected_action_type, self.selected_ability_id):
            self._dispatch_combat_key(pygame.K_RETURN)
            return

        # Check party cards first (for ally-targeting skills/items)
        for rect, cid in self._party_card_targets:
            if rect.collidepoint(pos):
                for idx, t in enumerate(targets):
                    if t.id == cid:
                        self.target_index = idx
                        self._dispatch_combat_key(pygame.K_RETURN)
                        return

        # Otherwise check enemy anchors on 640x360 canvas
        if self.ui_manager is not None:
            sw, sh = self.ui_manager.manager.window_resolution
            scale = min(sw / self.view_width, sh / self.view_height) if sw > 0 and sh > 0 else 1.0
            if scale > 0:
                dest_x = (sw - int(self.view_width * scale)) // 2
                dest_y = (sh - int(self.view_height * scale)) // 2
                cx = (pos[0] - dest_x) / scale
                cy = (pos[1] - dest_y) / scale
                best_idx = None
                best_dist = 70.0
                for idx, t in enumerate(targets):
                    if t in self.combat.living_enemies:
                        ex, ey = self._get_enemy_anchor(t)
                        d = math.hypot(cx - ex, cy - ey)
                        if d < best_dist:
                            best_dist = d
                            best_idx = idx
                if best_idx is not None:
                    self.target_index = best_idx
                    self._dispatch_combat_key(pygame.K_RETURN)

    def _handle_main_menu_input(self, event: pygame.event.Event) -> None:
        if event.key in (pygame.K_UP, pygame.K_w):
            self.main_index = (self.main_index - 1) % len(self.main_options)
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.main_index = (self.main_index + 1) % len(self.main_options)
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            choice = self.main_options[self.main_index]
            char = self.combat.active_input_character
            if not char:
                return

            if choice == "Attack":
                self.selected_action_type = ActionType.ATTACK
                self.selected_ability_id = "basic_attack"
                self.menu_mode = "TARGET"
                self.target_index = 0
            elif choice == "Skills":
                if char.learned_abilities:
                    self.menu_mode = "SKILLS"
                    self.skill_index = 0
            elif choice == "Item":
                usable_items = self._get_combat_consumables()
                if usable_items:
                    self.menu_mode = "ITEMS"
                    self.item_index = 0
            elif choice == "Defend":
                self.combat.queue_player_action(
                    CombatCommandService.build_player_action(char.id, ActionType.DEFEND)
                )
                self.main_index = 0
            elif choice == "Flee":
                self.combat.queue_player_action(
                    CombatCommandService.build_player_action(char.id, ActionType.FLEE)
                )
                self.main_index = 0
            elif choice == "Swap":
                from src.core.events import AudioCue

                active_idx = self.combat.current_party_idx
                living_res = [i for i, r in enumerate(self.session.party.reserve_members) if r.is_alive]
                if not living_res:
                    self.combat.combat_log.append("No living reserve members to Tag-Swap.")
                    self.session.event_bus.emit_audio(AudioCue.CANCEL)
                else:
                    ok, msg = self.combat.can_swap_member(active_idx, living_res[0])
                    if ok:
                        self.menu_mode = "SWAP"
                        self.swap_index = living_res[0]
                    else:
                        self.combat.combat_log.append(msg)
                        self.session.event_bus.emit_audio(AudioCue.CANCEL)

        elif event.key == pygame.K_BACKSPACE or event.key == pygame.K_ESCAPE:
            # Step back to previous party member
            if self.combat.cancel_last_player_action():
                self.main_index = 0

    def _handle_skills_menu_input(self, event: pygame.event.Event) -> None:
        char = self.combat.active_input_character
        if not char:
            return

        abilities = char.learned_abilities
        if event.key in (pygame.K_UP, pygame.K_w):
            self.skill_index = (self.skill_index - 1) % len(abilities)
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.skill_index = (self.skill_index + 1) % len(abilities)
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            ab_id = abilities[self.skill_index]
            if CombatCommandService.can_use_ability(char, ab_id):
                self.selected_action_type = ActionType.ABILITY
                self.selected_ability_id = ab_id
                self.menu_mode = "TARGET"
                self.target_index = 0
        elif event.key == pygame.K_TAB and abilities:
            from src.systems.progression.astral_weaving import AstralWeavingService

            ab_id = abilities[self.skill_index % len(abilities)]
            if ab_id in char.fused_abilities:
                from src.core.events import AudioCue

                AstralWeavingService.toggle_fused_ability(char, ab_id)
                self.session.event_bus.emit_audio(AudioCue.CLICK)
        elif event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            self.menu_mode = "MAIN"

    def _handle_swap_menu_input(self, event: pygame.event.Event) -> None:
        reserve = self.session.party.reserve_members
        if not reserve:
            self.menu_mode = "MAIN"
            return
        if event.key in (pygame.K_UP, pygame.K_w):
            self.swap_index = (self.swap_index - 1) % len(reserve)
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.swap_index = (self.swap_index + 1) % len(reserve)
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            active_idx = self.combat.current_party_idx
            ok, _msg = self.combat.swap_active_member(active_idx, self.swap_index)
            if ok:
                incoming = self.session.party.active_members[active_idx]
                if incoming.id not in self.party_anim_states:
                    self.party_anim_states[incoming.id] = CombatantAnimState(
                        phase_offset=active_idx * 0.7, is_player=True
                    )
            self.menu_mode = "MAIN"
            self.main_index = 0
        elif event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            self.menu_mode = "MAIN"

    def _get_combat_consumables(self) -> list[str]:
        return CombatCommandService.get_combat_consumables(self.session.party)

    def _handle_items_menu_input(self, event: pygame.event.Event) -> None:
        usable = self._get_combat_consumables()
        if not usable:
            self.menu_mode = "MAIN"
            return

        if event.key in (pygame.K_UP, pygame.K_w):
            self.item_index = (self.item_index - 1) % len(usable)
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.item_index = (self.item_index + 1) % len(usable)
        elif event.key in (pygame.K_LEFT, pygame.K_a):
            self.item_index = (self.item_index - 3) % len(usable)
        elif event.key in (pygame.K_RIGHT, pygame.K_d):
            self.item_index = (self.item_index + 3) % len(usable)
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            self.selected_action_type = ActionType.ITEM
            self.selected_item_id = usable[self.item_index]
            self.menu_mode = "TARGET"
            self.target_index = 0
        elif event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            self.menu_mode = "MAIN"

    def _handle_swap_menu_input(self, event: pygame.event.Event) -> None:
        reserve = self.session.party.reserve_members
        if not reserve:
            self.menu_mode = "MAIN"
            return
        if event.key in (pygame.K_UP, pygame.K_w):
            self.swap_index = (self.swap_index - 1) % len(reserve)
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.swap_index = (self.swap_index + 1) % len(reserve)
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            active_idx = self.combat.current_party_idx
            ok, _msg = self.combat.swap_active_member(active_idx, self.swap_index)
            if ok:
                incoming = self.session.party.active_members[active_idx]
                if incoming.id not in self.party_anim_states:
                    self.party_anim_states[incoming.id] = CombatantAnimState(
                        phase_offset=active_idx * 0.7, is_player=True
                    )
            self.menu_mode = "MAIN"
            self.main_index = 0
        elif event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            self.menu_mode = "MAIN"

    def _handle_target_input(self, event: pygame.event.Event) -> None:
        char = self.combat.active_input_character
        if not char:
            return

        targets = CombatCommandService.get_valid_targets(
            self.combat, self.selected_action_type, self.selected_ability_id
        )
        if not targets:
            self.menu_mode = "MAIN"
            return

        is_fixed_scope = CombatCommandService.is_fixed_scope(
            self.selected_action_type, self.selected_ability_id
        )
        if not is_fixed_scope and event.key in (pygame.K_UP, pygame.K_w, pygame.K_LEFT, pygame.K_a):
            self.target_index = (self.target_index - 1) % len(targets)
        elif not is_fixed_scope and event.key in (pygame.K_DOWN, pygame.K_s, pygame.K_RIGHT, pygame.K_d):
            self.target_index = (self.target_index + 1) % len(targets)
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            chosen_target = targets[self.target_index]
            self.combat.queue_player_action(
                CombatCommandService.build_player_action(
                    actor_id=char.id,
                    action_type=self.selected_action_type,
                    target_id=chosen_target.id,
                    ability_id=self.selected_ability_id,
                    item_id=self.selected_item_id,
                )
            )
            # Reset menu for next character
            self.menu_mode = "MAIN"
            self.main_index = 0
        elif event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            self.menu_mode = "MAIN"

    def _handle_swap_menu_input(self, event: pygame.event.Event) -> None:
        reserve = self.session.party.reserve_members
        if not reserve:
            self.menu_mode = "MAIN"
            return
        if event.key in (pygame.K_UP, pygame.K_w):
            self.swap_index = (self.swap_index - 1) % len(reserve)
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.swap_index = (self.swap_index + 1) % len(reserve)
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            active_idx = self.combat.current_party_idx
            ok, _msg = self.combat.swap_active_member(active_idx, self.swap_index)
            if ok:
                incoming = self.session.party.active_members[active_idx]
                if incoming.id not in self.party_anim_states:
                    self.party_anim_states[incoming.id] = CombatantAnimState(
                        phase_offset=active_idx * 0.7, is_player=True
                    )
            self.menu_mode = "MAIN"
            self.main_index = 0
        elif event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            self.menu_mode = "MAIN"

    def toggle_combat_speed(self) -> float:
        self.combat_speed_multiplier = 2.0 if self.combat_speed_multiplier < 2.0 else 1.0
        if getattr(self.session, "settings_manager", None) is not None:
            self.session.settings_manager.settings.combat_speed = self.combat_speed_multiplier
            self.session.settings_manager.save()
        return self.combat_speed_multiplier

    def trigger_auto_battle(self) -> None:
        if not self.combat or self.combat.phase != CombatPhase.COMMAND_INPUT:
            return
        actions = CombatCommandService.build_auto_actions(
            self.combat, mode="smart", last_actions=self.cursor_memory.last_actions
        )
        for act in actions:
            self.cursor_memory.record_action(act.actor_id, act)
            self.combat.queue_player_action(act)
        self.menu_mode = "MAIN"
        self.main_index = 0

    def _return_to_title_from_defeat(self) -> None:
        self.session.transition_to(GameMode.GAME_OVER)
        self.session.transition_to(GameMode.TITLE)

    def _execute_defeat_choice(self) -> None:
        if self.defeat_index == 0:
            if not self.session.retry_combat(keep_current_equipment=False):
                self._return_to_title_from_defeat()
        elif self.defeat_index == 1:
            if getattr(self.session, "pre_combat_snapshot", None) is not None:
                from src.systems.combat.combat_service import CombatRetryService

                CombatRetryService.restore_and_build_combat(
                    self.session, self.session.pre_combat_snapshot, keep_current_equipment=True
                )
                self.session.pending_combat_retry_return = True
                self.session.transition_to(GameMode.MENU)
            else:
                self._return_to_title_from_defeat()
        else:
            loaded = False
            for slot in (0, 1, 2, 3):
                if self.session.load_game(slot_id=slot):
                    loaded = True
                    break
            if not loaded:
                self._return_to_title_from_defeat()

    def trigger_hit_juice(
        self, is_crit: bool = False, is_weakness: bool = False, is_ko: bool = False
    ) -> None:
        """Trigger hitstop and optional screen shake on impactful combat hits."""
        if is_ko:
            self.hitstop_timer = max(self.hitstop_timer, 0.070)
        elif is_crit or is_weakness:
            self.hitstop_timer = max(self.hitstop_timer, 0.055)

        shake_ok = True
        if getattr(self.session, "settings_manager", None) is not None:
            shake_ok = self.session.settings_manager.settings.screen_shake_enabled
        if shake_ok and (is_crit or is_weakness or is_ko):
            self.shake_timer = 0.16
            self.shake_intensity = 5.0 if (is_crit or is_ko) else 3.0

    def update(self, dt: float) -> None:
        if self.boss_intro_timer > 0.0:
            self.boss_intro_timer = max(0.0, self.boss_intro_timer - dt)
        if self.shake_timer > 0.0:
            self.shake_timer = max(0.0, self.shake_timer - dt)
        if self.hitstop_timer > 0.0:
            self.hitstop_timer = max(0.0, self.hitstop_timer - dt)
            return
        dt = dt * self.combat_speed_multiplier
        self.time_sec += dt
        if not self.combat:
            return

        if self.combat.phase == CombatPhase.VICTORY and not getattr(self, "_victory_quests_notified", False):
            self._victory_quests_notified = True
            for enemy in self.combat.enemies:
                self.session.quest_manager.on_enemy_defeated(enemy.sprite_id or enemy.id)
            self.session.quest_manager.on_inventory_changed(self.session.party)

        # Update animation states for all participants
        for enemy in self.combat.enemies:
            st = self.enemy_anim_states.setdefault(
                self._enemy_anim_key(enemy),
                CombatantAnimState(phase_offset=len(self.enemy_anim_states) * 0.9, is_player=False),
            )
            st.update(dt, is_alive=self._enemy_visual_hp(enemy) > 0)

        for char in self.session.party.active_members:
            st = self.party_anim_states.setdefault(
                char.id, CombatantAnimState(phase_offset=len(self.party_anim_states) * 0.7, is_player=True)
            )
            st.update(dt, is_alive=char.is_alive)

        # Update active skill VFX instances in world-space reference coordinates.
        for inst in list(self.active_vfx_instances):
            inst["elapsed"] = float(inst["elapsed"]) + max(0.0, dt)
            if float(inst["elapsed"]) >= float(inst["start_time"]) + float(inst["duration"]):
                self.active_vfx_instances.remove(inst)

        # Progress active action banner + animation timing
        if self._active_action_anim is not None:
            self._update_action_presentation(dt)
        elif self.combat.phase == CombatPhase.ACTION_EXECUTION:
            self.execution_timer += dt
            if self.execution_timer >= self.execution_delay:
                self.execution_timer = 0.0
                prev_log = self.combat.combat_log[-1] if self.combat.combat_log else "Round Begin"
                pre_enemy_hp = {id(e): e.current_hp for e in self.combat.enemies}
                res = self.combat.step_next_action()
                if res:
                    self._pending_prev_log = prev_log
                    self._start_action_presentation(res, pre_enemy_hp=pre_enemy_hp)
                    if any(d > 0 for d in res.damage_dealt):
                        self.trigger_hit_juice(is_crit=res.is_crit, is_weakness=res.weakness_hit)

        # Update floating texts
        for ft in list(self.floating_texts):
            ft["y"] += ft["vy"] * dt
            ft["alpha"] = max(0, ft["alpha"] - int(200 * dt))
            if ft["alpha"] <= 0:
                self.floating_texts.remove(ft)

        self._sync_ui()

    def get_shake_offset(self) -> tuple[int, int]:
        """Return current screen-shake pixel offset (0, 0) when inactive."""
        if self.shake_timer <= 0.0 or self.shake_intensity <= 0.0:
            return (0, 0)
        ox = int(round(math.sin((self.time_sec + self.shake_timer) * 95.0) * self.shake_intensity)) or 1
        oy = int(round(math.cos((self.time_sec + self.shake_timer) * 110.0) * self.shake_intensity))
        return (ox, oy)

    def _draw_boss_intro_card(self, surface: pygame.Surface) -> None:
        if self.boss_intro_timer <= 0.0 or self.boss_intro_card is None:
            self._boss_intro_rect = None
            return
        sw_s, sh_s = surface.get_size()
        sx = sw_s / 1280.0
        sy = sh_s / 720.0
        title_font = get_font(max(16, int(24 * min(sx, sy))), bold=True)
        sub_font = get_font(max(12, int(15 * min(sx, sy))), bold=False)
        title_txt, sub_txt = self.boss_intro_card
        t_surf = title_font.render(title_txt, True, (255, 224, 128))
        s_surf = sub_font.render(sub_txt, True, (210, 218, 238))
        box_w = max(int(520 * sx), max(t_surf.get_width(), s_surf.get_width()) + int(48 * sx))
        box_h = int(76 * sy)
        box_x = (sw_s - box_w) // 2
        box_y = int(146 * sy)
        self._boss_intro_rect = pygame.Rect(box_x, box_y, box_w, box_h)
        panel = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
        pygame.draw.rect(panel, (14, 16, 28, 232), (0, 0, box_w, box_h), border_radius=8)
        pygame.draw.rect(panel, (224, 184, 84, 250), (0, 0, box_w, box_h), width=2, border_radius=8)
        panel.blit(t_surf, ((box_w - t_surf.get_width()) // 2, int(12 * sy)))
        panel.blit(s_surf, ((box_w - s_surf.get_width()) // 2, int(44 * sy)))
        surface.blit(panel, (box_x, box_y))

    def draw(self, surface: pygame.Surface) -> None:
        if not self.combat:
            return

        # 0. Background solid clear
        surface.fill((14, 16, 26))

        # 1. Background Battle Arena (Twilight Forest Arena)
        ox, oy = self.get_shake_offset()
        if (ox, oy) != (0, 0):
            arena_surf = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
            self._draw_battle_arena(arena_surf)
            surface.blit(arena_surf, (ox, oy))
        else:
            self._draw_battle_arena(surface)

    def draw_screen_overlay(self, surface: pygame.Surface) -> None:
        """Render crisp HD combat sprites, reticles, and floating popups onto screen."""
        if not self.combat:
            return

        ox, oy = self.get_shake_offset()
        if (ox, oy) != (0, 0):
            layer = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
            self._draw_enemies(layer)
            self._draw_party(layer)
            self._draw_active_vfx(layer)
            surface.blit(layer, (ox, oy))
        else:
            self._draw_enemies(surface)
            self._draw_party(surface)
            self._draw_active_vfx(surface)
        self._draw_action_banner(surface)
        self._draw_boss_intro_card(surface)

        sw_s, sh_s = surface.get_size()
        sx = sw_s / 1280.0
        sy = sh_s / 720.0
        pop_font = get_font(max(14, int(26 * min(sx, sy))), bold=True)
        for ft in self.floating_texts:
            txt_surf = pop_font.render(ft["text"], True, ft["color"])
            txt_surf.set_alpha(ft["alpha"])
            surface.blit(txt_surf, (int(ft["x"] * 2.0 * sx), int(ft["y"] * 2.0 * sy)))

    def _enemy_visual_hp(self, enemy: Enemy) -> int:
        """Return pre-impact HP until impact_time so defeated enemies don't vanish early."""
        state = self._active_action_anim
        if state and not state.get("impact_triggered", False):
            pre_hp = state.get("pre_enemy_hp", {})
            if id(enemy) in pre_hp:
                return int(pre_hp[id(enemy)])
        return enemy.current_hp

    def _start_action_presentation(
        self, res: Any, pre_enemy_hp: dict[int, int] | None = None
    ) -> None:
        """Initialize the fade-in action banner, 1.5s skill animation window, and delayed impact."""
        is_basic = res.ability_id == "basic_attack" or res.action_name in (
            "Attack",
            "Defend",
            "Flee",
            "Stunned",
        )
        vfx_cfg = get_skill_vfx_config(res.ability_id)
        if is_basic:
            fade_in = 0.14
            anim_duration = 0.75
            fade_out = 0.22
            impact_offset = 0.30
        else:
            fade_in = 0.20
            anim_duration = vfx_cfg.total_duration if vfx_cfg else 1.50
            fade_out = 0.30
            impact_offset = vfx_cfg.impact_time if vfx_cfg else 0.75

        self._active_action_anim = {
            "res": res,
            "label": res.action_name,
            "pre_enemy_hp": pre_enemy_hp or {},
            "elapsed": 0.0,
            "fade_in": fade_in,
            "anim_duration": anim_duration,
            "fade_out": fade_out,
            "total_duration": fade_in + anim_duration,
            "impact_time": fade_in + impact_offset,
            "anim_started": False,
            "impact_triggered": False,
        }

    def _update_action_presentation(self, dt: float) -> None:
        """Advance the current action's fade-in, animation, impact, and synchronized fade-out."""
        state = self._active_action_anim
        if not state:
            return
        state["elapsed"] += dt
        elapsed = float(state["elapsed"])
        res = state["res"]

        if not state["anim_started"] and elapsed >= float(state["fade_in"]):
            state["anim_started"] = True
            self._trigger_attacker_animation(res)

        if not state["impact_triggered"] and elapsed >= float(state["impact_time"]):
            state["impact_triggered"] = True
            self._trigger_action_impact(res)

        if elapsed >= float(state["total_duration"]):
            if not state["anim_started"]:
                self._trigger_attacker_animation(res)
            if not state["impact_triggered"]:
                self._trigger_action_impact(res)
            self._active_action_anim = None

    def _trigger_attacker_animation(self, res: Any) -> None:
        """Start the caster/attacker sprite animation and any registered skill VFX phases."""
        if not self.combat:
            return
        vfx_cfg = get_skill_vfx_config(res.ability_id)
        attacker_char = next(
            (c for c in self.session.party.active_members if c.name == res.source_name),
            None,
        )
        if attacker_char and attacker_char.id in self.party_anim_states:
            actor_state = self.party_anim_states[attacker_char.id]
            caster_mode = vfx_cfg.caster_anim if vfx_cfg else "lunge"
            is_skill = res.ability_id not in (None, "basic_attack")
            has_cast_pose = (
                is_skill
                and self.sprite_manager.get_character_action_frame_count(attacker_char.id, "cast") > 0
            )
            if caster_mode == "spell" or (caster_mode == "lunge" and has_cast_pose):
                pose_id = res.ability_id or "cast"
                pose_count = self.sprite_manager.get_character_action_frame_count(
                    attacker_char.id, pose_id
                )
                if pose_count <= 0:
                    pose_id = "cast"
                    pose_count = max(
                        1, self.sprite_manager.get_character_action_frame_count(attacker_char.id, "cast")
                    )
                spell_dur = vfx_cfg.spell_duration if vfx_cfg else 0.80
                actor_state.trigger_spell(duration=spell_dur, frame_count=pose_count, action_id=pose_id)
            elif caster_mode == "lunge":
                actor_state.trigger_attack(distance=34.0, action_id=res.ability_id or "attack")

            if vfx_cfg is not None:
                self._spawn_skill_vfx(res, vfx_cfg, is_enemy_caster=False)
            return

        attacker_enemy = next(
            (e for e in self.combat.enemies if e.name == res.source_name),
            None,
        )
        if attacker_enemy:
            ekey = self._enemy_anim_key(attacker_enemy)
            if ekey in self.enemy_anim_states:
                caster_mode = vfx_cfg.caster_anim if vfx_cfg else "lunge"
                if caster_mode != "none":
                    self.enemy_anim_states[ekey].trigger_attack(distance=34.0)
            if vfx_cfg is not None:
                self._spawn_skill_vfx(res, vfx_cfg, is_enemy_caster=True)

    def _trigger_action_impact(self, res: Any) -> None:
        """Apply hurt recoil, hit-flash, and floating damage/healing numbers at impact."""
        if not self.combat:
            return
        if res.damage_dealt:
            for idx, val in enumerate(res.damage_dealt):
                tname = (
                    res.target_names[idx]
                    if idx < len(res.target_names)
                    else (res.target_names[0] if res.target_names else "")
                )
                pop_x = 160.0
                pop_y = 120.0

                target_enemy = next((e for e in self.combat.enemies if e.name == tname), None)
                if target_enemy:
                    ekey = self._enemy_anim_key(target_enemy)
                    if ekey in self.enemy_anim_states:
                        self.enemy_anim_states[ekey].trigger_hurt(recoil=14.0)
                    e_idx = self.combat.enemies.index(target_enemy)
                    pop_x = 90.0 + (e_idx % 2) * 24.0 + 30.0
                    pop_y = (125 - (len(self.combat.enemies) * 55) // 2) + e_idx * 55.0

                target_char = next(
                    (c for c in self.session.party.active_members if c.name == tname),
                    None,
                )
                if target_char:
                    if target_char.id in self.party_anim_states:
                        self.party_anim_states[target_char.id].trigger_hurt(recoil=12.0)
                    c_idx = self.session.party.active_members.index(target_char)
                    pop_x = 450.0 + (c_idx % 2) * 24.0
                    pop_y = 65.0 + c_idx * 42.0

                self.floating_texts.append(
                    {
                        "text": f"{val}!" if res.is_crit else str(val),
                        "color": (255, 230, 80) if res.is_crit else (255, 255, 255),
                        "x": pop_x,
                        "y": pop_y,
                        "vy": -30.0,
                        "alpha": 255,
                    }
                )
        elif res.healing_dealt:
            for idx, val in enumerate(res.healing_dealt):
                tname = (
                    res.target_names[idx]
                    if idx < len(res.target_names)
                    else (res.target_names[0] if res.target_names else "")
                )
                pop_x = 460.0
                pop_y = 120.0
                target_char = next(
                    (c for c in self.session.party.active_members if c.name == tname),
                    None,
                )
                if target_char:
                    c_idx = self.session.party.active_members.index(target_char)
                    pop_x = 450.0 + (c_idx % 2) * 24.0
                    pop_y = 65.0 + c_idx * 42.0

                self.floating_texts.append(
                    {
                        "text": f"+{val}",
                        "color": (80, 255, 120),
                        "x": pop_x,
                        "y": pop_y,
                        "vy": -25.0,
                        "alpha": 255,
                    }
                )

    def _get_action_banner_alpha(self) -> int:
        """Compute current alpha [0, 255] for the floating action-name banner."""
        state = self._active_action_anim
        if not state:
            return 0
        elapsed = float(state["elapsed"])
        fade_in = float(state["fade_in"])
        fade_out = float(state["fade_out"])
        total = float(state["total_duration"])

        if elapsed < fade_in:
            return max(0, min(255, int(255.0 * (elapsed / max(0.01, fade_in)))))
        if elapsed >= total - fade_out:
            remaining = max(0.0, total - elapsed)
            return max(0, min(255, int(255.0 * (remaining / max(0.01, fade_out)))))
        return 255

    def _draw_action_banner(self, surface: pygame.Surface) -> None:
        """Render the centered skill/action box 20px below the top announcement banner."""
        alpha = self._get_action_banner_alpha()
        if alpha <= 0 or not self._active_action_anim:
            self._action_banner_rect = None
            return

        sw_s, sh_s = surface.get_size()
        sx = sw_s / 1280.0
        sy = sh_s / 720.0

        label = str(self._active_action_anim["label"])
        font = get_font(max(14, int(20 * min(sx, sy))), bold=True)
        txt_surf = font.render(label, True, (250, 242, 220))

        box_w = max(int(320 * sx), txt_surf.get_width() + int(64 * sx))
        box_w = min(box_w, int(640 * sx))
        box_h = max(28, int(38 * sy))
        box_x = (sw_s - box_w) // 2
        # Top banner (14..62) + Turn Order Strip (66..96); place cleanly below at y=102
        box_y = int(102 * sy)
        self._action_banner_rect = pygame.Rect(box_x, box_y, box_w, box_h)

        panel = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
        pygame.draw.rect(panel, (18, 22, 34, 228), (0, 0, box_w, box_h), border_radius=max(4, int(6 * min(sx, sy))))
        pygame.draw.rect(
            panel,
            (212, 178, 92, 245),
            (0, 0, box_w, box_h),
            width=max(1, int(2 * min(sx, sy))),
            border_radius=max(4, int(6 * min(sx, sy))),
        )

        txt_x = (box_w - txt_surf.get_width()) // 2
        txt_y = (box_h - txt_surf.get_height()) // 2
        panel.blit(txt_surf, (txt_x, txt_y))
        panel.set_alpha(alpha)
        surface.blit(panel, (box_x, box_y))

    def _get_party_anchor(self, char: Character) -> tuple[float, float]:
        party_index = next(
            (i for i, member in enumerate(self.session.party.active_members) if member.id == char.id),
            0,
        )
        party_row, party_col = divmod(party_index, 2)
        return 915.0 + party_col * 175.0, 340.0 + party_row * 124.0

    def _get_enemy_anchor(self, enemy: Enemy) -> tuple[float, float]:
        enemy_count = len(self.combat.enemies) if self.combat else 1
        enemy_index = self.combat.enemies.index(enemy) if (self.combat and enemy in self.combat.enemies) else 0
        is_elite = enemy.tier in (EnemyTier.ELITE, EnemyTier.BOSS)
        if enemy_count == 1:
            return 280.0, 472.0 if is_elite else 432.0
        if enemy_count == 2:
            return (200.0 if enemy_index == 0 else 370.0), (362.0 if enemy_index == 0 else 464.0)
        return 170.0 + (enemy_index % 2) * 195.0, min(472.0, 336.0 + enemy_index * 64.0)

    def _resolve_vfx_targets(self, res: Any) -> list[tuple[float, float]]:
        """Resolve world-space anchor coordinates for all targets of an action."""
        if not self.combat:
            return []
        anchors: list[tuple[float, float]] = []
        target_ids = res.target_ids or []
        for tid in target_ids:
            enemy = next((e for e in self.combat.enemies if e.id == tid), None)
            if enemy is not None:
                anchors.append(self._get_enemy_anchor(enemy))
                continue
            char = next((c for c in self.session.party.active_members if c.id == tid), None)
            if char is not None:
                anchors.append(self._get_party_anchor(char))
        if anchors:
            return anchors

        for tname in res.target_names or []:
            enemy = next((e for e in self.combat.enemies if e.name == tname), None)
            if enemy is not None:
                anchors.append(self._get_enemy_anchor(enemy))
                continue
            char = next((c for c in self.session.party.active_members if c.name == tname), None)
            if char is not None:
                anchors.append(self._get_party_anchor(char))
        return anchors

    def _spawn_skill_vfx(
        self, res: Any, vfx_cfg: SkillVFXConfig, is_enemy_caster: bool = False
    ) -> None:
        """Instantiate all declarative VFXPhase entries for a skill action."""
        if not self.combat:
            return
        if is_enemy_caster:
            caster_enemy = next((e for e in self.combat.enemies if e.name == res.source_name), None)
            caster_anchor = self._get_enemy_anchor(caster_enemy) if caster_enemy else (280.0, 432.0)
        else:
            caster_char = next(
                (c for c in self.session.party.active_members if c.name == res.source_name),
                None,
            )
            caster_anchor = self._get_party_anchor(caster_char) if caster_char else (915.0, 340.0)

        target_anchors = self._resolve_vfx_targets(res)
        if not target_anchors:
            target_anchors = [caster_anchor]

        for phase in vfx_cfg.phases:
            frame_count = phase.frame_count or self.sprite_manager.get_effect_frame_count(
                vfx_cfg.effect_id, phase.prefix
            )
            if frame_count <= 0:
                continue

            flip_x = is_enemy_caster and phase.flip_for_enemy
            dx = -phase.offset[0] if flip_x else phase.offset[0]
            dy = phase.offset[1]

            if phase.placement == "caster":
                self.active_vfx_instances.append(
                    {
                        "effect_id": vfx_cfg.effect_id,
                        "prefix": phase.prefix,
                        "frame_count": frame_count,
                        "elapsed": 0.0,
                        "start_time": phase.start_time,
                        "duration": max(0.01, phase.duration),
                        "start_x": caster_anchor[0] + dx,
                        "start_y": caster_anchor[1] + dy,
                        "end_x": caster_anchor[0] + dx,
                        "end_y": caster_anchor[1] + dy,
                        "arc_height": 0.0,
                        "scale": phase.scale,
                        "flip_x": flip_x,
                    }
                )
            elif phase.placement == "projectile_to_target":
                sx_pt = caster_anchor[0] + dx
                sy_pt = caster_anchor[1] + dy
                for tx, ty in target_anchors:
                    self.active_vfx_instances.append(
                        {
                            "effect_id": vfx_cfg.effect_id,
                            "prefix": phase.prefix,
                            "frame_count": frame_count,
                            "elapsed": 0.0,
                            "start_time": phase.start_time,
                            "duration": max(0.01, phase.duration),
                            "start_x": sx_pt,
                            "start_y": sy_pt,
                            "end_x": tx + (-24.0 if flip_x else 24.0),
                            "end_y": ty - 54.0,
                            "arc_height": phase.arc_height,
                            "scale": phase.scale,
                            "flip_x": flip_x,
                        }
                    )
            elif phase.placement == "target_each":
                for tx, ty in target_anchors:
                    self.active_vfx_instances.append(
                        {
                            "effect_id": vfx_cfg.effect_id,
                            "prefix": phase.prefix,
                            "frame_count": frame_count,
                            "elapsed": 0.0,
                            "start_time": phase.start_time,
                            "duration": max(0.01, phase.duration),
                            "start_x": tx + dx,
                            "start_y": ty + dy,
                            "end_x": tx + dx,
                            "end_y": ty + dy,
                            "arc_height": 0.0,
                            "scale": phase.scale,
                            "flip_x": flip_x,
                        }
                    )
            elif phase.placement == "target_group_center":
                avg_x = sum(pt[0] for pt in target_anchors) / len(target_anchors)
                avg_y = sum(pt[1] for pt in target_anchors) / len(target_anchors)
                self.active_vfx_instances.append(
                    {
                        "effect_id": vfx_cfg.effect_id,
                        "prefix": phase.prefix,
                        "frame_count": frame_count,
                        "elapsed": 0.0,
                        "start_time": phase.start_time,
                        "duration": max(0.01, phase.duration),
                        "start_x": avg_x + dx,
                        "start_y": avg_y + dy,
                        "end_x": avg_x + dx,
                        "end_y": avg_y + dy,
                        "arc_height": 0.0,
                        "scale": phase.scale,
                        "flip_x": flip_x,
                    }
                )

    def _draw_active_vfx(self, surface: pygame.Surface) -> None:
        if not self.active_vfx_instances:
            return
        screen_w, screen_h = surface.get_size()
        sx = screen_w / 1280.0
        sy = screen_h / 720.0
        base_pixel_scale = 2.0 * min(sx, sy)

        for inst in self.active_vfx_instances:
            local_elapsed = float(inst["elapsed"]) - float(inst["start_time"])
            if local_elapsed < 0.0:
                continue
            duration = max(0.01, float(inst["duration"]))
            progress = min(1.0, max(0.0, local_elapsed / duration))
            x = float(inst["start_x"]) + (
                float(inst["end_x"]) - float(inst["start_x"])
            ) * progress
            y = float(inst["start_y"]) + (
                float(inst["end_y"]) - float(inst["start_y"])
            ) * progress - math.sin(progress * math.pi) * float(inst["arc_height"])

            frame_count = max(1, int(inst["frame_count"]))
            frame_index = min(frame_count - 1, int(progress * frame_count))
            frame = self.sprite_manager.get_projectile_frame(
                str(inst["effect_id"]), frame_index, prefix=str(inst["prefix"])
            )
            if frame is None:
                continue

            if inst["flip_x"]:
                frame = pygame.transform.flip(frame, True, False)

            fw, fh = frame.get_size()
            scale = base_pixel_scale * float(inst["scale"])
            dw = max(8, int(round(fw * scale)))
            dh = max(8, int(round(fh * scale)))
            scaled = frame if (dw, dh) == (fw, fh) else pygame.transform.scale(frame, (dw, dh))
            dest = (int(x * sx - dw / 2), int(y * sy - dh / 2))
            surface.blit(scaled, dest)

    def _draw_battle_arena(self, surface: pygame.Surface) -> None:
        if self.current_background is not None:
            surface.blit(self.current_background, (0, 0))
            return

        # Fallback Sky gradient
        for y in range(180):
            ratio = y / 180.0
            r = int(14 * (1.0 - ratio) + 25 * ratio)
            g = int(18 * (1.0 - ratio) + 38 * ratio)
            b = int(36 * (1.0 - ratio) + 48 * ratio)
            pygame.draw.line(surface, (r, g, b), (0, y), (self.view_width, y))

        # Ground battle plane (y: 170 to 226)
        pygame.draw.rect(surface, (38, 55, 36), (0, 170, self.view_width, 56))
        # Ground shadow / grid accent
        for gy in range(170, 226, 10):
            pygame.draw.line(surface, (28, 42, 28), (0, gy), (self.view_width, gy), 1)

    def _draw_enemies(self, surface: pygame.Surface) -> None:
        sw_s, sh_s = surface.get_size()
        sx = sw_s / 1280.0
        sy = sh_s / 720.0
        pixel_scale = 2.0 * min(sx, sy)
        ui_font = get_font(max(12, int(18 * min(sx, sy))), bold=True)

        enemies = self.combat.enemies
        num_enemies = len(enemies)

        for idx, enemy in enumerate(enemies):
            is_elite = enemy.tier in (EnemyTier.ELITE, EnemyTier.BOSS)
            if num_enemies == 1:
                cx = 280.0
                foot_y = 472.0 if is_elite else 432.0
            elif num_enemies == 2:
                cx = 200.0 if idx == 0 else 370.0
                foot_y = 362.0 if idx == 0 else 464.0
            else:
                cx = 170.0 + (idx % 2) * 195.0
                foot_y = min(472.0, 336.0 + idx * 64.0)

            anim_state = self.enemy_anim_states.setdefault(
                self._enemy_anim_key(enemy),
                CombatantAnimState(phase_offset=idx * 0.9, is_player=False),
            )

            rx, ry, sw, sh = self.sprite_manager.draw_enemy(
                surface=surface,
                enemy=enemy,
                base_x=cx * sx,
                base_y=foot_y * sy,
                anim_state=anim_state,
                is_elite_or_boss=is_elite,
                pixel_scale=pixel_scale,
                anchor_bottom_center=True,
            )

            visual_hp = self._enemy_visual_hp(enemy)
            if visual_hp > 0:
                is_targeted = self._is_enemy_targeted(enemy)

                # Name and HP bar above sprite (clamped below turn order strip y=96)
                bar_w = max(int(96 * sx), min(int(180 * sx), sw))
                bar_h = max(4, int(8 * sy))
                bar_x = rx + (sw - bar_w) // 2
                bar_y = max(int(154 * sy), ry - int(10 * sy))
                cursor_y = bar_y - int(4 * sy)
                name_col = (255, 235, 90) if is_targeted else (240, 230, 210)
                name_txt = ui_font.render(f"({enemy.level}) {enemy.name}", True, name_col)
                name_x = rx + (sw - name_txt.get_width()) // 2
                name_y = cursor_y - name_txt.get_height()
                surface.blit(name_txt, (name_x, name_y))
                cursor_y = name_y - int(2 * sy)

                # Tribe & Intent readout (V2-2.1 & V2-2.4)
                from src.entities.enemy import EnemyTribe

                intent_info = self.combat.get_enemy_intents().get(enemy.id, {})
                tribe_tag = "ASTRAL" if enemy.tribe == EnemyTribe.ASTRAL_VOID else enemy.tribe.name
                tribe_col = (195, 130, 255) if enemy.tribe == EnemyTribe.ASTRAL_VOID else (180, 190, 210)
                intent_str = intent_info.get("intent", "")
                target_str = intent_info.get("target_name", "")
                meta_text = f"[{tribe_tag}]"
                if intent_str:
                    arrow = f"->{target_str[:8]}" if target_str and intent_str != "CHARGE" else ""
                    meta_text += f" {intent_str}{arrow}"
                meta_font = get_font(max(9, int(11 * min(sx, sy))), bold=True)
                meta_surf = meta_font.render(meta_text, True, tribe_col)
                meta_y = cursor_y - meta_surf.get_height()
                surface.blit(meta_surf, (rx + (sw - meta_surf.get_width()) // 2, meta_y))
                cursor_y = meta_y - int(2 * sy)

                # Telegraphed charge warning above enemy name
                if enemy.id in self.combat.telegraphed_actions:
                    tele_id = self.combat.telegraphed_actions[enemy.id]
                    tele_ab = ABILITY_REGISTRY.get(tele_id)
                    tele_name = tele_ab.name if tele_ab else tele_id.replace("_", " ").title()
                    pulse = 0.65 + 0.35 * math.sin(self.time_sec * 8.0)
                    warn_col = (255, int(110 + 90 * pulse), 60)
                    warn_font = get_font(max(11, int(14 * min(sx, sy))), bold=True)
                    warn_txt = warn_font.render(f"! CHARGING: {tele_name}", True, warn_col)
                    wx = rx + (sw - warn_txt.get_width()) // 2
                    wy = cursor_y - warn_txt.get_height() - int(4 * sy)
                    pygame.draw.rect(
                        surface,
                        (45, 16, 16),
                        (wx - 6, wy - 2, warn_txt.get_width() + 12, warn_txt.get_height() + 4),
                        border_radius=4,
                    )
                    surface.blit(warn_txt, (wx, wy))
                    cursor_y = wy - int(4 * sy)

                hp_ratio = visual_hp / max(1, enemy.stats.max_hp)
                pygame.draw.rect(surface, (50, 15, 15), (bar_x, bar_y, bar_w, bar_h))
                pygame.draw.rect(surface, (220, 50, 50), (bar_x, bar_y, int(bar_w * hp_ratio), bar_h))
                pygame.draw.rect(surface, (80, 30, 30), (bar_x, bar_y, bar_w, bar_h), 1)

                # Discovered / unknown weakness badges under HP bar
                next_y = bar_y + bar_h + max(2, int(4 * sy))
                if enemy.weaknesses:
                    e_key = enemy.sprite_id or enemy.id
                    known_w = set(self.session.party.discovered_weaknesses.get(e_key, []))
                    badge_font = get_font(max(10, int(12 * min(sx, sy))), bold=True)
                    bw = max(24, int(30 * sx))
                    bh = max(14, int(16 * sy))
                    bgap = max(2, int(4 * sx))
                    total_bw = len(enemy.weaknesses) * bw + (len(enemy.weaknesses) - 1) * bgap
                    bx = rx + (sw - total_bw) // 2
                    for w_elem in enemy.weaknesses:
                        if w_elem in known_w:
                            tag, col = _ELEMENT_BADGES.get(w_elem, (w_elem[:3], (220, 220, 220)))
                        else:
                            tag, col = "?", (120, 130, 155)
                        pygame.draw.rect(surface, (18, 22, 34), (bx, next_y, bw, bh), border_radius=3)
                        pygame.draw.rect(surface, col, (bx, next_y, bw, bh), 1, border_radius=3)
                        t_surf = badge_font.render(tag, True, col)
                        surface.blit(
                            t_surf,
                            (bx + (bw - t_surf.get_width()) // 2, next_y + (bh - t_surf.get_height()) // 2),
                        )
                        bx += bw + bgap
                    next_y += bh + max(2, int(3 * sy))

                if enemy.statuses:
                    icon_sz = max(16, int(20 * min(sx, sy)))
                    gap = max(2, int(4 * sx))
                    shown = enemy.statuses[:6]
                    total_w = len(shown) * icon_sz + (len(shown) - 1) * gap
                    ix = rx + (sw - total_w) // 2
                    iy = next_y
                    for st in shown:
                        icon = get_status_icon(st.status, size=icon_sz)
                        if icon is not None:
                            surface.blit(icon, (ix, iy))
                        ix += icon_sz + gap

                # Target Selection Pointer & Targeting Reticle
                if is_targeted:
                    # 1. Bouncing golden arrowhead hovering above enemy name/meta/warning
                    bounce = int(math.sin(self.time_sec * 9.0) * 6 * sy)
                    cx = rx + sw // 2
                    tip_y = max(int(124 * sy), cursor_y - int(4 * sy)) + bounce
                    pts = [
                        (cx, tip_y),
                        (cx - 10, tip_y - 14),
                        (cx - 4, tip_y - 14),
                        (cx - 4, tip_y - 24),
                        (cx + 4, tip_y - 24),
                        (cx + 4, tip_y - 14),
                        (cx + 10, tip_y - 14),
                    ]
                    pygame.draw.polygon(surface, (255, 235, 80), pts)
                    pygame.draw.polygon(surface, (80, 50, 10), pts, 1)

                    # 2. Gold corner reticle brackets around enemy sprite
                    box = pygame.Rect(rx - 6, ry - 6, sw + 12, sh + 12)
                    c_len = 12
                    g_col = (255, 220, 80)
                    # Top-Left
                    pygame.draw.line(surface, g_col, box.topleft, (box.left + c_len, box.top), 3)
                    pygame.draw.line(surface, g_col, box.topleft, (box.left, box.top + c_len), 3)
                    # Top-Right
                    pygame.draw.line(surface, g_col, box.topright, (box.right - c_len, box.top), 3)
                    pygame.draw.line(surface, g_col, box.topright, (box.right, box.top + c_len), 3)
                    # Bottom-Left
                    pygame.draw.line(surface, g_col, box.bottomleft, (box.left + c_len, box.bottom), 3)
                    pygame.draw.line(surface, g_col, box.bottomleft, (box.left, box.bottom - c_len), 3)
                    # Bottom-Right
                    pygame.draw.line(surface, g_col, box.bottomright, (box.right - c_len, box.bottom), 3)
                    pygame.draw.line(surface, g_col, box.bottomright, (box.right, box.bottom - c_len), 3)
            else:
                if anim_state.ko_alpha > 0.0:
                    ko_txt = ui_font.render(f"{enemy.name} [KO]", True, (140, 120, 120))
                    surface.blit(ko_txt, (rx, ry + sh // 2))

    def _draw_party(self, surface: pygame.Surface) -> None:
        sw_s, sh_s = surface.get_size()
        sx = sw_s / 1280.0
        sy = sh_s / 720.0
        pixel_scale = 2.0 * min(sx, sy)
        ui_font = get_font(max(12, int(18 * min(sx, sy))), bold=True)

        party_members = self.session.party.active_members
        active_char = self.combat.active_input_character

        # Arrange characters (64x80 -> 128x160, 72x96 -> 144x192) foot-anchored in 2x2 grid
        for idx, char in enumerate(party_members):
            row = idx // 2
            col = idx % 2

            cx = (915.0 + col * 175.0) * sx
            foot_y = (340.0 + row * 124.0) * sy

            anim_state = self.party_anim_states.setdefault(
                char.id, CombatantAnimState(phase_offset=idx * 0.7, is_player=True)
            )

            # Draw authentic 16-bit party member sprite facing left at exact 2x integer pixel scale
            rx, ry, sw, sh = self.sprite_manager.draw_party_member(
                surface=surface,
                char=char,
                base_x=cx,
                base_y=foot_y,
                anim_state=anim_state,
                pixel_scale=pixel_scale,
                anchor_bottom_center=True,
            )

            if char.is_alive:
                # Active Input Turn Indicator (bouncing gold pointer above character)
                if self.combat.phase == CombatPhase.COMMAND_INPUT and active_char and active_char.id == char.id:
                    bounce = int(math.sin(self.time_sec * 8.0) * 5 * sy)
                    cx = rx + sw // 2
                    pointer_pts = [
                        (cx, ry - 8 + bounce),
                        (cx - 8, ry - 20 + bounce),
                        (cx + 8, ry - 20 + bounce),
                    ]
                    pygame.draw.polygon(surface, (255, 225, 90), pointer_pts)
                    pygame.draw.polygon(surface, (70, 50, 10), pointer_pts, 1)

                # Ally Target Pointer (for healing skills or items)
                if self._is_party_member_targeted(char):
                    bounce = int(math.sin(self.time_sec * 9.0) * 6 * sy)
                    cx = rx + sw // 2
                    tip_y = ry - 10 + bounce
                    pts = [
                        (cx, tip_y),
                        (cx - 10, tip_y - 14),
                        (cx - 4, tip_y - 14),
                        (cx - 4, tip_y - 24),
                        (cx + 4, tip_y - 24),
                        (cx + 4, tip_y - 14),
                        (cx + 10, tip_y - 14),
                    ]
                    pygame.draw.polygon(surface, (80, 240, 140), pts)
                    pygame.draw.polygon(surface, (15, 70, 35), pts, 1)

                    # Green corner reticle brackets around party member
                    pbox = pygame.Rect(rx - 6, ry - 6, sw + 12, sh + 12)
                    c_len = 10
                    e_col = (80, 240, 140)
                    pygame.draw.line(surface, e_col, pbox.topleft, (pbox.left + c_len, pbox.top), 3)
                    pygame.draw.line(surface, e_col, pbox.topleft, (pbox.left, pbox.top + c_len), 3)
                    pygame.draw.line(surface, e_col, pbox.topright, (pbox.right - c_len, pbox.top), 3)
                    pygame.draw.line(surface, e_col, pbox.topright, (pbox.right, pbox.top + c_len), 3)
                    pygame.draw.line(surface, e_col, pbox.bottomleft, (pbox.left + c_len, pbox.bottom), 3)
                    pygame.draw.line(surface, e_col, pbox.bottomleft, (pbox.left, pbox.bottom - c_len), 3)
                    pygame.draw.line(surface, e_col, pbox.bottomright, (pbox.right - c_len, pbox.bottom), 3)
                    pygame.draw.line(surface, e_col, pbox.bottomright, (pbox.right, pbox.bottom - c_len), 3)
            else:
                ko_txt = ui_font.render(f"{char.name} [Fallen]", True, (160, 80, 80))
                surface.blit(ko_txt, (rx, ry + sh // 2))

    def _clear_ui(self) -> None:
        for w in self._ui_widgets:
            w.kill()
        self._ui_widgets.clear()
        self._last_ui_signature = None

    def _ui_signature(self) -> tuple[Any, ...]:
        if not self.combat:
            return ()
        active_char = self.combat.active_input_character
        if self._active_action_anim is not None and not self._active_action_anim["impact_triggered"]:
            last_log = self._pending_prev_log
        else:
            last_log = self.combat.combat_log[-1] if self.combat.combat_log else ""
        party_sig = tuple(
            (
                c.id,
                c.current_hp,
                c.effective_stats.max_hp,
                c.current_mp,
                c.effective_stats.max_mp,
                c.level,
                c.is_alive,
                c.astral_resonance,
                tuple((s.status.name, s.duration) for s in c.statuses),
            )
            for c in self.session.party.active_members
        )
        inv_sig = tuple(sorted((k, v) for k, v in self.session.party.inventory.items() if v > 0))
        fused_sig = (
            tuple((k, bool(v.get("use_fused", True))) for k, v in sorted(active_char.fused_abilities.items()))
            if active_char
            else ()
        )
        return (
            self._effective_ui_phase,
            self.menu_mode,
            self.main_index,
            self.skill_index,
            self.item_index,
            self.swap_index,
            self.target_index,
            self.combat.swaps_used_this_round,
            last_log,
            active_char.id if active_char else None,
            party_sig,
            fused_sig,
            inv_sig,
            tuple(sorted(self.combat.telegraphed_actions.items())),
            len(self.combat.action_queue),
        )

    def _sync_ui(self, force: bool = False) -> None:
        if not self.ui_manager or not self.combat:
            return
        sig = self._ui_signature()
        if not force and sig == self._last_ui_signature:
            return
        self._last_ui_signature = sig
        self._rebuild_ui()

    def _rebuild_ui(self) -> None:
        for w in self._ui_widgets:
            w.kill()
        self._ui_widgets.clear()
        self._main_buttons.clear()
        self._skill_buttons.clear()
        self._item_buttons.clear()
        self._swap_buttons.clear()
        self._back_btn = None
        self._toggle_fused_btn = None
        self._target_confirm_btn = None
        self._party_card_targets.clear()

        if not self.ui_manager or not self.combat:
            return

        mgr = self.ui_manager.manager
        r = self.ui_manager.rect

        # 1. Top Announcement Banner
        if self._active_action_anim is not None and not self._active_action_anim["impact_triggered"]:
            last_log = self._pending_prev_log or "Round Begin"
        else:
            last_log = self.combat.combat_log[-1] if self.combat.combat_log else "Round Begin"
        banner = pygame_gui.elements.UIPanel(
            relative_rect=r(40, 14, 1200, 48),
            manager=mgr,
            object_id=ObjectID(class_id="@rpg_panel_gold"),
        )
        banner_lbl = pygame_gui.elements.UILabel(
            relative_rect=r(18, 6, 1164, 34),
            text="",
            manager=mgr,
            container=banner,
            object_id=ObjectID(class_id="@sub_header_label"),
        )
        set_fitted_text(banner_lbl, last_log)
        self._ui_widgets.append(banner)

        # 1b. Turn Order Strip
        turn_rect = r(40, 66, 1200, 30)
        self._turn_strip_rect = turn_rect
        turn_surf = self._render_turn_order_strip(turn_rect.width, turn_rect.height)
        turn_img = pygame_gui.elements.UIImage(
            relative_rect=turn_rect,
            image_surface=turn_surf,
            manager=mgr,
        )
        self._ui_widgets.append(turn_img)

        # 2. Bottom-Left Action Panel (compact 2 columns x 3 rows)
        action_panel = pygame_gui.elements.UIPanel(
            relative_rect=r(30, 486, 456, 166),
            manager=mgr,
            object_id=ObjectID(class_id="@rpg_panel_gold"),
        )
        attach_ornate_corners(action_panel, self.ui_manager)
        self._ui_widgets.append(action_panel)

        active_char = self.combat.active_input_character
        if self.menu_mode == "MAIN":
            header = f"{active_char.name}'s Turn" if active_char else "Actions"
            hdr_lbl = pygame_gui.elements.UILabel(
                relative_rect=r(44, 8, 364, 28),
                text="",
                manager=mgr,
                container=action_panel,
                object_id=ObjectID(class_id="@sub_header_label"),
            )
            set_fitted_text(hdr_lbl, header)
            from src.core.i18n import t_or

            for idx, opt in enumerate(self.main_options):
                col = idx // 3
                row = idx % 3
                btn = pygame_gui.elements.UIButton(
                    relative_rect=r(24 + col * 204, 40 + row * 38, 196, 34),
                    text=t_or(f"combat.cmd.{opt}", opt),
                    manager=mgr,
                    container=action_panel,
                    object_id=ObjectID(class_id="@rpg_button"),
                )
                set_button_selected(btn, idx == self.main_index)
                self._main_buttons.append(btn)

        elif self.menu_mode == "SKILLS":
            pygame_gui.elements.UILabel(
                relative_rect=r(44, 8, 148, 28),
                text="Select Ability",
                manager=mgr,
                container=action_panel,
                object_id=ObjectID(class_id="@sub_header_label"),
            )
            self._back_btn = pygame_gui.elements.UIButton(
                relative_rect=r(328, 6, 80, 30),
                text="Back",
                manager=mgr,
                container=action_panel,
                object_id=ObjectID(class_id="@hud_btn"),
            )
            if active_char:
                from src.systems.progression.astral_weaving import resolve_ability_for_character

                abilities = active_char.learned_abilities[:6]
                for idx, ab_id in enumerate(abilities):
                    ab, is_fused, _has_f = resolve_ability_for_character(active_char, ab_id)
                    if not ab:
                        continue
                    col = idx // 3
                    row = idx % 3
                    tag = "*" if is_fused else ""
                    suffix = f"{tag} ({ab.mp_cost})"
                    btn = pygame_gui.elements.UIButton(
                        relative_rect=r(24 + col * 204, 40 + row * 38, 196, 34),
                        text=f"{ab.name}{suffix}",
                        manager=mgr,
                        container=action_panel,
                        object_id=ObjectID(class_id="@rpg_button"),
                    )
                    set_button_selected(btn, idx == self.skill_index)
                    if btn.font is not None:
                        avail_w = max(40, btn.rect.width - 22)
                        if btn.font.get_rect(f"{ab.name}{suffix}").width > avail_w:
                            sfx_w = btn.font.get_rect(suffix).width
                            short_name = truncate_text_to_width(ab.name, max(24, avail_w - sfx_w), btn.font)
                            btn.set_text(f"{short_name}{suffix}")
                    self._skill_buttons.append((btn, idx))
                if abilities:
                    sel_id = abilities[self.skill_index % len(abilities)]
                    _ab, sel_fused, sel_has = resolve_ability_for_character(active_char, sel_id)
                    if sel_has:
                        self._toggle_fused_btn = pygame_gui.elements.UIButton(
                            relative_rect=r(196, 6, 126, 30),
                            text="[TAB] Fused" if sel_fused else "[TAB] Norm",
                            manager=mgr,
                            container=action_panel,
                            object_id=ObjectID(class_id="@hud_btn"),
                        )

        elif self.menu_mode == "ITEMS":
            items = [(iid, self.session.party.inventory.get(iid, 0)) for iid in self._get_combat_consumables()]
            total_pages = max(1, (len(items) + 5) // 6)
            cur_page = (self.item_index // 6) if items else 0
            page_tag = f" ({cur_page + 1}/{total_pages})" if total_pages > 1 else ""
            pygame_gui.elements.UILabel(
                relative_rect=r(44, 8, 250, 28),
                text=f"Select Item{page_tag}",
                manager=mgr,
                container=action_panel,
                object_id=ObjectID(class_id="@sub_header_label"),
            )
            self._back_btn = pygame_gui.elements.UIButton(
                relative_rect=r(328, 6, 80, 30),
                text="Back",
                manager=mgr,
                container=action_panel,
                object_id=ObjectID(class_id="@hud_btn"),
            )
            if not items:
                pygame_gui.elements.UILabel(
                    relative_rect=r(40, 56, 340, 30),
                    text="No usable items.",
                    manager=mgr,
                    container=action_panel,
                    object_id=ObjectID(class_id="@muted_label"),
                )
            else:
                from src.data.items import ITEM_REGISTRY

                start_idx = cur_page * 6
                page_items = items[start_idx : start_idx + 6]
                for idx, (it_id, qty) in enumerate(page_items):
                    abs_idx = start_idx + idx
                    col = idx // 3
                    row = idx % 3
                    it_def = ITEM_REGISTRY.get(it_id)
                    it_name = it_def.name if it_def else it_id.replace("_", " ").title()
                    suffix = f" x{qty}"
                    btn = pygame_gui.elements.UIButton(
                        relative_rect=r(24 + col * 204, 40 + row * 38, 196, 34),
                        text=f"{it_name}{suffix}",
                        manager=mgr,
                        container=action_panel,
                        object_id=ObjectID(class_id="@rpg_button"),
                    )
                    set_button_selected(btn, abs_idx == self.item_index)
                    if btn.font is not None:
                        avail_w = max(40, btn.rect.width - 22)
                        if btn.font.get_rect(f"{it_name}{suffix}").width > avail_w:
                            sfx_w = btn.font.get_rect(suffix).width
                            short_name = truncate_text_to_width(it_name, max(24, avail_w - sfx_w), btn.font)
                            btn.set_text(f"{short_name}{suffix}")
                    self._item_buttons.append((btn, abs_idx))

        elif self.menu_mode == "SWAP":
            pygame_gui.elements.UILabel(
                relative_rect=r(44, 8, 250, 28),
                text="Tag-Swap",
                manager=mgr,
                container=action_panel,
                object_id=ObjectID(class_id="@sub_header_label"),
            )
            self._back_btn = pygame_gui.elements.UIButton(
                relative_rect=r(328, 6, 80, 30),
                text="Back",
                manager=mgr,
                container=action_panel,
                object_id=ObjectID(class_id="@hud_btn"),
            )
            reserve = self.session.party.reserve_members
            for idx, r_char in enumerate(reserve[:6]):
                col = idx // 3
                row = idx % 3
                status_tag = "" if r_char.is_alive else " [KO]"
                btn = pygame_gui.elements.UIButton(
                    relative_rect=r(24 + col * 204, 40 + row * 38, 196, 34),
                    text="",
                    manager=mgr,
                    container=action_panel,
                    object_id=ObjectID(class_id="@rpg_button"),
                )
                set_button_selected(btn, idx == self.swap_index)
                set_fitted_text(btn, f"{r_char.name} Lv.{r_char.level}{status_tag}")
                self._swap_buttons.append((btn, idx))

        elif self.menu_mode == "TARGET":
            from src.data.items import ITEM_REGISTRY as _IR
            from src.systems.progression.astral_weaving import resolve_ability_for_character

            if active_char:
                ab, _is_f, _has_f = resolve_ability_for_character(
                    active_char, self.selected_ability_id or "basic_attack"
                )
            else:
                ab = ABILITY_REGISTRY.get(self.selected_ability_id or "basic_attack")
            sel_it = _IR.get(self.selected_item_id or "") if self.selected_action_type == ActionType.ITEM else None
            if sel_it is not None and sel_it.target_all_allies:
                hint = "Target: All Allies  [ENTER Confirm]"
            elif self.selected_action_type != ActionType.ITEM and ab and ab.scope == TargetScope.ALL_ENEMIES:
                hint = "Target: All Enemies  [ENTER Confirm]"
            elif self.selected_action_type != ActionType.ITEM and ab and ab.scope == TargetScope.ALL_ALLIES:
                hint = "Target: All Allies  [ENTER Confirm]"
            elif self.selected_action_type != ActionType.ITEM and ab and ab.scope == TargetScope.SELF:
                hint = "Target: Self  [ENTER Confirm]"
            else:
                hint = "Use Arrow Keys to select target"
            pygame_gui.elements.UILabel(
                relative_rect=r(44, 8, 250, 28),
                text="Choose Target",
                manager=mgr,
                container=action_panel,
                object_id=ObjectID(class_id="@sub_header_label"),
            )
            self._back_btn = pygame_gui.elements.UIButton(
                relative_rect=r(328, 6, 80, 30),
                text="Back",
                manager=mgr,
                container=action_panel,
                object_id=ObjectID(class_id="@hud_btn"),
            )
            hint_lbl = pygame_gui.elements.UILabel(
                relative_rect=r(24, 52, 408, 28),
                text="",
                manager=mgr,
                container=action_panel,
                object_id=ObjectID(class_id="@muted_label"),
            )
            set_fitted_text(hint_lbl, hint)
            self._target_confirm_btn = pygame_gui.elements.UIButton(
                relative_rect=r(138, 92, 180, 36),
                text="Confirm Target",
                manager=mgr,
                container=action_panel,
                object_id=ObjectID(class_id="@rpg_button_selected"),
            )

        # 3. Bottom-Right Party Status Table (compact 2x2 grid)
        status_panel = pygame_gui.elements.UIPanel(
            relative_rect=r(498, 486, 752, 166),
            manager=mgr,
            object_id=ObjectID(class_id="@rpg_panel_gold"),
        )
        attach_ornate_corners(status_panel, self.ui_manager)
        self._ui_widgets.append(status_panel)

        any_ally_targeted = self.menu_mode == "TARGET" and any(
            self._is_party_member_targeted(c) for c in self.session.party.active_members
        )
        for idx, char in enumerate(self.session.party.active_members):
            row = idx // 2
            col = idx % 2
            cell_x = 18 + col * 360
            cell_y = 14 + row * 70
            is_active = active_char is not None and active_char.id == char.id
            is_card_highlighted = self._is_party_member_targeted(char) if any_ally_targeted else is_active

            card = pygame_gui.elements.UIPanel(
                relative_rect=r(cell_x, cell_y, 352, 64),
                manager=mgr,
                container=status_panel,
                object_id=ObjectID(class_id="@rpg_card_selected" if is_card_highlighted else "@rpg_card"),
            )
            self._party_card_targets.append((card.get_abs_rect(), char.id))

            name_suffix = "" if char.is_alive else " [KO]"
            res_tag = f" R:{char.astral_resonance}!" if char.astral_resonance >= 60 else (
                f" R:{char.astral_resonance}" if char.astral_resonance > 0 else ""
            )
            icon_count = min(len(char.statuses), 5)
            hdr_w = 326 if icon_count == 0 else max(184, 320 - icon_count * 24 - 14)
            card_lbl = pygame_gui.elements.UILabel(
                relative_rect=r(12, 6, hdr_w, 26),
                text="",
                manager=mgr,
                container=card,
                object_id=ObjectID(class_id="@sub_header_label" if char.is_alive else "@muted_label"),
            )
            set_fitted_text(card_lbl, f"{char.name} Lv.{char.level}{res_tag}{name_suffix}")
            if char.statuses:
                icon_rect_sz = r(0, 0, 20, 20).width
                for st_idx, st in enumerate(char.statuses[:5]):
                    icon_surf = get_status_icon(st.status, size=icon_rect_sz)
                    if icon_surf is not None:
                        pygame_gui.elements.UIImage(
                            relative_rect=r(320 - st_idx * 24, 9, 20, 20),
                            image_surface=icon_surf,
                            manager=mgr,
                            container=card,
                        )
            eff = char.effective_stats
            StatBar(
                relative_rect=r(12, 35, 160, 22),
                manager=mgr,
                prefix="HP",
                current_value=char.current_hp,
                max_value=eff.max_hp,
                container=card,
                object_id=ObjectID(object_id="#hp_bar"),
            )
            StatBar(
                relative_rect=r(180, 35, 160, 22),
                manager=mgr,
                prefix="MP",
                current_value=char.current_mp,
                max_value=eff.max_mp,
                container=card,
                object_id=ObjectID(object_id="#mp_bar"),
            )

        # 4. Bottom Navigation Bar
        bottom_bar = pygame_gui.elements.UIPanel(
            relative_rect=r(30, 662, 1220, 44),
            manager=mgr,
            object_id=ObjectID(class_id="@rpg_panel"),
        )
        foot_lbl = pygame_gui.elements.UILabel(
            relative_rect=r(18, 6, 1184, 30),
            text="",
            manager=mgr,
            container=bottom_bar,
            object_id=ObjectID(class_id="@footer_label"),
        )
        set_fitted_text(foot_lbl, self._format_bottom_tooltip())
        self._ui_widgets.append(bottom_bar)

        # 5. Victory / Defeat Modal Overlays
        ui_phase = self._effective_ui_phase
        if ui_phase in (CombatPhase.VICTORY, CombatPhase.ESCAPED):
            modal = pygame_gui.elements.UIPanel(
                relative_rect=r(340, 170, 600, 320),
                starting_height=100,
                manager=mgr,
                object_id=ObjectID(class_id="@rpg_panel_gold"),
            )
            attach_ornate_corners(modal, self.ui_manager, starting_height=5)
            title = "VICTORY!" if ui_phase == CombatPhase.VICTORY else "ESCAPED!"
            pygame_gui.elements.UILabel(
                relative_rect=r(56, 22, 488, 48),
                text=title,
                manager=mgr,
                container=modal,
                object_id=ObjectID(class_id="@victory_header"),
            )
            rewards = self.combat.victory_rewards
            if rewards:
                exp_lbl = pygame_gui.elements.UILabel(
                    relative_rect=r(40, 84, 520, 32),
                    text="",
                    manager=mgr,
                    container=modal,
                    object_id=ObjectID(class_id="@centered_label"),
                )
                set_fitted_text(
                    exp_lbl,
                    f"Experience: +{rewards.get('total_exp', 0)} EXP ({rewards.get('exp_per_member', 0)} each)"
                    + (
                        f" | Reserve: +{rewards['reserve_exp']} EXP"
                        if rewards.get("reserve_exp", 0) > 0
                        else ""
                    ),
                )
                pygame_gui.elements.UILabel(
                    relative_rect=r(40, 124, 520, 32),
                    text=f"Gold Earned: +{rewards.get('total_gold', 0)} G",
                    manager=mgr,
                    container=modal,
                    object_id=ObjectID(class_id="@centered_sub_header_label"),
                )
                drops = rewards.get("dropped_items", [])
                drop_str = ", ".join(d.replace("_", " ").title() for d in drops) if drops else "None"
                pygame_gui.elements.UITextBox(
                    html_text=f"<p align='center'><font color='#A6B0C8'>Loot: {html.escape(drop_str)}</font></p>",
                    relative_rect=r(40, 158, 520, 86),
                    manager=mgr,
                    container=modal,
                    object_id=ObjectID(class_id="@rpg_textbox_clean"),
                )
            pygame_gui.elements.UILabel(
                relative_rect=r(56, 252, 488, 36),
                text="Press [ENTER] to return to world",
                manager=mgr,
                container=modal,
                object_id=ObjectID(class_id="@centered_sub_header_label"),
            )
            self._ui_widgets.append(modal)

        elif ui_phase == CombatPhase.DEFEAT:
            modal = pygame_gui.elements.UIPanel(
                relative_rect=r(340, 170, 600, 320),
                starting_height=100,
                manager=mgr,
                object_id=ObjectID(class_id="@rpg_panel_gold"),
            )
            attach_ornate_corners(modal, self.ui_manager, starting_height=5)
            pygame_gui.elements.UILabel(
                relative_rect=r(56, 20, 488, 44),
                text=t("combat.defeat.title"),
                manager=mgr,
                container=modal,
                object_id=ObjectID(class_id="@victory_header"),
            )
            pygame_gui.elements.UILabel(
                relative_rect=r(40, 72, 520, 32),
                text=t("combat.defeat.subtitle"),
                manager=mgr,
                container=modal,
                object_id=ObjectID(class_id="@centered_muted_label"),
            )
            self._defeat_buttons = []
            defeat_labels = (
                t("combat.defeat.retry"),
                t("combat.defeat.reequip_retry"),
                t("combat.defeat.load_save"),
            )
            for idx, lbl in enumerate(defeat_labels):
                btn = pygame_gui.elements.UIButton(
                    relative_rect=r(120, 122 + idx * 54, 360, 44),
                    text=lbl,
                    manager=mgr,
                    container=modal,
                    object_id=ObjectID(
                        class_id="@title_button_selected" if idx == self.defeat_index else "@title_button"
                    ),
                )
                self._defeat_buttons.append(btn)
            self._ui_widgets.append(modal)

    def _render_turn_order_strip(self, width: int, height: int) -> pygame.Surface:
        surf = pygame.Surface((max(64, width), max(16, height)), pygame.SRCALPHA)
        surf.fill((14, 18, 30, 195))
        pygame.draw.rect(surf, (60, 72, 102), (0, 0, surf.get_width(), surf.get_height()), 1, border_radius=5)

        if not self.combat:
            return surf

        entries = self.combat.get_turn_order_preview()[:8]
        font = get_font(max(11, int(height * 0.50)), bold=True)
        lbl = font.render("TURN:", True, (230, 190, 90))
        x = 10
        surf.blit(lbl, (x, (height - lbl.get_height()) // 2))
        x += lbl.get_width() + 10

        for idx, entry in enumerate(entries):
            tag = f"{entry.name[:10]}{' [DEF]' if entry.is_defending else ''}"
            t_surf = font.render(tag, True, (245, 240, 230))
            pill_w = t_surf.get_width() + 14
            pill_h = height - 6
            if x + pill_w > width - 8:
                break
            bg = (30, 56, 98) if entry.is_player else (88, 28, 36)
            border = (255, 224, 110) if idx == 0 else ((90, 145, 220) if entry.is_player else (200, 80, 90))
            pygame.draw.rect(surf, bg, (x, 3, pill_w, pill_h), border_radius=4)
            pygame.draw.rect(surf, border, (x, 3, pill_w, pill_h), 2 if idx == 0 else 1, border_radius=4)
            surf.blit(t_surf, (x + 7, 3 + (pill_h - t_surf.get_height()) // 2))
            x += pill_w + 14
            if idx < len(entries) - 1 and x + 10 < width:
                arr = font.render(">", True, (150, 160, 185))
                surf.blit(arr, (x - 10, (height - arr.get_height()) // 2))
        return surf

    def _format_bottom_tooltip(self) -> str:
        gp = self.gamepad
        p_ok = gp.get_prompt("confirm") if gp is not None else "[ENTER / Space]"
        p_esc = gp.get_prompt("cancel") if gp is not None else "[ESC]"
        p_spd = gp.get_prompt("speed") if gp is not None else "[R]"
        p_auto = gp.get_prompt("auto") if gp is not None else "[F]"
        if not self.combat:
            return (
                f"[WASD / Arrows] Move / Select    {p_ok} Confirm    {p_esc} Back / Cancel"
                f"    {p_spd} {int(self.combat_speed_multiplier)}x    {p_auto} Auto"
            )

        active_char = self.combat.active_input_character
        if self.menu_mode == "SKILLS" and active_char:
            abilities = active_char.learned_abilities[:6]
            if abilities:
                from src.systems.progression.astral_weaving import resolve_ability_for_character

                ab_id = abilities[self.skill_index % len(abilities)]
                ab, is_fused, has_fusion = resolve_ability_for_character(active_char, ab_id)
                if ab:
                    mp_warn = " [LOW MP]" if active_char.current_mp < ab.mp_cost else ""
                    fuse_tag = " [FUSED]" if is_fused else (" [NORM]" if has_fusion else "")
                    toggle_hint = " | [TAB] Toggle" if has_fusion else ""
                    return (
                        f"{ab.name}{fuse_tag} [{ab.element.name.title()}] MP: {ab.mp_cost}{mp_warn} | "
                        f"Pwr: {ab.power} | {ab.scope.name.replace('_', ' ').title()}{toggle_hint}"
                    )
        elif self.menu_mode == "ITEMS":
            items = self._get_combat_consumables()
            if items:
                from src.data.items import ITEM_REGISTRY

                it_id = items[self.item_index % len(items)]
                qty = self.session.party.inventory.get(it_id, 0)
                it_def = ITEM_REGISTRY.get(it_id)
                if it_def:
                    return f"{it_def.name} (x{qty}) — {it_def.description}"
                return f"{it_id.replace('_', ' ').title()} (x{qty})"

        gp = self.gamepad
        p_ok = gp.get_prompt("confirm") if gp is not None else "[ENTER / Space]"
        p_esc = gp.get_prompt("cancel") if gp is not None else "[ESC]"
        p_spd = gp.get_prompt("speed") if gp is not None else "[R]"
        p_auto = gp.get_prompt("auto") if gp is not None else "[F]"
        return (
            f"[WASD / Arrows] Move / Select    {p_ok} Confirm    {p_esc} Back / Cancel"
            f"    {p_spd} {int(self.combat_speed_multiplier)}x    {p_auto} Auto"
        )
