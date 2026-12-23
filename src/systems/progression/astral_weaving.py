"""Pure-domain Astral Weaving (1-to-1 exclusive bonds & skill fusion) and Astral Resonance rules."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Final

from src.data.abilities import ABILITY_REGISTRY
from src.entities.ability_models import AbilityDefinition, AbilityElement, TargetScope

if TYPE_CHECKING:
    from src.core.session import GameSession
    from src.entities.character import Character
    from src.entities.party import Party
    from src.systems.progression.skill_tree import CharacterSkillTree

FUSION_SP_COST: Final[int] = 5
SINGLE_TO_AOE_POWER_MULT: Final[float] = 0.80
AOE_TO_SINGLE_POWER_MULT: Final[float] = 1.20
SUPPORT_SINGLE_TO_AOE_MULT: Final[float] = 0.75
SUPPORT_AOE_TO_SINGLE_MULT: Final[float] = 1.25
CROSS_ROLE_HEAL_MULT: Final[float] = 0.50
FUSED_MP_COST_MULT: Final[float] = 1.25

ASTRAL_RESONANCE_MAX: Final[int] = 100
ASTRAL_RESONANCE_THRESHOLD: Final[int] = 60
ASTRAL_RESONANCE_GAIN: Final[int] = 8
ASTRAL_RESONANCE_DRAIN: Final[int] = 4
ASTRAL_VOID_RESONANT_MULT: Final[float] = 1.5
ASTRAL_VOID_MAX_STACKED_MULT: Final[float] = 2.0

_SUPPORT_SCOPES = (TargetScope.SINGLE_ALLY, TargetScope.ALL_ALLIES, TargetScope.SELF)
_AOE_SCOPES = (TargetScope.ALL_ENEMIES, TargetScope.ALL_ALLIES)


@dataclass
class FusedAbilityRecord:
    """Persistent record attached to a character's base ability slot."""

    base_ability_id: str
    donor_ability_id: str
    partner_id: str
    fused_id: str
    use_fused: bool = True

    def to_dict(self) -> dict[str, Any]:
        return {
            "base_ability_id": self.base_ability_id,
            "donor_ability_id": self.donor_ability_id,
            "partner_id": self.partner_id,
            "fused_id": self.fused_id,
            "use_fused": bool(self.use_fused),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> FusedAbilityRecord:
        return cls(
            base_ability_id=str(data["base_ability_id"]),
            donor_ability_id=str(data["donor_ability_id"]),
            partner_id=str(data["partner_id"]),
            fused_id=str(data["fused_id"]),
            use_fused=bool(data.get("use_fused", True)),
        )


@dataclass(frozen=True)
class AstralWeavingResult:
    """Result returned by AstralWeavingService bond/fusion operations."""

    success: bool
    message: str
    ability: AbilityDefinition | None = None
    bond_dialogue_id: str | None = None


def is_support_ability(ability: AbilityDefinition) -> bool:
    """Return True if ability targets allies/self or heals."""
    return ability.element == AbilityElement.HEAL or ability.scope in _SUPPORT_SCOPES


def is_astrally_resonant(char: Character) -> bool:
    """Return True when character's persistent Astral Resonance >= threshold (60)."""
    return char.astral_resonance >= ASTRAL_RESONANCE_THRESHOLD


def party_has_astral_resonance(party: Party) -> bool:
    """Return True if at least one active party member is Astrally Resonant."""
    return any(is_astrally_resonant(m) for m in party.active_members)


def _compose_fused_name(base_name: str, donor_name: str) -> str:
    base_parts = base_name.strip().split()
    donor_parts = donor_name.strip().split()
    prefix = base_parts[0] if base_parts else base_name
    suffix = donor_parts[-1] if donor_parts else donor_name
    if prefix.lower() == suffix.lower():
        return f"{base_name} {suffix}"
    return f"{prefix} {suffix}"


def _scale_power(power: int, base_scope: TargetScope, new_scope: TargetScope, is_support: bool) -> int:
    if power <= 0:
        return 0
    base_aoe = base_scope in _AOE_SCOPES
    new_aoe = new_scope in _AOE_SCOPES
    if not base_aoe and new_aoe:
        mult = SUPPORT_SINGLE_TO_AOE_MULT if is_support else SINGLE_TO_AOE_POWER_MULT
    elif base_aoe and not new_aoe:
        mult = SUPPORT_AOE_TO_SINGLE_MULT if is_support else AOE_TO_SINGLE_POWER_MULT
    else:
        mult = 1.0
    return max(1, int(round(power * mult)))


def synthesize_fused_ability(
    base: AbilityDefinition,
    donor: AbilityDefinition,
    fused_id: str | None = None,
) -> AbilityDefinition:
    """Synthesize a balanced fused AbilityDefinition using Opción A free-fusion rules."""
    resolved_id = fused_id or f"fused__{base.id}__{donor.id}"
    fused_name = _compose_fused_name(base.name, donor.name)
    mp_cost = max(1, int(round(max(base.mp_cost, donor.mp_cost) * FUSED_MP_COST_MULT)))

    base_sup = is_support_ability(base)
    donor_sup = is_support_ability(donor)

    if not base_sup and not donor_sup:
        # Rule 1: Attack + Attack
        new_scope = donor.scope
        new_power = _scale_power(base.power, base.scope, new_scope, is_support=False)
        status_inflict = donor.status_inflict or base.status_inflict
        status_chance = donor.status_chance if donor.status_inflict else base.status_chance
        extras: list[tuple[str, float]] = list(base.extra_statuses)
        if base.status_inflict and donor.status_inflict and base.status_inflict != donor.status_inflict:
            extras.append((base.status_inflict, base.status_chance))
        return AbilityDefinition(
            id=resolved_id,
            name=fused_name,
            description=f"Fused ({base.name} + {donor.name}): {base.element.name.title()} weave.",
            mp_cost=mp_cost,
            scope=new_scope,
            element=base.element,
            power=new_power,
            accuracy=min(base.accuracy, donor.accuracy),
            status_inflict=status_inflict,
            status_chance=status_chance,
            extra_statuses=tuple(extras),
            crit_bonus=max(base.crit_bonus, donor.crit_bonus),
            bonus_vs_status=max(base.bonus_vs_status, donor.bonus_vs_status),
            is_fused=True,
            base_ability_id=base.id,
            donor_ability_id=donor.id,
        )

    if base_sup and donor_sup:
        # Rule 2: Support + Support
        new_scope = donor.scope
        new_power = _scale_power(base.power, base.scope, new_scope, is_support=True)
        extras_sup: list[tuple[str, float]] = list(base.extra_statuses)
        if donor.status_inflict and donor.status_inflict != base.status_inflict:
            extras_sup.append((donor.status_inflict, donor.status_chance))
        for st_name, chance in donor.extra_statuses:
            if st_name != base.status_inflict and all(k != st_name for k, _ in extras_sup):
                extras_sup.append((st_name, chance))
        return AbilityDefinition(
            id=resolved_id,
            name=fused_name,
            description=f"Fused ({base.name} + {donor.name}): Shared restorative weave.",
            mp_cost=mp_cost,
            scope=new_scope,
            element=base.element,
            power=new_power,
            status_inflict=base.status_inflict or donor.status_inflict,
            status_chance=base.status_chance if base.status_inflict else donor.status_chance,
            extra_statuses=tuple(extras_sup),
            cleanse_status=base.cleanse_status or donor.cleanse_status,
            is_fused=True,
            base_ability_id=base.id,
            donor_ability_id=donor.id,
        )

    if not base_sup and donor_sup:
        # Rule 3a: Attack Base + Support Donor -> keeps offense, adds self heal/buff
        self_heal = int(round(donor.power * CROSS_ROLE_HEAL_MULT)) if donor.element == AbilityElement.HEAL else 0
        return AbilityDefinition(
            id=resolved_id,
            name=fused_name,
            description=f"Fused ({base.name} + {donor.name}): Strike with protective resonance.",
            mp_cost=mp_cost,
            scope=base.scope,
            element=base.element,
            power=base.power,
            accuracy=base.accuracy,
            status_inflict=base.status_inflict,
            status_chance=base.status_chance,
            extra_statuses=base.extra_statuses,
            crit_bonus=base.crit_bonus,
            bonus_vs_status=base.bonus_vs_status,
            self_heal_power=self_heal,
            self_status_inflict=donor.status_inflict,
            self_status_chance=donor.status_chance,
            is_fused=True,
            base_ability_id=base.id,
            donor_ability_id=donor.id,
        )

    # Rule 3b: Support Base + Attack Donor -> keeps support, adds offensive aura/retaliation
    extras_cross: list[tuple[str, float]] = list(base.extra_statuses)
    if all(k != "THORNS" for k, _ in extras_cross) and base.status_inflict != "THORNS":
        extras_cross.append(("THORNS", 1.0))
    if not donor.status_inflict and all(k != "ATTACK_UP" for k, _ in extras_cross) and base.status_inflict != "ATTACK_UP":
        extras_cross.append(("ATTACK_UP", 1.0))
    return AbilityDefinition(
        id=resolved_id,
        name=fused_name,
        description=f"Fused ({base.name} + {donor.name}): Support imbued with retaliation.",
        mp_cost=mp_cost,
        scope=base.scope,
        element=base.element,
        power=base.power,
        status_inflict=base.status_inflict,
        status_chance=base.status_chance,
        extra_statuses=tuple(extras_cross),
        cleanse_status=base.cleanse_status,
        is_fused=True,
        base_ability_id=base.id,
        donor_ability_id=donor.id,
    )


def resolve_ability_for_character(
    char: Character, slot_ability_id: str
) -> tuple[AbilityDefinition | None, bool, bool]:
    """Return (resolved_ability, is_fused_active, has_fusion_on_slot)."""
    if slot_ability_id in char.fused_abilities:
        rec = FusedAbilityRecord.from_dict(char.fused_abilities[slot_ability_id])
        base_ab = ABILITY_REGISTRY.get(rec.base_ability_id)
        donor_ab = ABILITY_REGISTRY.get(rec.donor_ability_id)
        if base_ab is not None and donor_ab is not None:
            if rec.use_fused:
                return synthesize_fused_ability(base_ab, donor_ab, fused_id=rec.fused_id), True, True
            return base_ab, False, True
    return ABILITY_REGISTRY.get(slot_ability_id), False, False


class AstralWeavingService:
    """Domain service managing exclusive 1-to-1 bonds, SP-cost fusion, and slot toggles."""

    @staticmethod
    def is_tree_complete(tree: CharacterSkillTree | None) -> bool:
        if tree is None or not tree.nodes:
            return False
        return set(tree.nodes.keys()).issubset(tree.unlocked_nodes)

    @staticmethod
    def get_partner_id(party: Party, char_id: str) -> str | None:
        return party.astral_bonds.get(char_id)

    @staticmethod
    def get_eligible_abilities(char: Character) -> list[str]:
        return [ab_id for ab_id in char.learned_abilities if ab_id != "basic_attack" and ab_id in ABILITY_REGISTRY]

    @staticmethod
    def _find_character(party: Party, char_id: str) -> Character | None:
        for member in party.active_members + party.reserve_members:
            if member.id == char_id:
                return member
        return None

    @classmethod
    def can_seal_bond(cls, session: GameSession, char_a_id: str, char_b_id: str) -> tuple[bool, str]:
        if char_a_id == char_b_id:
            return False, "A character cannot bond with themselves."
        char_a = cls._find_character(session.party, char_a_id)
        char_b = cls._find_character(session.party, char_b_id)
        if char_a is None or char_b is None:
            return False, "Both characters must be in the party."
        if char_a_id in session.party.astral_bonds:
            return False, f"{char_a.name} already has an exclusive Astral bond."
        if char_b_id in session.party.astral_bonds:
            return False, f"{char_b.name} already has an exclusive Astral bond."
        if not cls.is_tree_complete(session.skill_trees.get(char_a_id)):
            return False, f"{char_a.name} must complete their base skill tree first."
        if not cls.is_tree_complete(session.skill_trees.get(char_b_id)):
            return False, f"{char_b.name} must complete their base skill tree first."
        return True, "Ready to seal exclusive Astral bond."

    @classmethod
    def seal_bond(cls, session: GameSession, char_a_id: str, char_b_id: str) -> AstralWeavingResult:
        ok, msg = cls.can_seal_bond(session, char_a_id, char_b_id)
        if not ok:
            return AstralWeavingResult(False, msg)
        session.party.astral_bonds[char_a_id] = char_b_id
        session.party.astral_bonds[char_b_id] = char_a_id
        pair = sorted([char_a_id, char_b_id])
        if pair not in session.astral_bonds:
            session.astral_bonds.append(pair)
        char_a = cls._find_character(session.party, char_a_id)
        char_b = cls._find_character(session.party, char_b_id)
        name_a = char_a.name if char_a else char_a_id
        name_b = char_b.name if char_b else char_b_id
        from src.systems.achievements import AchievementManager

        AchievementManager.evaluate_session(session)
        return AstralWeavingResult(
            True,
            f"Astral Bond sealed between {name_a} and {name_b}!",
            bond_dialogue_id=f"astral_bond_{pair[0]}_{pair[1]}",
        )

    @classmethod
    def can_forge_fusion(
        cls,
        session: GameSession,
        char_id: str,
        base_ability_id: str,
        donor_ability_id: str,
    ) -> tuple[bool, str]:
        char = cls._find_character(session.party, char_id)
        if char is None:
            return False, "Character not found."
        partner_id = cls.get_partner_id(session.party, char_id)
        if partner_id is None:
            return False, f"{char.name} has no Astral Weaving bond yet."
        partner = cls._find_character(session.party, partner_id)
        if partner is None:
            return False, "Bonded partner not found."
        if base_ability_id == "basic_attack" or donor_ability_id == "basic_attack":
            return False, "Basic attacks cannot be fused."
        if base_ability_id not in char.learned_abilities or base_ability_id not in ABILITY_REGISTRY:
            return False, "Base ability is not eligible."
        if donor_ability_id not in partner.learned_abilities or donor_ability_id not in ABILITY_REGISTRY:
            return False, "Donor ability is not learned by bonded partner."
        if base_ability_id in char.fused_abilities:
            return False, "This ability slot already holds a fusion."
        if char.skill_points < FUSION_SP_COST:
            return False, f"Requires {FUSION_SP_COST} SP (have {char.skill_points})."
        return True, "Ready to weave fused ability."

    @classmethod
    def forge_fusion(
        cls,
        session: GameSession,
        char_id: str,
        base_ability_id: str,
        donor_ability_id: str,
    ) -> AstralWeavingResult:
        ok, msg = cls.can_forge_fusion(session, char_id, base_ability_id, donor_ability_id)
        if not ok:
            return AstralWeavingResult(False, msg)
        char = cls._find_character(session.party, char_id)
        assert char is not None
        partner_id = session.party.astral_bonds[char_id]
        base_ab = ABILITY_REGISTRY[base_ability_id]
        donor_ab = ABILITY_REGISTRY[donor_ability_id]
        fused = synthesize_fused_ability(base_ab, donor_ab)

        char.skill_points -= FUSION_SP_COST
        rec = FusedAbilityRecord(
            base_ability_id=base_ability_id,
            donor_ability_id=donor_ability_id,
            partner_id=partner_id,
            fused_id=fused.id,
            use_fused=True,
        )
        char.fused_abilities[base_ability_id] = rec.to_dict()
        from src.systems.achievements import AchievementManager

        AchievementManager.evaluate_session(session)
        return AstralWeavingResult(True, f"Forged {fused.name}!", ability=fused)

    @staticmethod
    def toggle_fused_ability(char: Character, base_ability_id: str) -> bool:
        """Toggle between normal and fused mode for a fused ability slot."""
        raw = char.fused_abilities.get(base_ability_id)
        if not isinstance(raw, dict):
            return False
        new_state = not bool(raw.get("use_fused", True))
        raw["use_fused"] = new_state
        return new_state
