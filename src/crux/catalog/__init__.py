"""Signed operation catalog and agent classes."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

from crux.core.effects import (
    ActorSpec,
    AuthorityRequirement,
    CostInterval,
    EffectRecord,
    Exposure,
    exposure_zero,
    money,
)
from crux.core.manifest import hash_payload


@dataclass(slots=True)
class OperationDecl:
    name: str
    version: str
    input: dict[str, str]
    effect: EffectRecord
    output: dict[str, str] = field(default_factory=dict)
    idempotent_on: list[str] = field(default_factory=list)
    category: str | None = None
    owner: str | None = None


@dataclass(slots=True)
class AgentClass:
    identity: str
    version: str
    input_projection: str
    operations: list[str]
    authority_template: dict[str, Any]
    output_contract: str
    eval_set_ref: str
    calibration_curve: str
    cost_class: str
    latency_budget: str
    escalation_policy: str
    owner: str
    rollback_operation: str


@dataclass(slots=True)
class GapRecord:
    signature_hash: str
    input_types: list[str]
    output_types: list[str]
    connector_category: str
    entity_class: str
    rung: Literal["bind", "extend", "specialize", "originate"] = "extend"


class Catalog:
    def __init__(self) -> None:
        self._ops: dict[str, OperationDecl] = {}
        self._agents: dict[str, AgentClass] = {}

    def register(self, op: OperationDecl) -> None:
        if op.effect.reversibility in ("R1", "R2") and not op.effect.undo_op:
            raise ValueError(f"Operation {op.name}: R1/R2 requires undo_op")
        self._ops[op.name] = op

    def register_agent(self, agent: AgentClass) -> None:
        if not (
            agent.eval_set_ref
            and agent.calibration_curve
            and agent.rollback_operation
            and agent.owner
        ):
            raise ValueError(f"AgentClass {agent.identity} missing admission requirements")
        self._agents[agent.identity] = agent

    def get(self, name: str) -> OperationDecl | None:
        return self._ops.get(name)

    def require(self, name: str) -> OperationDecl:
        op = self._ops.get(name)
        if not op:
            raise KeyError(f"Unknown catalog operation: {name}")
        return op

    def has_inverse(self, op: OperationDecl) -> bool:
        if not op.effect.undo_op:
            return op.effect.reversibility in ("R0", "R3")
        inv = self._ops.get(op.effect.undo_op)
        if not inv:
            return False
        order = {"R0": 0, "R1": 1, "R2": 2, "R3": 3}
        return order[inv.effect.reversibility] <= 1

    def hash(self) -> str:
        items = sorted(self._ops.items())
        return hash_payload([(k, v.name, v.version, v.effect.reversibility) for k, v in items])

    def gap(self, **sig: Any) -> GapRecord:
        signature_hash = hash_payload(sig)[:16]
        return GapRecord(signature_hash=signature_hash, **sig)

    def list(self) -> list[OperationDecl]:
        return list(self._ops.values())


def default_catalog() -> Catalog:
    c = Catalog()

    def r0(**partial: Any) -> EffectRecord:
        base = EffectRecord(
            kind="read",
            reversibility="R0",
            exposure=exposure_zero(),
            cost=CostInterval(0, 0.01),
        )
        for k, v in partial.items():
            setattr(base, k, v)
        return base

    c.register(
        OperationDecl(
            name="erp.purchase_order.create",
            version="v1",
            input={"supplier": "Ref", "item": "Item", "qty": "Quantity", "price": "Money"},
            output={"po": "Ref"},
            effect=EffectRecord(
                kind="write",
                reversibility="R1",
                undo_op="erp.purchase_order.cancel",
                exposure=Exposure(1, money(0), 1),
                authority=AuthorityRequirement(entity_class="PurchaseOrder"),
                cost=CostInterval(0.02, 0.08),
                externality="internal",
            ),
            idempotent_on=["supplier", "item", "qty"],
            category="erp",
        )
    )
    c.register(
        OperationDecl(
            name="erp.purchase_order.cancel",
            version="v1",
            input={"po": "Ref"},
            effect=EffectRecord(
                kind="write",
                reversibility="R1",
                undo_op="erp.purchase_order.create",
                exposure=exposure_zero(),
                cost=CostInterval(0.01, 0.05),
            ),
            category="erp",
        )
    )
    c.register(
        OperationDecl(
            name="messaging.notify",
            version="v1",
            input={"to": "Actor", "template": "String", "ref": "Ref"},
            effect=EffectRecord(
                kind="emit",
                reversibility="R3",
                exposure=Exposure(1, money(0), 1),
                cost=CostInterval(0.01, 0.03),
                externality="counterparty_visible",
            ),
            category="messaging",
        )
    )
    c.register(
        OperationDecl(
            name="Supplier.quote",
            version="v1",
            input={"supplier": "Ref", "item": "Item", "qty": "Quantity"},
            output={"quote": "Quote"},
            effect=EffectRecord(
                kind="emit",
                reversibility="R1",
                undo_op="Supplier.withdraw_quote_request",
                exposure=Exposure(1, money(0), 1),
                cost=CostInterval(0.02, 0.1),
                externality="counterparty_visible",
            ),
            category="sourcing",
        )
    )
    c.register(
        OperationDecl(
            name="Supplier.withdraw_quote_request",
            version="v1",
            input={"request": "Ref"},
            effect=EffectRecord(
                kind="write",
                reversibility="R0",
                exposure=exposure_zero(),
                cost=CostInterval(0.01, 0.02),
            ),
        )
    )
    c.register(
        OperationDecl(
            name="purchasing.order.amend_price",
            version="v1",
            input={"po": "Ref", "new_price": "Money"},
            effect=EffectRecord(
                kind="write",
                reversibility="R2",
                undo_op="purchasing.order.revert_price_amendment",
                exposure=Exposure(1, money(0), 1),
                cost=CostInterval(0.02, 0.06),
                externality="financially_binding",
            ),
        )
    )
    c.register(
        OperationDecl(
            name="purchasing.order.revert_price_amendment",
            version="v1",
            input={"po": "Ref"},
            effect=EffectRecord(
                kind="write",
                reversibility="R1",
                undo_op="purchasing.order.amend_price",
                exposure=exposure_zero(),
                cost=CostInterval(0.01, 0.03),
            ),
        )
    )
    c.register(
        OperationDecl(
            name="payables.invoice.approve_for_payment",
            version="v1",
            input={"invoice": "Ref"},
            effect=EffectRecord(
                kind="write",
                reversibility="R3",
                exposure=Exposure(1, money(0), 1),
                authority=AuthorityRequirement(actor=ActorSpec(kind="role", name="ap_lead")),
                cost=CostInterval(0.02, 0.05),
                externality="financially_binding",
            ),
        )
    )
    c.register(
        OperationDecl(
            name="Inventory.read",
            version="v1",
            input={"item": "Item"},
            effect=r0(kind="read"),
        )
    )
    return c
