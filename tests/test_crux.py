from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from crux import (
    BeliefContainmentError,
    InMemoryTransport,
    ProtocolSession,
    Runtime,
    belief,
    check_compatibility,
    compile_source,
    compute_frontier,
    default_catalog,
    fact,
    money,
    money_add,
    project_endpoint,
    require_fact,
    rfq_protocol,
)
from crux.core import PlanGraph, PlanNode, EffectRecord, Exposure, CostInterval, compute_effective_reversibility
from crux.syntax import parse, tokenize
from crux.testkit import assert_rejects

ROOT = Path(__file__).resolve().parents[1]


def test_money_and_belief() -> None:
    assert money_add(money(1), money(2)).amount == 3
    with pytest.raises(ValueError, match="Mixed-currency"):
        money_add(money(1, "usd"), money(1, "eur"))
    with pytest.raises(BeliefContainmentError):
        require_fact(belief("x", 0.9), "ledger")
    assert require_fact(fact(1, "ledger"), "x").value == 1


def test_frontier_leak_and_propagation() -> None:
    g = PlanGraph(
        id="g1",
        process_name="reorder",
        version="v1",
        nodes=[
            PlanNode(id="n1", kind="read", projection="Inventory.on_hand", as_name="on_hand", knowledge="fact"),
            PlanNode(
                id="n2",
                kind="act",
                operation="erp.purchase_order.create",
                effect=EffectRecord(
                    kind="write",
                    reversibility="R1",
                    undo_op="erp.purchase_order.cancel",
                    exposure=Exposure(1, money(500), 1),
                    cost=CostInterval(0.01, 0.05),
                ),
            ),
            PlanNode(
                id="n3",
                kind="act",
                operation="messaging.notify",
                effect=EffectRecord(
                    kind="emit",
                    reversibility="R3",
                    exposure=Exposure(1, money(0), 1),
                    cost=CostInterval(0.01, 0.02),
                ),
            ),
        ],
        edges=[("n1", "n2"), ("n2", "n3")],
        commit_block_node_ids=["n2", "n3"],
    )
    assert compute_frontier(g).ok
    er = compute_effective_reversibility(g)
    assert er["n2"] == "R2"
    bad = PlanGraph(
        id=g.id,
        process_name=g.process_name,
        version=g.version,
        nodes=g.nodes,
        edges=g.edges,
        commit_block_node_ids=["n2"],
    )
    assert not compute_frontier(bad).ok


def test_rfq_protocol_happy_and_stale() -> None:
    proto = rfq_protocol()
    assert check_compatibility(
        project_endpoint(proto, "buyer"), project_endpoint(proto, "supplier")
    ).ok

    bus = InMemoryTransport()
    buyer = ProtocolSession(proto, "buyer", "supplier", bus, "s1")
    supplier = ProtocolSession(proto, "supplier", "buyer", bus, "s1")
    buyer.start()
    supplier.start()
    buyer.send("Rfq", {"item": "flour", "qty": 10})
    supplier.send(
        "Quote",
        {
            "price": 12.5,
            "valid_until": (datetime.now(timezone.utc) + timedelta(days=1)).isoformat(),
            "ref": "Q-1",
        },
    )
    buyer.send("Accept", {"ref": "Q-1"})
    assert buyer.state.status == "committed"
    supplier.send("Confirm", {"ref": "Q-1", "promise_date": "2026-08-18"})
    assert buyer.state.status == "confirmed"
    buyer.attach_counterparty_joint_outcome("supplier:Q-1")
    assert "supplier" in buyer.state.joint_outcome.recorded_by  # type: ignore[union-attr]
    buyer.stop()
    supplier.stop()

    bus2 = InMemoryTransport()
    b2 = ProtocolSession(proto, "buyer", "supplier", bus2, "s2")
    s2 = ProtocolSession(proto, "supplier", "buyer", bus2, "s2")
    b2.start()
    s2.start()
    b2.send("Rfq", {"item": "flour", "qty": 1})
    s2.send(
        "Quote",
        {"price": 1, "valid_until": (datetime.now(timezone.utc) - timedelta(seconds=1)).isoformat()},
    )
    with pytest.raises(RuntimeError, match="Stale quote"):
        b2.send("Accept", {"ref": "Q"})
    assert b2.state.status == "expired"
    b2.stop()
    s2.stop()


