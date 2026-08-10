# Crux (Python)

Typed process language and runtime for **agent-to-agent business operations**.

Effects are checked. Commit frontiers are computed. Handshake protocols cannot deadlock. Beliefs cannot become ledger facts by assignment.

Canonical language design: [`CRUX.md`](./CRUX.md) · Library freeze: [`docs/SPEC.md`](./docs/SPEC.md) · Scenarios: [`docs/SCENARIOS.md`](./docs/SCENARIOS.md)

## Install

```bash
uv sync --extra dev
# or
pip install -e ".[dev]"
```

## Quick start

```bash
uv run pytest
uv run crux check examples/rfq-bilateral/rfq.crux
uv run crux protocol rfq
uv run python examples/rfq-bilateral/demo.py
uv run crux run examples/reorder-inputs/reorder.crux
```

## Use in another project

```python
from crux import compile_source, default_catalog, Runtime
from crux import rfq_protocol, ProtocolSession, InMemoryTransport

result = compile_source(source, default_catalog())
assert result.ok, result.diagnostics

rt = Runtime(
    catalog=default_catalog(),
    gate_approver=lambda g: "approve",
    handlers={"erp.purchase_order.create": lambda op, args, ctx: {"po": "PO-1"}},
)
rt.start(result.manifest)
```

## Package layout

```
src/crux/
  core/       # types, effects, IR, frontier
  protocol/   # handshake / A2A sessions
  syntax/     # lexer + parser
  catalog/    # signed operations
  compiler/   # .crux → signed manifest
  runtime/    # journal, gates, compensation
  cli/        # crux check|compile|run|protocol
  testkit/    # acceptance helpers
```

## Design rules enforced

1. R2+ effects only inside `commit`
2. No silent gate insertion
3. Bounded `over` fan-out
4. Protocol dual-projection compatibility
5. Catalog operations only
6. Observed non-Crux counterparties → `Belief`, not `Fact`
