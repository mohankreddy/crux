"""Effect system — CRUX §11–18."""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Literal

Reversibility = Literal["R0", "R1", "R2", "R3"]
EffectKind = Literal["read", "write", "emit", "infer", "derive"]
Externality = Literal[
    "internal", "counterparty_visible", "financially_binding", "regulator_visible"
]
Taint = Literal["trusted", "derived", "untrusted"]

REVERSIBILITY_ORDER: dict[Reversibility, int] = {"R0": 0, "R1": 1, "R2": 2, "R3": 3}
TAINT_ORDER: dict[Taint, int] = {"trusted": 0, "derived": 1, "untrusted": 2}


def rev_max(a: Reversibility, b: Reversibility) -> Reversibility:
    return a if REVERSIBILITY_ORDER[a] >= REVERSIBILITY_ORDER[b] else b


def rev_at_least(a: Reversibility, threshold: Reversibility) -> bool:
    return REVERSIBILITY_ORDER[a] >= REVERSIBILITY_ORDER[threshold]


def taint_join(a: Taint, b: Taint) -> Taint:
    return a if TAINT_ORDER[a] >= TAINT_ORDER[b] else b


@dataclass(frozen=True, slots=True)
class Money:
    amount: float
    currency: str = "usd"


def money(amount: float, currency: str = "usd") -> Money:
    return Money(amount=amount, currency=currency)


def money_zero(currency: str = "usd") -> Money:
    return Money(0.0, currency)


def money_add(a: Money, b: Money) -> Money:
    if a.currency != b.currency:
        raise ValueError(
            f"Mixed-currency arithmetic without a dated rate: {a.currency} vs {b.currency}"
        )
    return Money(a.amount + b.amount, a.currency)


@dataclass(frozen=True, slots=True)
class Exposure:
    entities: int = 0
    value: Money = field(default_factory=money_zero)
    counterparties: int = 0


def exposure_zero(currency: str = "usd") -> Exposure:
    return Exposure(0, money_zero(currency), 0)


def exposure_add(a: Exposure, b: Exposure) -> Exposure:
    return Exposure(
        entities=a.entities + b.entities,
        value=money_add(a.value, b.value),
        counterparties=a.counterparties + b.counterparties,
    )


def exposure_scale(e: Exposure, k: int | float) -> Exposure:
    return Exposure(
        entities=int(e.entities * k),
        value=Money(e.value.amount * k, e.value.currency),
        counterparties=int(e.counterparties * k),
    )


@dataclass(frozen=True, slots=True)
class CostInterval:
    lo: float = 0.0
    hi: float = 0.0


def cost_add(a: CostInterval, b: CostInterval) -> CostInterval:
    return CostInterval(a.lo + b.lo, a.hi + b.hi)


ActorKind = Literal[
    "human", "owner", "requester", "role", "identity", "distinct_from", "co_sign"
]


@dataclass(frozen=True, slots=True)
class ActorSpec:
    kind: ActorKind
    name: str | None = None
    id: str | None = None
    of: ActorSpec | None = None
    n: int | None = None


@dataclass(frozen=True, slots=True)
class AuthorityRequirement:
    operation: str | None = None
    entity_class: str | None = None
    value_band: str | None = None
    counterparty_class: str | None = None
    actor: ActorSpec | None = None


@dataclass(slots=True)
class EffectRecord:
    kind: EffectKind
    reversibility: Reversibility
    exposure: Exposure
    taint: Taint = "trusted"
    authority: AuthorityRequirement = field(default_factory=AuthorityRequirement)
    cost: CostInterval = field(default_factory=CostInterval)
    undo_op: str | None = None
    externality: Externality | None = None
    detect_after: str | None = None


def pure_effect() -> EffectRecord:
    return EffectRecord(
        kind="read",
        reversibility="R0",
        exposure=exposure_zero(),
    )


def effect_join(a: EffectRecord, b: EffectRecord) -> EffectRecord:
    return EffectRecord(
        kind=a.kind,
        reversibility=rev_max(a.reversibility, b.reversibility),
        undo_op=a.undo_op or b.undo_op,
        exposure=exposure_add(a.exposure, b.exposure),
        taint=taint_join(a.taint, b.taint),
        authority=a.authority,
        cost=cost_add(a.cost, b.cost),
        externality=a.externality or b.externality,
        detect_after=a.detect_after or b.detect_after,
    )
