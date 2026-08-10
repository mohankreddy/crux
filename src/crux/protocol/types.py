"""Handshake protocols — CRUX §26."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal


@dataclass(slots=True)
class MessageDecl:
    name: str
    fields: list[str] = field(default_factory=list)


@dataclass(slots=True)
class Transition:
    frm: str
    to: str
    messages: list[MessageDecl]


@dataclass(slots=True)
class Protocol:
    name: str
    version: str
    roles: list[str]
    transitions: list[Transition]
    commit_point: str
    expiry: dict[str, str] | None = None
    joint_outcome: dict[str, str] | None = None


@dataclass(slots=True)
class ProjectionStep:
    kind: Literal["send", "recv", "internal"]
    message: str | None = None
    messages: list[str] = field(default_factory=list)
    to: str | None = None
    frm: str | None = None
    alternatives: list[str] | None = None
    label: str | None = None


@dataclass(slots=True)
class EndpointProjection:
    protocol: str
    version: str
    role: str
    steps: list[ProjectionStep]
    commit_point: str


@dataclass(slots=True)
class CompatibilityResult:
    ok: bool
    diagnostics: list[str]
    deadlock_states: list[str]


def project_endpoint(protocol: Protocol, role: str) -> EndpointProjection:
    if role not in protocol.roles:
        raise ValueError(f"Role '{role}' not in protocol {protocol.name}")
    steps: list[ProjectionStep] = []
    for t in protocol.transitions:
        if t.frm == role:
            names = [m.name for m in t.messages]
            steps.append(
                ProjectionStep(
                    kind="send",
                    message=names[0],
                    to=t.to,
                    alternatives=names if len(names) > 1 else None,
                )
            )
        elif t.to == role:
            steps.append(
                ProjectionStep(
                    kind="recv",
                    messages=[m.name for m in t.messages],
                    frm=t.frm,
                )
            )
    return EndpointProjection(
        protocol=protocol.name,
        version=protocol.version,
        role=role,
        steps=steps,
        commit_point=protocol.commit_point,
    )


def check_compatibility(a: EndpointProjection, b: EndpointProjection) -> CompatibilityResult:
    diagnostics: list[str] = []
    deadlock_states: list[str] = []

    if a.protocol != b.protocol or a.version != b.version:
        diagnostics.append(
            f"Protocol mismatch: {a.protocol}@{a.version} vs {b.protocol}@{b.version}"
        )
    if a.role == b.role:
        diagnostics.append(f"Both endpoints claim role '{a.role}'")
    if a.commit_point != b.commit_point:
        diagnostics.append(f"Commit point mismatch: {a.commit_point} vs {b.commit_point}")

    i = j = steps = 0
    max_steps = len(a.steps) + len(b.steps) + 2
    while i < len(a.steps) or j < len(b.steps):
        steps += 1
        if steps > max_steps:
            deadlock_states.append(f"spin:{i},{j}")
            diagnostics.append("Protocol progress check exceeded bound — possible deadlock")
            break
        sa = a.steps[i] if i < len(a.steps) else None
        sb = b.steps[j] if j < len(b.steps) else None
        if sa is None and sb is None:
            break
        if sa and sa.kind == "internal":
            i += 1
            continue
        if sb and sb.kind == "internal":
            j += 1
            continue
        if sa and sb and sa.kind == "send" and sb.kind == "recv":
            alts = sa.alternatives or ([sa.message] if sa.message else [])
            if not any(m in sb.messages for m in alts):
                diagnostics.append(
                    f"Incompatible: {a.role} may send [{'|'.join(alts)}] "
                    f"but {b.role} expects [{'|'.join(sb.messages)}]"
                )
            i += 1
            j += 1
            continue
        if sa and sb and sb.kind == "send" and sa.kind == "recv":
            alts = sb.alternatives or ([sb.message] if sb.message else [])
            if not any(m in sa.messages for m in alts):
                diagnostics.append(
                    f"Incompatible: {b.role} may send [{'|'.join(alts)}] "
                    f"but {a.role} expects [{'|'.join(sa.messages)}]"
                )
            i += 1
            j += 1
            continue
        if sa and sb:
            deadlock_states.append(f"{a.role}:{sa.kind}@{i} || {b.role}:{sb.kind}@{j}")
            diagnostics.append(
                f"Deadlock: {a.role} at {sa.kind} while {b.role} at {sb.kind}"
            )
            break
        if sa and not sb:
            diagnostics.append(f"Unmatched step for {a.role}: {sa.kind}")
            break
        if sb and not sa:
            diagnostics.append(f"Unmatched step for {b.role}: {sb.kind}")
            break

    return CompatibilityResult(
        ok=len(diagnostics) == 0,
        diagnostics=diagnostics,
        deadlock_states=deadlock_states,
    )


def rfq_protocol() -> Protocol:
    return Protocol(
        name="rfq",
        version="v1",
        roles=["buyer", "supplier"],
        transitions=[
            Transition("buyer", "supplier", [MessageDecl("Rfq", ["item", "qty", "need_by"])]),
            Transition(
                "supplier",
                "buyer",
                [
                    MessageDecl("Quote", ["price", "lead_time", "valid_until"]),
                    MessageDecl("Decline", ["reason"]),
                ],
            ),
            Transition(
                "buyer",
                "supplier",
                [MessageDecl("Accept", ["ref"]), MessageDecl("Withdraw", [])],
            ),
            Transition(
                "supplier",
                "buyer",
                [
                    MessageDecl("Confirm", ["ref", "promise_date"]),
                    MessageDecl("Reject", ["reason"]),
                ],
            ),
        ],
        commit_point="Accept",
        expiry={"message": "Quote", "field": "valid_until", "then": "Withdraw"},
        joint_outcome={"at": "Confirm", "description": "bilateral supply commitment"},
    )
