"""Journaled durable runtime."""

from __future__ import annotations

import hashlib
import json
import secrets
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Literal

from crux.catalog import Catalog
from crux.core import Manifest, PlanGraph, PlanNode

RunStatus = Literal[
    "running",
    "gated",
    "waiting",
    "completed",
    "abandoned",
    "escalated",
    "failed",
    "unreconciled",
]

OpHandler = Callable[..., Any]
GateApprover = Callable[..., Any]


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _idem_key(run_id: str, node_id: str, input_data: Any) -> str:
    raw = json.dumps({"runId": run_id, "nodeId": node_id, "input": input_data}, sort_keys=True, default=str)
    return hashlib.sha256(raw.encode()).hexdigest()[:24]


@dataclass
class RunState:
    run_id: str
    status: RunStatus
    manifest: Manifest
    plan: PlanGraph
    journal: list[dict[str, Any]] = field(default_factory=list)
    bindings: dict[str, Any] = field(default_factory=dict)
    compensations: list[dict[str, Any]] = field(default_factory=list)
    cursor: str | None = None
    entity_versions: dict[str, int] = field(default_factory=dict)
    cost_spent: float = 0.0


class Runtime:
    def __init__(
        self,
        catalog: Catalog,
        handlers: dict[str, OpHandler] | None = None,
        gate_approver: GateApprover | None = None,
        budget_cost_hi: float | None = None,
    ) -> None:
        self.catalog = catalog
        self.handlers = handlers or {}
        self.gate_approver = gate_approver
        self.budget_cost_hi = budget_cost_hi
        self._runs: dict[str, RunState] = {}
        self._committed: set[str] = set()

    def get_run(self, run_id: str) -> RunState | None:
        return self._runs.get(run_id)

    def start(self, manifest: Manifest, bindings: dict[str, Any] | None = None) -> RunState:
        plan = manifest.plan
        assert isinstance(plan, PlanGraph)
        run_id = f"run_{int(time.time() * 1000)}_{secrets.token_hex(3)}"
        state = RunState(
            run_id=run_id,
            status="running",
            manifest=manifest,
            plan=plan,
            bindings=dict(bindings or {}),
        )
        self._runs[run_id] = state
        self._append(state, {"type": "run_started", "at": _now(), "runId": run_id, "manifestId": manifest.id})
        try:
            self._execute_graph(state)
        except Exception as e:
            if state.status in ("running", "gated"):
                self._fail(state, str(e))
        return state

    def decide_gate(
        self, run_id: str, decision: Literal["approve", "reject", "expire"], actor: str = "human"
    ) -> RunState:
        state = self._runs[run_id]
        if state.status != "gated":
            raise RuntimeError(f"Run {run_id} is not gated")
        gate_node = state.cursor
        if not gate_node:
            raise RuntimeError("No gate cursor")
        self._append(
            state,
            {
                "type": "gate_decided",
                "at": _now(),
                "nodeId": gate_node,
                "decision": decision,
                "actor": actor,
                "state": dict(state.bindings),
            },
        )
        if decision in ("reject", "expire"):
            state.status = "abandoned"
            self._append(state, {"type": "run_terminated", "at": _now(), "status": state.status, "reason": decision})
            return state
        state.status = "running"
        self._execute_graph(state, after_node=gate_node)
        return state

    def resume(self, run_id: str) -> RunState:
        state = self._runs[run_id]
        if state.status in ("completed", "abandoned", "unreconciled"):
            return state
        state.status = "running"
        self._execute_graph(state, after_node=state.cursor)
        return state

    def replay(self, run_id: str) -> dict[str, Any]:
        state = self._runs[run_id]
        effects = [
            e
            for e in state.journal
            if e["type"] in ("effect_committed", "nondeterminism_resolved")
        ]
        term = next((e for e in reversed(state.journal) if e["type"] == "run_terminated"), None)
        return {"status": term["status"] if term else state.status, "effects": effects}

    def _execute_graph(self, state: RunState, after_node: str | None = None) -> None:
        order = _topological(state.plan)
        start = 0
        if after_node and after_node in order:
            start = order.index(after_node) + 1
        by_id = {n.id: n for n in state.plan.nodes}
        for node_id in order[start:]:
            node = by_id[node_id]
            if any(e.get("type") == "effect_committed" and e.get("nodeId") == node_id for e in state.journal):
                continue
            state.cursor = node_id
            self._execute_node(state, node)
            if state.status != "running":
                return
        if state.status == "running":
            state.status = "completed"
            self._append(state, {"type": "run_terminated", "at": _now(), "status": "completed"})

    def _execute_node(self, state: RunState, node: PlanNode) -> None:
        self._append(state, {"type": "node_started", "at": _now(), "nodeId": node.id, "attempt": 1})
        if self.budget_cost_hi is not None and state.cost_spent > self.budget_cost_hi:
            state.status = "failed"
            self._append(
                state,
                {"type": "run_terminated", "at": _now(), "status": "failed", "reason": "budget exceeded"},
            )
            return

        if node.kind in ("pure", "read", "require", "decide"):
            return
        if node.kind == "assert":
            v = state.bindings.get(node.target or "")
            if isinstance(v, dict) and v.get("kind") == "belief":
                if not v.get("calibrated") or float(v.get("confidence", 0)) < float(node.threshold or 0):
                    self._open_gate(state, node.id, node.else_gate_reason or "assert failed")
            return
        if node.kind == "gate":
            self._open_gate(state, node.id, node.reason or "gate")
            return
        if node.kind in ("act", "ask"):
            key = _idem_key(state.run_id, node.id, node.args)
            if key in self._committed:
                return
            entity = str(node.args.get("entity", node.operation))
            state.entity_versions[entity] = state.entity_versions.get(entity, 0) + 1
            handler = self.handlers.get(node.operation or "")
            result: Any = {"ok": True}
            try:
                if handler:
                    result = handler(
                        node.operation,
                        {**node.args, **state.bindings},
                        {"runId": state.run_id, "nodeId": node.id, "idempotencyKey": key},
                    )
                    if isinstance(result, Awaitable):
                        raise TypeError("Async handlers not supported; use sync callables")
            except Exception as e:
                self._compensate(state, str(e))
                return
            self._committed.add(key)
            self._append(
                state,
                {
                    "type": "effect_committed",
                    "at": _now(),
                    "nodeId": node.id,
                    "operation": node.operation,
                    "idempotencyKey": key,
                    "result": result,
                },
            )
            if node.bind_as:
                state.bindings[node.bind_as] = result
            if node.effect and node.effect.undo_op:
                state.compensations.append(
                    {"nodeId": node.id, "operation": node.effect.undo_op, "args": dict(node.args)}
                )
            state.cost_spent += node.effect.cost.hi if node.effect else 0.01
            return
        if node.kind == "send":
            key = _idem_key(state.run_id, node.id, node.message)
            self._append(
                state,
                {
                    "type": "effect_committed",
                    "at": _now(),
                    "nodeId": node.id,
                    "operation": f"send:{node.message}",
                    "idempotencyKey": key,
                    "result": {"message": node.message},
                },
            )
            return
        if node.kind in ("wait", "recv"):
            self._append(
                state,
                {"type": "wait_armed", "at": _now(), "nodeId": node.id, "until": node.until or "deadline"},
            )
            self._append(state, {"type": "wait_fired", "at": _now(), "nodeId": node.id})
            return
        if node.kind == "terminal":
            mapping = {"complete": "completed", "abandon": "abandoned", "escalate": "escalated"}
            state.status = mapping.get(node.terminal or "complete", "completed")  # type: ignore[assignment]
            self._append(
                state,
                {"type": "run_terminated", "at": _now(), "status": state.status, "reason": node.reason},
            )
            return
        if node.kind == "over":
            by_id = {n.id: n for n in state.plan.nodes}
            for _ in range(node.bound or 0):
                for bid in node.body:
                    bn = by_id.get(bid)
                    if bn:
                        self._execute_node(state, bn)
                    if state.status != "running":
                        return

    def _open_gate(self, state: RunState, node_id: str, reason: str) -> None:
        deadline = datetime.fromtimestamp(time.time() + 72 * 3600, tz=timezone.utc).isoformat()
        self._append(
            state,
            {"type": "gate_opened", "at": _now(), "nodeId": node_id, "reason": reason, "deadline": deadline},
        )
        state.status = "gated"
        state.cursor = node_id
        if self.gate_approver:
            decision = self.gate_approver({"nodeId": node_id, "reason": reason, "exposure": state.bindings})
            self.decide_gate(state.run_id, decision, actor="gateApprover")

    def _compensate(self, state: RunState, reason: str | None = None) -> None:
        for c in reversed(state.compensations):
            handler = self.handlers.get(c["operation"])
            try:
                if handler:
                    handler(
                        c["operation"],
                        c["args"],
                        {
                            "runId": state.run_id,
                            "nodeId": c["nodeId"],
                            "idempotencyKey": _idem_key(state.run_id, f"comp_{c['nodeId']}", c["args"]),
                        },
                    )
                self._append(
                    state,
                    {
                        "type": "compensation_run",
                        "at": _now(),
                        "nodeId": c["nodeId"],
                        "operation": c["operation"],
                        "ok": True,
                    },
                )
            except Exception as e:
                self._append(
                    state,
                    {
                        "type": "compensation_run",
                        "at": _now(),
                        "nodeId": c["nodeId"],
                        "operation": c["operation"],
                        "ok": False,
                        "error": str(e),
                    },
                )
                state.status = "unreconciled"
                self._append(
                    state,
                    {
                        "type": "run_terminated",
                        "at": _now(),
                        "status": "unreconciled",
                        "reason": reason or "compensation failed",
                    },
                )
                return
        state.status = "failed"
        self._append(state, {"type": "run_terminated", "at": _now(), "status": "failed", "reason": reason})

    def _fail(self, state: RunState, reason: str) -> None:
        if state.compensations:
            self._compensate(state, reason)
            return
        state.status = "failed"
        self._append(state, {"type": "run_terminated", "at": _now(), "status": "failed", "reason": reason})

    def _append(self, state: RunState, entry: dict[str, Any]) -> None:
        state.journal.append(entry)


def _topological(plan: PlanGraph) -> list[str]:
    indeg = {n.id: 0 for n in plan.nodes}
    out: dict[str, list[str]] = {n.id: [] for n in plan.nodes}
    for frm, to in plan.edges:
        if frm in indeg and to in indeg:
            indeg[to] += 1
            out[frm].append(to)
    q = [i for i, d in indeg.items() if d == 0]
    order: list[str] = []
    while q:
        nid = q.pop(0)
        order.append(nid)
        for t in out[nid]:
            indeg[t] -= 1
            if indeg[t] == 0:
                q.append(t)
    for n in plan.nodes:
        if n.id not in order:
            order.append(n.id)
    return order
