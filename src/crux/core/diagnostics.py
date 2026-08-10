"""Compiler diagnostic codes."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Severity = Literal["error", "warning", "info"]


@dataclass(slots=True)
class Diagnostic:
    code: str
    severity: Severity
    message: str
    node_id: str | None = None
    hint: str | None = None


def err(code: str, message: str, **extra: object) -> Diagnostic:
    return Diagnostic(code=code, severity="error", message=message, **extra)  # type: ignore[arg-type]


def warn(code: str, message: str, **extra: object) -> Diagnostic:
    return Diagnostic(code=code, severity="warning", message=message, **extra)  # type: ignore[arg-type]


class Codes:
    FRONTIER_LEAK = "E001"
    FRONTIER_MISMATCH = "E002"
    UNBOUNDED_OVER = "E003"
    MISSING_INVERSE = "E004"
    BELIEF_AS_FACT = "E005"
    UNCALIBRATED_ASSERT = "E006"
    MIXED_CURRENCY = "E007"
    BUDGET_EXCEEDED = "E008"
    PROTOCOL_DEADLOCK = "E009"
    PROTOCOL_INCOMPATIBLE = "E010"
    MISSING_HANDLER = "E011"
    MISSING_VALUE = "E012"
    EXPOSURE_CEILING = "E013"
    UNKNOWN_OPERATION = "E014"
    PARSE_ERROR = "E015"
    GATE_AUTO_INSERT = "E016"
    SELF_APPROVAL = "E017"
    TAINT_AUTHORITY = "E018"
    JOINT_OUTCOME_MISSING = "E019"
    STALE_QUOTE = "E020"
    COMPENSATION_FAILED = "E021"
    IDEMPOTENCY = "E022"
    OUT_OF_ORDER_MSG = "E023"
    ROLE_MISMATCH = "E024"
