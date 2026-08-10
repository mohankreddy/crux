"""crux CLI: check | compile | run | protocol."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from crux.catalog import default_catalog
from crux.compiler import compile_source
from crux.protocol import check_compatibility, project_endpoint, rfq_protocol
from crux.runtime import Runtime


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="crux", description="Crux process language CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    check_p = sub.add_parser("check", help="Parse and compile; print diagnostics")
    check_p.add_argument("file")

    compile_p = sub.add_parser("compile", help="Compile and print signed manifest id")
    compile_p.add_argument("file")

    run_p = sub.add_parser("run", help="Compile and execute with default catalog")
    run_p.add_argument("file")

    proto_p = sub.add_parser("protocol", help="Show RFQ endpoint projections")
    proto_p.add_argument("name", nargs="?", default="rfq")

    args = parser.parse_args(argv)
    catalog = default_catalog()

    if args.cmd == "protocol":
        proto = rfq_protocol()
        buyer = project_endpoint(proto, "buyer")
        supplier = project_endpoint(proto, "supplier")
        compat = check_compatibility(buyer, supplier)
        print(
            json.dumps(
                {
                    "buyer": _proj(buyer),
                    "supplier": _proj(supplier),
                    "compatibility": {
                        "ok": compat.ok,
                        "diagnostics": compat.diagnostics,
                        "deadlock_states": compat.deadlock_states,
                    },
                },
                indent=2,
            )
        )
        sys.exit(0 if compat.ok else 2)

    source = Path(args.file).read_text(encoding="utf-8")
    result = compile_source(source, catalog)

    if args.cmd == "check":
        for d in result.diagnostics:
            print(f"[{d.severity}] {d.code}: {d.message}")
        print("OK" if result.ok else "FAILED")
        sys.exit(0 if result.ok else 2)

    if args.cmd == "compile":
        if not result.ok or not result.manifest:
            for d in result.diagnostics:
                print(f"{d.code}: {d.message}", file=sys.stderr)
            sys.exit(2)
        m = result.manifest
        print(
            json.dumps(
                {
                    "id": m.id,
                    "process": m.process_name,
                    "version": m.version,
                    "planHash": m.plan_hash,
                    "frontier": m.frontier_node_ids,
                },
                indent=2,
            )
        )
        return

    if args.cmd == "run":
        if not result.ok or not result.manifest:
            for d in result.diagnostics:
                print(f"{d.code}: {d.message}", file=sys.stderr)
            sys.exit(2)

        def _handler(op: str, args_: dict, ctx: dict) -> dict:
            if op == "erp.purchase_order.create":
                return {"po": "PO-1"}
            if op == "erp.purchase_order.cancel":
                return {"cancelled": True}
            if op == "messaging.notify":
                return {"sent": True}
            if op == "Supplier.quote":
                return {"price": 10}
            return {"ok": True}

        rt = Runtime(
            catalog=catalog,
            gate_approver=lambda g: "approve",
            handlers={
                "erp.purchase_order.create": _handler,
                "erp.purchase_order.cancel": _handler,
                "messaging.notify": _handler,
                "Supplier.quote": _handler,
            },
        )
        run = rt.start(result.manifest)
        print(
            json.dumps(
                {
                    "runId": run.run_id,
                    "status": run.status,
                    "journalEntries": len(run.journal),
                    "replay": rt.replay(run.run_id),
                },
                indent=2,
                default=str,
            )
        )
        sys.exit(0 if run.status in ("completed", "gated") else 3)


def _proj(p: object) -> dict:
    from dataclasses import asdict

    return asdict(p)  # type: ignore[arg-type]


if __name__ == "__main__":
    main()
