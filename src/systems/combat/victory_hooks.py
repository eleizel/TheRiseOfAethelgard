"""Declarative post-combat boss/encounter victory hooks (pure domain)."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from src.core.session import GameSession


@dataclass(frozen=True)
class BossVictoryHook:
    """Declarative rule evaluated when an enemy with `enemy_id` is defeated in combat."""

    enemy_id: str
    set_flag: str | None = None
    pending_dialogue_id: str | None = None
    condition: Callable[[GameSession], bool] | None = None
    dialogue_condition: Callable[[GameSession], bool] | None = None


BOSS_VICTORY_HOOKS: Final[tuple[BossVictoryHook, ...]] = (
    BossVictoryHook(
        enemy_id="mandragora_matron",
        pending_dialogue_id="lyra_rescue_dialogue",
        dialogue_condition=lambda s: not s.has_character("lyra"),
    ),
    BossVictoryHook(
        enemy_id="verdant_abomination",
        set_flag="verdant_abomination_defeated",
        pending_dialogue_id="jack_join_dialogue",
        condition=lambda s: (
            s.map_id == "greywood_spore_hollow"
            or s.quest_manager.is_quest_active("tracks_in_greywood")
        ),
        dialogue_condition=lambda s: (
            not s.has_character("jack")
            or s.quest_manager.is_step_active("tracks_in_greywood", "rescue_greywood_hunters")
        ),
    ),
    BossVictoryHook(enemy_id="council_captain_varrick", set_flag="varrick_defeated"),
    BossVictoryHook(enemy_id="inquisitor_solarius", set_flag="solarius_defeated"),
    BossVictoryHook(enemy_id="rift_warden", set_flag="rift_warden_defeated"),
    BossVictoryHook(enemy_id="high_inquisitor_malcor", set_flag="malcor_defeated"),
    BossVictoryHook(
        enemy_id="high_prelate_aldric",
        set_flag="aldric_defeated",
        pending_dialogue_id="aldric_confession_dialogue",
        dialogue_condition=lambda s: not s.party.quest_flags.get("aldric_confessed"),
    ),
    BossVictoryHook(enemy_id="baroness_vespera", set_flag="vespera_defeated"),
    BossVictoryHook(
        enemy_id="rift_warden",
        set_flag="trial_vanguard_defeated",
        condition=lambda s: s.quest_manager.is_quest_active("trial_of_the_regent"),
    ),
    BossVictoryHook(enemy_id="ashen_overseer", set_flag="overseer_defeated"),
    BossVictoryHook(enemy_id="null_singularity", set_flag="singularity_defeated"),
    BossVictoryHook(
        enemy_id="vaelor_astral_regent",
        set_flag="vaelor_phase1_defeated",
        pending_dialogue_id="vaelor_phase2_transform",
        dialogue_condition=lambda s: not s.party.quest_flags.get("vaelor_phase2_defeated"),
    ),
    BossVictoryHook(
        enemy_id="devouring_constellation",
        set_flag="vaelor_phase2_defeated",
        pending_dialogue_id="vaelor_final_defeat_dialogue",
        dialogue_condition=lambda s: not s.party.quest_flags.get("campaign_complete"),
    ),
    BossVictoryHook(enemy_id="flayed_duelist", set_flag="flayed_duelist_defeated"),
    BossVictoryHook(enemy_id="molten_sovereign", set_flag="molten_sovereign_defeated"),
    BossVictoryHook(enemy_id="brass_tyrant_mk4", set_flag="brass_tyrant_defeated"),
    BossVictoryHook(enemy_id="blood_god_avatar", set_flag="blood_god_avatar_defeated"),
    BossVictoryHook(enemy_id="blightmane_alpha", set_flag="blightmane_alpha_defeated"),
    BossVictoryHook(enemy_id="obsidian_reliquary_warden", set_flag="obsidian_warden_defeated"),
    BossVictoryHook(enemy_id="abyssal_cistern_maw", set_flag="abyssal_maw_defeated"),
    BossVictoryHook(enemy_id="echo_of_the_first_star", set_flag="echo_first_star_defeated"),
)


def apply_combat_victory_hooks(session: GameSession, enemy_ids: set[str]) -> None:
    """Apply declarative boss/encounter victory flags, Codex/Bounty tracking, and dialogues."""
    from src.systems.codex.codex_service import CodexService
    from src.systems.combat.boss_rush import BountyManager

    CodexService.record_enemies_defeated(session, enemy_ids)
    BountyManager.record_kills(session, enemy_ids)

    for hook in BOSS_VICTORY_HOOKS:
        if hook.enemy_id not in enemy_ids:
            continue
        if hook.condition is not None and not hook.condition(session):
            continue
        if hook.set_flag:
            session.party.quest_flags[hook.set_flag] = True
        if hook.pending_dialogue_id:
            if hook.dialogue_condition is None or hook.dialogue_condition(session):
                session.pending_dialogue_id = hook.pending_dialogue_id

    from src.systems.achievements import AchievementManager

    AchievementManager.evaluate_session(session, combat_won=True)
