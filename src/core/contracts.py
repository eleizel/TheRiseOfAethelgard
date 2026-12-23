"""Shared domain protocols and typed data contracts across services and UI."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import asdict, dataclass, field
from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class CombatantProtocol(Protocol):
    """Structural contract for any actor participating in combat (Character or Enemy)."""

    id: str
    name: str
    current_hp: int
    statuses: list[Any]

    @property
    def is_alive(self) -> bool: ...

    def take_damage(self, amount: int) -> int: ...

    def heal(self, amount: int) -> int: ...


@runtime_checkable
class SerializableProtocol(Protocol):
    """Structural contract for domain models serializable to save payloads."""

    def to_dict(self) -> dict[str, Any]: ...


@runtime_checkable
class ViewProtocol(Protocol):
    """Structural contract for frontend screen views."""

    def on_enter(self) -> None: ...

    def on_exit(self) -> None: ...

    def handle_event(self, event: Any) -> None: ...

    def update(self, dt: float) -> None: ...

    def draw(self, surface: Any) -> None: ...


@dataclass
class VictoryRewards:
    """Typed combat victory reward summary with dict-like backward compatibility."""

    total_exp: int = 0
    exp_per_member: int = 0
    reserve_exp: int = 0
    reserve_level_ups: dict[str, list[int]] = field(default_factory=dict)
    total_gold: int = 0
    level_ups: dict[str, list[int]] = field(default_factory=dict)
    dropped_items: list[str] = field(default_factory=list)

    def __getitem__(self, key: str) -> Any:
        if hasattr(self, key):
            return getattr(self, key)
        raise KeyError(key)

    def get(self, key: str, default: Any = None) -> Any:
        return getattr(self, key, default)

    def __contains__(self, key: object) -> bool:
        return isinstance(key, str) and hasattr(self, key)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class EquipmentStatDeltas:
    """Typed stat comparison deltas for equipment preview with dict-like compatibility."""

    max_hp: int = 0
    max_mp: int = 0
    attack: int = 0
    defense: int = 0
    magic_attack: int = 0
    magic_defense: int = 0
    speed: int = 0
    crit_chance: float = 0.0

    def __getitem__(self, key: str) -> Any:
        if hasattr(self, key):
            return getattr(self, key)
        raise KeyError(key)

    def get(self, key: str, default: Any = 0) -> Any:
        return getattr(self, key, default)


@dataclass(frozen=True)
class TrackedQuestSummary:
    """Typed tracked quest summary supporting tuple unpacking (defn, prog, step)."""

    definition: Any
    progress: Any
    step: Any
    step_label: str = ""

    @property
    def title(self) -> str:
        return str(getattr(self.definition, "title", ""))

    @property
    def is_main(self) -> bool:
        cat = getattr(self.definition, "category", None)
        return getattr(cat, "name", "") == "MAIN"

    def __iter__(self) -> Iterator[Any]:
        yield self.definition
        yield self.progress
        yield self.step


@dataclass(frozen=True)
class ShopTransactionResult:
    """Typed result for shop buy/sell operations supporting (success, message) unpacking."""

    success: bool
    message: str
    item_id: str = ""
    quantity: int = 0
    gold_delta: int = 0

    def __iter__(self) -> Iterator[Any]:
        yield self.success
        yield self.message


@dataclass(frozen=True)
class SellJunkResult:
    """Typed result for bulk-selling junk materials supporting (units, gold) unpacking."""

    units_sold: int
    gold_earned: int

    def __iter__(self) -> Iterator[int]:
        yield self.units_sold
        yield self.gold_earned
