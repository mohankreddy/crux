"""End-to-end A2A demo: buyer + supplier handshake with shared commit point."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

from crux import (
    InMemoryTransport,
    ProtocolSession,
    check_compatibility,
    compile_source,
    default_catalog,
    project_endpoint,
    rfq_protocol,
)


def main() -> None:
    proto = rfq_protocol()
    compat = check_compatibility(
        project_endpoint(proto, "buyer"),
        project_endpoint(proto, "supplier"),
    )
    print("protocol compatible:", compat.ok)

    source = (Path(__file__).parent / "rfq.crux").read_text(encoding="utf-8")
    compiled = compile_source(source, default_catalog())
    print(
        "compile:",
        "OK" if compiled.ok else "FAIL",
        [d.message for d in compiled.diagnostics],
    )

    bus = InMemoryTransport()
    buyer = ProtocolSession(proto, "buyer", "supplier", bus, session_id="deal-1")
    supplier = ProtocolSession(proto, "supplier", "buyer", bus, session_id="deal-1")
    buyer.start()
    supplier.start()

    buyer.send("Rfq", {"item": "flour", "qty": 10, "need_by": "2026-09-01"})
    buyer  # noqa: B018 — keep refs live
    supplier.send(
        "Quote",
        {
            "price": 42,
            "lead_time": "3.days",
            "valid_until": (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(),
            "ref": "Q-42",
        },
    )
    buyer.send("Accept", {"ref": "Q-42"})
    print("commit frontier crossed; buyer status:", buyer.state.status)
    supplier.send("Confirm", {"ref": "Q-42", "promise_date": "2026-08-28"})
    buyer.attach_counterparty_joint_outcome("supplier:Q-42")
    print("joint outcome:", buyer.state.joint_outcome)

    buyer.stop()
    supplier.stop()


if __name__ == "__main__":
    main()
