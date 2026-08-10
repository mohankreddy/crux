"""Plan IR and commit frontier — CRUX §13–15, §30."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

from crux.core.effects import (
    ActorSpec,
    EffectRecord,
    Exposure,
    Money,
    Reversibility,
    exposure_add,
    exposure_scale,
    exposure_zero,
    rev_at_least,
    rev_max,
)

NodeId = str


@dataclass(slots=True)
class PlanNode:
    id: NodeId
    kind: str
    label: str | None = None
    # shared optional fields used by various node kinds
    projection: str | None = None
    as_name: str | None = None
    knowledge: Literal["fact", "belief", "pred"] | None = None
    expr: str | None = None
    operation: str | None = None
    args: dict[str, Any] = field(default_factory=dict)
    bind_as: str | None = None
    effect: EffectRecord | None = None
    decision: str | None = None
    reason: str | None = None
    on: str | None = None
    require_actor: ActorSpec | None = None
    target: str | None = None
    threshold: float | None = None
    else_gate_reason: str | None = None
    condition: str | None = None
    else_recovery: str | None = None
    item: str | None = None
    collection: str | None = None
    bound: int | None = None
    concurrency: int | None = None
    body: list[NodeId] = field(default_factory=list)
    timeout: str | None = None
    default_recovery: str | None = None
    event: str | None = None
    until: str | None = None
    message: str | None = None
    messages: list[str] = field(default_factory=list)
    protocol: str | None = None
    role: str | None = None
    payload: dict[str, Any] = field(default_factory=dict)
    terminal: Literal["complete", "abandon", "escalate"] | None = None
    to: str | None = None
    compensate_in_reverse: bool = False


@dataclass(slots=True)
class PlanGraph:
    id: str
    process_name: str
    version: str
    nodes: list[PlanNode] = field(default_factory=list)
    edges: list[tuple[NodeId, NodeId]] = field(default_factory=list)
    commit_block_node_ids: list[NodeId] = field(default_factory=list)
    budget_cost_hi: float | None = None
    budget_exposure: Money | None = None


@dataclass(slots=True)
class FrontierEdge:
    frm: NodeId
    to: NodeId
    reason: str


@dataclass(slots=True)
class FrontierResult:
    frontiers: list[FrontierEdge]
    effective_reversibility: dict[NodeId, Reversibility]
    leaking_nodes: list[dict[str, Any]]
    ok: bool
    diagnostics: list[str]


def _declared_rev(node: PlanNode) -> Reversibility:
    if node.kind in ("act", "ask", "send"):
        if node.effect:
            return node.effect.reversibility
        return "R3" if node.kind == "send" else "R0"
    return "R0"


def _descendants(graph: PlanGraph, start: NodeId) -> set[NodeId]:
    out: dict[NodeId, list[NodeId]] = {}
    for frm, to in graph.edges:
        out.setdefault(frm, []).append(to)
    seen: set[NodeId] = set()
    stack = list(out.get(start, []))
    while stack:
        n = stack.pop()
        if n in seen:
            continue
        seen.add(n)
        stack.extend(out.get(n, []))
    return seen


def _ancestors(graph: PlanGraph, start: NodeId) -> set[NodeId]:
    inbound: dict[NodeId, list[NodeId]] = {}
    for frm, to in graph.edges:
        inbound.setdefault(to, []).append(frm)
    seen: set[NodeId] = set()
    stack = list(inbound.get(start, []))
    while stack:
        n = stack.pop()
        if n in seen:
            continue
        seen.add(n)
        stack.extend(inbound.get(n, []))
    return seen


def compute_effective_reversibility(graph: PlanGraph) -> dict[NodeId, Reversibility]:
    result: dict[NodeId, Reversibility] = {}
    by_id = {n.id: n for n in graph.nodes}
    for node in graph.nodes:
        r = _declared_rev(node)
        degraded = False
        for d in _descendants(graph, node.id):
            dn = by_id.get(d)
            if dn and rev_at_least(_declared_rev(dn), "R2"):
                degraded = True
                break
        result[node.id] = rev_max("R2", r) if degraded else r
    return result


def compute_frontier(graph: PlanGraph) -> FrontierResult:
    effective = compute_effective_reversibility(graph)
    commit_set = set(graph.commit_block_node_ids)
    diagnostics: list[str] = []
    leaking: list[dict[str, Any]] = []

    for node in graph.nodes:
        r = _declared_rev(node)
        if rev_at_least(r, "R2") and node.id not in commit_set:
            leaking.append({"id": node.id, "reversibility": r, "in_commit": False})
            diagnostics.append(
                f"Frontier leak: node '{node.id}' ({node.label or node.kind}) "
                f"is {r} but outside commit block"
            )

    frontiers: list[FrontierEdge] = []
    by_id = {n.id: n for n in graph.nodes}
    for frm, to in graph.edges:
        dest = by_id.get(to)
        if not dest:
            continue
        r = _declared_rev(dest)
        if not rev_at_least(r, "R2"):
            continue
        earliest = True
        for a in _ancestors(graph, to):
            an = by_id.get(a)
            if an and rev_at_least(_declared_rev(an), "R2"):
                earliest = False
                break
        if earliest:
            frontiers.append(FrontierEdge(frm, to, f"enter {r} region at {to}"))

    has_irreversible = any(rev_at_least(_declared_rev(n), "R2") for n in graph.nodes)
    if commit_set and has_irreversible:
        commit_has = any(
            (n := by_id.get(i)) is not None and rev_at_least(_declared_rev(n), "R2")
            for i in commit_set
        )
        if not commit_has:
            diagnostics.append(
                "Declared commit block does not match computed frontier: "
                "R2+ effects exist but none are inside commit"
            )

    return FrontierResult(
        frontiers=frontiers,
        effective_reversibility=effective,
        leaking_nodes=leaking,
        ok=len(leaking) == 0 and len(diagnostics) == 0,
        diagnostics=diagnostics,
    )


def aggregate_post_frontier_exposure(graph: PlanGraph) -> Exposure:
    total = exposure_zero()
    commit_set = set(graph.commit_block_node_ids)
    by_id = {n.id: n for n in graph.nodes}
    for node in graph.nodes:
        if node.id not in commit_set:
            continue
        if node.kind in ("act", "ask") and node.effect:
            total = exposure_add(total, node.effect.exposure)
        if node.kind == "over" and node.bound:
            body = exposure_zero()
            for bid in node.body:
                bn = by_id.get(bid)
                if bn and bn.kind in ("act", "ask") and bn.effect:
                    body = exposure_add(body, bn.effect.exposure)
            total = exposure_add(total, exposure_scale(body, node.bound))
    return total


def check_bounded_overs(graph: PlanGraph) -> list[str]:
    errors: list[str] = []
    for node in graph.nodes:
        if node.kind != "over":
            continue
        if node.bound is None or node.bound <= 0:
            errors.append(f"Unbounded fan-out at '{node.id}': over requires a static bound")
        elif node.bound == float("inf"):  # type: ignore[comparison-overlap]
            errors.append(
                f"bound unlimited at '{node.id}' requires elevated authority ceremony"
            )
    return errors
