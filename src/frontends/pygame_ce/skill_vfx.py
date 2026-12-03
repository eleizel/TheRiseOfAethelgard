"""Declarative data-driven VFX configuration for combat skills and abilities."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final, Literal

PlacementMode = Literal[
    "caster",
    "projectile_to_target",
    "target_each",
    "target_group_center",
]
CasterAnimMode = Literal["lunge", "spell", "none"]


@dataclass(frozen=True)
class VFXPhase:
    """Single visual effect phase within a skill's presentation timeline."""

    prefix: str
    placement: PlacementMode
    start_time: float = 0.0
    duration: float = 0.60
    frame_count: int | None = None
    offset: tuple[float, float] = (0.0, 0.0)
    arc_height: float = 0.0
    scale: float = 1.0
    flip_for_enemy: bool = True


@dataclass(frozen=True)
class SkillVFXConfig:
    """Complete VFX and timing blueprint for a combat ability."""

    effect_id: str
    caster_anim: CasterAnimMode = "lunge"
    total_duration: float = 1.50
    impact_time: float = 0.75
    spell_duration: float = 0.80
    phases: tuple[VFXPhase, ...] = ()


SKILL_VFX_REGISTRY: Final[dict[str, SkillVFXConfig]] = {
    # Rowan (Vanguard)
    "shield_slam": SkillVFXConfig(
        effect_id="shield_slam",
        caster_anim="lunge",
        total_duration=1.50,
        impact_time=0.60,
        spell_duration=0.80,
        phases=(
            VFXPhase(
                prefix="impact",
                placement="target_each",
                start_time=0.25,
                duration=1.00,
                frame_count=8,
                offset=(0.0, -54.0),
                scale=1.15,
            ),
        ),
    ),
    "radiant_slash": SkillVFXConfig(
        effect_id="radiant_slash",
        caster_anim="lunge",
        total_duration=1.50,
        impact_time=0.60,
        spell_duration=0.80,
        phases=(
            VFXPhase(
                prefix="slash",
                placement="target_each",
                start_time=0.20,
                duration=1.05,
                frame_count=8,
                offset=(0.0, -56.0),
                scale=1.15,
            ),
        ),
    ),
    "rally_guard": SkillVFXConfig(
        effect_id="rally_guard",
        caster_anim="spell",
        total_duration=1.50,
        impact_time=0.65,
        spell_duration=0.80,
        phases=(
            VFXPhase(
                prefix="buff",
                placement="target_each",
                start_time=0.15,
                duration=1.15,
                frame_count=8,
                offset=(0.0, -64.0),
                scale=1.10,
            ),
        ),
    ),
    "aegis_bash": SkillVFXConfig(
        effect_id="aegis_bash",
        caster_anim="lunge",
        total_duration=1.50,
        impact_time=0.65,
        spell_duration=0.80,
        phases=(
            VFXPhase(
                prefix="impact",
                placement="target_each",
                start_time=0.20,
                duration=1.10,
                frame_count=8,
                offset=(0.0, -56.0),
                scale=1.25,
            ),
        ),
    ),
    "holy_brand": SkillVFXConfig(
        effect_id="holy_brand",
        caster_anim="spell",
        total_duration=1.50,
        impact_time=0.65,
        spell_duration=0.80,
        phases=(
            VFXPhase(
                prefix="impact",
                placement="target_each",
                start_time=0.15,
                duration=1.15,
                frame_count=8,
                offset=(0.0, -60.0),
                scale=1.20,
            ),
        ),
    ),
    "sunwarden_bastion": SkillVFXConfig(
        effect_id="sunwarden_bastion",
        caster_anim="spell",
        total_duration=1.50,
        impact_time=0.70,
        spell_duration=0.80,
        phases=(
            VFXPhase(
                prefix="charge",
                placement="caster",
                start_time=0.0,
                duration=0.45,
                frame_count=8,
                offset=(0.0, -64.0),
                scale=1.10,
            ),
            VFXPhase(
                prefix="buff",
                placement="target_each",
                start_time=0.30,
                duration=1.15,
                frame_count=8,
                offset=(0.0, -64.0),
                scale=1.20,
            ),
        ),
    ),
    "violet_ember": SkillVFXConfig(
        effect_id="violet_ember",
        caster_anim="spell",
        total_duration=1.50,
        impact_time=1.15,
        spell_duration=0.80,
        phases=(
            VFXPhase(
                prefix="charge",
                placement="caster",
                start_time=0.0,
                duration=0.65,
                frame_count=8,
                offset=(-54.0, -102.0),
            ),
            VFXPhase(
                prefix="projectile",
                placement="projectile_to_target",
                start_time=0.65,
                duration=0.50,
                frame_count=8,
                offset=(-54.0, -102.0),
                arc_height=26.0,
            ),
        ),
    ),
    "wisteria_blaze": SkillVFXConfig(
        effect_id="wisteria_blaze",
        caster_anim="spell",
        total_duration=1.50,
        impact_time=0.75,
        spell_duration=0.80,
        phases=(
            VFXPhase(
                prefix="burn",
                placement="target_each",
                start_time=0.20,
                duration=1.10,
                frame_count=8,
                offset=(0.0, -76.0),
                scale=1.15,
            ),
        ),
    ),
    "orchid_inferno": SkillVFXConfig(
        effect_id="orchid_inferno",
        caster_anim="spell",
        total_duration=1.50,
        impact_time=0.75,
        spell_duration=0.80,
        phases=(
            VFXPhase(
                prefix="inferno",
                placement="target_group_center",
                start_time=0.15,
                duration=1.20,
                frame_count=8,
                offset=(0.0, -80.0),
                scale=1.15,
            ),
        ),
    ),
    "orchid_mist": SkillVFXConfig(
        effect_id="orchid_mist",
        caster_anim="spell",
        total_duration=1.50,
        impact_time=0.75,
        spell_duration=0.80,
        phases=(
            VFXPhase(
                prefix="mist",
                placement="target_each",
                start_time=0.15,
                duration=1.15,
                frame_count=8,
                offset=(0.0, -56.0),
                scale=1.15,
            ),
        ),
    ),
    "amethyst_ward": SkillVFXConfig(
        effect_id="amethyst_ward",
        caster_anim="spell",
        total_duration=1.50,
        impact_time=0.75,
        spell_duration=0.80,
        phases=(
            VFXPhase(
                prefix="ward",
                placement="target_each",
                start_time=0.15,
                duration=1.15,
                frame_count=8,
                offset=(0.0, -76.0),
                scale=1.10,
            ),
        ),
    ),
    "petal_hex": SkillVFXConfig(
        effect_id="petal_hex",
        caster_anim="spell",
        total_duration=1.50,
        impact_time=0.75,
        spell_duration=0.80,
        phases=(
            VFXPhase(
                prefix="hex",
                placement="target_each",
                start_time=0.15,
                duration=1.15,
                frame_count=8,
                offset=(0.0, -64.0),
                scale=1.10,
            ),
        ),
    ),
    # Melissa (Weave Scholar)
    "flame_lance": SkillVFXConfig(
        effect_id="flame_lance",
        caster_anim="spell",
        total_duration=1.50,
        impact_time=0.95,
        spell_duration=0.80,
        phases=(
            VFXPhase(
                prefix="charge",
                placement="caster",
                start_time=0.0,
                duration=0.50,
                frame_count=8,
                offset=(-54.0, -102.0),
            ),
            VFXPhase(
                prefix="projectile",
                placement="projectile_to_target",
                start_time=0.50,
                duration=0.45,
                frame_count=8,
                offset=(-54.0, -102.0),
                arc_height=8.0,
            ),
            VFXPhase(
                prefix="impact",
                placement="target_each",
                start_time=0.95,
                duration=0.55,
                frame_count=8,
                offset=(0.0, -54.0),
                scale=1.10,
            ),
        ),
    ),
    "frost_shard": SkillVFXConfig(
        effect_id="frost_shard",
        caster_anim="spell",
        total_duration=1.50,
        impact_time=0.95,
        spell_duration=0.80,
        phases=(
            VFXPhase(
                prefix="charge",
                placement="caster",
                start_time=0.0,
                duration=0.50,
                frame_count=8,
                offset=(-54.0, -102.0),
            ),
            VFXPhase(
                prefix="projectile",
                placement="projectile_to_target",
                start_time=0.50,
                duration=0.45,
                frame_count=8,
                offset=(-54.0, -102.0),
                arc_height=18.0,
            ),
            VFXPhase(
                prefix="impact",
                placement="target_each",
                start_time=0.95,
                duration=0.55,
                frame_count=8,
                offset=(0.0, -54.0),
                scale=1.10,
            ),
        ),
    ),
    "arcane_ward": SkillVFXConfig(
        effect_id="arcane_ward",
        caster_anim="spell",
        total_duration=1.50,
        impact_time=0.65,
        spell_duration=0.80,
        phases=(
            VFXPhase(
                prefix="buff",
                placement="target_each",
                start_time=0.20,
                duration=1.15,
                frame_count=8,
                offset=(0.0, -64.0),
                scale=1.10,
            ),
        ),
    ),
    # Lyra (Botanist)
    "herbal_salve": SkillVFXConfig(
        effect_id="herbal_salve",
        caster_anim="spell",
        total_duration=1.50,
        impact_time=0.65,
        spell_duration=0.80,
        phases=(
            VFXPhase(
                prefix="buff",
                placement="target_each",
                start_time=0.15,
                duration=1.15,
                frame_count=8,
                offset=(0.0, -64.0),
                scale=1.10,
            ),
        ),
    ),
    "briar_thorn": SkillVFXConfig(
        effect_id="briar_thorn",
        caster_anim="spell",
        total_duration=1.50,
        impact_time=0.65,
        spell_duration=0.80,
        phases=(
            VFXPhase(
                prefix="impact",
                placement="target_each",
                start_time=0.20,
                duration=1.10,
                frame_count=8,
                offset=(0.0, -56.0),
                scale=1.15,
            ),
        ),
    ),
    "regrowth": SkillVFXConfig(
        effect_id="regrowth",
        caster_anim="spell",
        total_duration=1.50,
        impact_time=0.65,
        spell_duration=0.80,
        phases=(
            VFXPhase(
                prefix="buff",
                placement="target_each",
                start_time=0.15,
                duration=1.15,
                frame_count=8,
                offset=(0.0, -64.0),
                scale=1.10,
            ),
        ),
    ),
    "soothing_bloom": SkillVFXConfig(
        effect_id="soothing_bloom",
        caster_anim="spell",
        total_duration=1.50,
        impact_time=0.65,
        spell_duration=0.80,
        phases=(
            VFXPhase(
                prefix="buff",
                placement="target_each",
                start_time=0.15,
                duration=1.20,
                frame_count=8,
                offset=(0.0, -64.0),
                scale=1.15,
            ),
        ),
    ),
    "thornguard": SkillVFXConfig(
        effect_id="thornguard",
        caster_anim="spell",
        total_duration=1.50,
        impact_time=0.65,
        spell_duration=0.80,
        phases=(
            VFXPhase(
                prefix="buff",
                placement="target_each",
                start_time=0.15,
                duration=1.20,
                frame_count=8,
                offset=(0.0, -64.0),
                scale=1.15,
            ),
        ),
    ),
    "wrath_of_the_grove": SkillVFXConfig(
        effect_id="wrath_of_the_grove",
        caster_anim="spell",
        total_duration=1.50,
        impact_time=0.75,
        spell_duration=0.80,
        phases=(
            VFXPhase(
                prefix="charge",
                placement="caster",
                start_time=0.0,
                duration=0.45,
                frame_count=8,
                offset=(-54.0, -102.0),
            ),
            VFXPhase(
                prefix="impact",
                placement="target_group_center",
                start_time=0.35,
                duration=1.15,
                frame_count=8,
                offset=(0.0, -76.0),
                scale=1.35,
            ),
        ),
    ),
    "blizzard_surge": SkillVFXConfig(
        effect_id="blizzard_surge",
        caster_anim="spell",
        total_duration=1.50,
        impact_time=0.70,
        spell_duration=0.80,
        phases=(
            VFXPhase(
                prefix="charge",
                placement="caster",
                start_time=0.0,
                duration=0.45,
                frame_count=8,
                offset=(-54.0, -102.0),
            ),
            VFXPhase(
                prefix="impact",
                placement="target_group_center",
                start_time=0.35,
                duration=1.10,
                frame_count=8,
                offset=(0.0, -72.0),
                scale=1.85,
            ),
        ),
    ),
    "pyroclasm": SkillVFXConfig(
        effect_id="pyroclasm",
        caster_anim="spell",
        total_duration=1.50,
        impact_time=0.70,
        spell_duration=0.80,
        phases=(
            VFXPhase(
                prefix="charge",
                placement="caster",
                start_time=0.0,
                duration=0.50,
                frame_count=8,
                offset=(-54.0, -102.0),
            ),
            VFXPhase(
                prefix="impact",
                placement="target_each",
                start_time=0.40,
                duration=1.05,
                frame_count=8,
                offset=(0.0, -64.0),
                scale=1.15,
            ),
        ),
    ),
    "supernova": SkillVFXConfig(
        effect_id="supernova",
        caster_anim="spell",
        total_duration=1.50,
        impact_time=0.75,
        spell_duration=0.80,
        phases=(
            VFXPhase(
                prefix="charge",
                placement="caster",
                start_time=0.0,
                duration=0.50,
                frame_count=8,
                offset=(-54.0, -102.0),
            ),
            VFXPhase(
                prefix="impact",
                placement="target_group_center",
                start_time=0.40,
                duration=1.10,
                frame_count=8,
                offset=(0.0, -80.0),
                scale=1.20,
            ),
        ),
    ),
}


def get_skill_vfx_config(ability_id: str | None) -> SkillVFXConfig | None:
    """Return the declarative VFX configuration for an ability, if registered."""
    if not ability_id:
        return None
    return SKILL_VFX_REGISTRY.get(ability_id)
