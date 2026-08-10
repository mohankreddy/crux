"""Graded knowledge — Fact / Belief / Pred / Precedent."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Generic, Literal, TypeVar

from crux.core.effects import Taint

T = TypeVar("T")


@dataclass(slots=True)
class Fact(Generic[T]):
    value: T
    source: str
    taint: Taint = "trusted"
    kind: Literal["fact"] = "fact"


@dataclass(slots=True)
class Belief(Generic[T]):
    value: T
    confidence: float
    model: str | None = None
    calibrated: bool = False
    taint: Taint = "derived"
    kind: Literal["belief"] = "belief"


@dataclass(slots=True)
class Pred(Generic[T]):
    distribution: list[T]
    quantiles: dict[str, float] | None = None
    horizon: str | None = None
    calibration_ref: str | None = None
    kind: Literal["pred"] = "pred"


@dataclass(slots=True)
class Precedent(Generic[T]):
    value: T
    cell: str
    observed_at: str
    kind: Literal["precedent"] = "precedent"


Knowledge = Fact[Any] | Belief[Any] | Pred[Any] | Precedent[Any]


def fact(value: T, source: str, taint: Taint = "trusted") -> Fact[T]:
    return Fact(value=value, source=source, taint=taint)


def belief(
    value: T,
    confidence: float,
    *,
    model: str | None = None,
    calibrated: bool = False,
    taint: Taint = "derived",
) -> Belief[T]:
    return Belief(
        value=value,
        confidence=confidence,
        model=model,
        calibrated=calibrated,
        taint=taint,
    )


class BeliefContainmentError(TypeError):
    pass


def assert_belief(
    b: Belief[T], threshold: float
) -> tuple[Literal[True], Fact[T]] | tuple[Literal[False], str]:
    if not b.calibrated:
        return False, f"uncalibrated belief from model {b.model or 'unknown'}"
    if b.confidence < threshold:
        return False, f"confidence {b.confidence} < {threshold}"
    return True, fact(b.value, f"asserted:{b.model or 'belief'}", b.taint)


def require_fact(k: Knowledge, context: str) -> Fact[Any]:
    if not isinstance(k, Fact) or k.kind != "fact":
        kind = getattr(k, "kind", type(k).__name__)
        raise BeliefContainmentError(
            f"{context}: expected Fact, got {kind}. "
            "Beliefs cannot become ledger facts by assignment."
        )
    return k