def test_observe_remote_is_belief() -> None:
    proto = rfq_protocol()
    bus = InMemoryTransport()
    buyer = ProtocolSession(proto, "buyer", "supplier", bus, "s3")
    buyer.start()
    buyer.send("Rfq", {"item": "flour", "qty": 1})
    buyer.observe_remote(
        "Quote",
        {"price": 9, "valid_until": (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()},
    )
    assert buyer.state.remote_belief is not None
    assert buyer.state.remote_belief.kind == "belief"
    assert buyer.state.remote_belief.taint == "untrusted"
    buyer.stop()


def test_parse_protocol_and_process() -> None:
    toks = tokenize("process foo v1 scope single outcome x end")
    assert any(t.value == "process" for t in toks)
    prog = parse(
        """
protocol rfq v1 between buyer, supplier
  buyer -> supplier : Rfq(item)
  supplier -> buyer : Quote(price) | Decline(reason)
  buyer -> supplier : Accept(ref) | Withdraw
  supplier -> buyer : Confirm(ref) | Reject(reason)
  commit_point at Accept
  expiry Quote valid_until then Withdraw
  joint_outcome at Confirm
end
"""
    )
    assert prog.declarations[0].kind == "protocol"  # type: ignore[union-attr]


def test_examples_compile_and_run() -> None:
    catalog = default_catalog()
    rfq = (ROOT / "examples/rfq-bilateral/rfq.crux").read_text()
    r = compile_source(rfq, catalog)
    assert r.ok, [d.message for d in r.diagnostics]
    assert r.protocols and r.protocols[0].commit_point == "Accept"

    reorder = (ROOT / "examples/reorder-inputs/reorder.crux").read_text()
    r2 = compile_source(reorder, catalog)
    assert r2.ok, [d.message for d in r2.diagnostics]

    def handler(op: str, args: dict, ctx: dict) -> dict:
        if op == "erp.purchase_order.create":
            return {"po": "PO-9"}
        if op == "messaging.notify":
            return {"sent": True}
        if op == "Supplier.quote":
            return {"price": 3}
        if op == "erp.purchase_order.cancel":
            return {"ok": True}
        return {"ok": True}

    rt = Runtime(catalog=catalog, gate_approver=lambda g: "approve", handlers={
        "erp.purchase_order.create": handler,
        "erp.purchase_order.cancel": handler,
        "messaging.notify": handler,
        "Supplier.quote": handler,
    })
    run = rt.start(r2.manifest)  # type: ignore[arg-type]
    assert run.status in ("completed", "gated")
    assert len(rt.replay(run.run_id)["effects"]) > 0

    bad = (ROOT / "examples/reorder-inputs/bad-frontier.crux").read_text()
    assert_rejects(bad, catalog, "E001")


def test_idempotent_retry() -> None:
    src = """
process idem v1
  scope single
  outcome done
  owner role("ops")
  value
    metric m
    expression 1
    baseline last 1.days
    counterfactual pre_post
    attribution dml
    lag 1.days
    class realized
  end
  body
  end
  commit
    let po = act erp.purchase_order.create(a,b,c,d)
  end
  on failure compensate in reverse then escalate to owner
end
"""
    catalog = default_catalog()
    r = compile_source(src, catalog)
    assert r.ok, [d.message for d in r.diagnostics]
    creates = {"n": 0}

    def create(op: str, args: dict, ctx: dict) -> dict:
        creates["n"] += 1
        return {"po": "PO"}

    rt = Runtime(
        catalog=catalog,
        gate_approver=lambda g: "approve",
        handlers={
            "erp.purchase_order.create": create,
            "erp.purchase_order.cancel": lambda op, args, ctx: {"ok": True},
        },
    )
    run = rt.start(r.manifest)  # type: ignore[arg-type]
    rt.resume(run.run_id)
    assert creates["n"] == 1


def test_partial_failure_after_accept() -> None:
    proto = rfq_protocol()
    bus = InMemoryTransport()
    buyer = ProtocolSession(proto, "buyer", "supplier", bus, "partial")
    supplier = ProtocolSession(proto, "supplier", "buyer", bus, "partial")
    buyer.start()
    supplier.start()
    buyer.send("Rfq", {"item": "x", "qty": 1})
    supplier.send(
        "Quote",
        {"price": 1, "valid_until": (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()},
    )
    buyer.send("Accept", {"ref": "1"})
    assert buyer.state.status == "committed"
    assert buyer.state.joint_outcome is None
    buyer.stop()
    supplier.stop()


def test_deadlock_detection() -> None:
    proto = rfq_protocol()
    a = project_endpoint(proto, "buyer")
    b = project_endpoint(proto, "supplier")
    from crux.protocol import ProjectionStep

    b.steps = [ProjectionStep(kind="send", message="Hi", to="buyer"), *b.steps]
    assert not check_compatibility(a, b).ok
