"""In-memory op handlers for demos and tests."""

from __future__ import annotations

from typing import Any

from crux.core import money


def memory_handlers() -> dict[str, Any]:
    pos: dict[str, dict] = {}

    def create(op: str, args: dict, ctx: dict) -> dict:
        pid = f"PO-{len(pos) + 1}"
        pos[pid] = args
        return {"po": pid, **args}

    def cancel(op: str, args: dict, ctx: dict) -> dict:
        pid = str(args.get("po", ""))
        pos.pop(pid, None)
        return {"cancelled": pid}

    return {
        "erp.purchase_order.create": create,
        "erp.purchase_order.cancel": cancel,
        "messaging.notify": lambda op, args, ctx: {"sent": True},
        "Supplier.quote": lambda op, args, ctx: {"price": money(10), "lead_time": "3.days"},
        "Supplier.withdraw_quote_request": lambda op, args, ctx: {"withdrawn": True},
    }
