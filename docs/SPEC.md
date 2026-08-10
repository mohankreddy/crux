# Crux Library Spec — Phase 0 subset (v0.1)

Canonical language reference: root `CRUX.md`. This file freezes what the **Python** library implements now.

## Install

```bash
uv sync --extra dev
# or
pip install -e ".[dev]"
```

## Goals

1. Typed process programs with effect-checked commit frontiers
2. Handshake protocols for agent-to-agent / workspace-to-workspace business deals
3. Durable, journaled execution with gates and compensation
4. Signed operation catalog — no free-form tool calls

## Surface syntax (implemented)

- `operation` with effect fields
- `process` with scope, trigger, outcome, owner, budget, blocks, handlers
- `protocol` with roles, messages, `commit_point`, `expiry`, `joint_outcome`
- Statements: `let`, `act`, `ask`, `decide`, `require`, `assert`, `when`, `over … bound`, `wait`, `send`, `recv`, `gate`, terminals
- Types: Fact / Belief wrappers; Money exposure

## Guarantees enforced

1. Frontier soundness (R2+ only inside `commit`)
2. Compensation completeness for R1 (named inverse)
3. Belief containment (no belief→fact without assert/gate)
4. Bounded fan-out
5. Protocol progress (compatible dual projections, no deadlock)
6. Replay determinism (journaled nondeterminism)
7. Termination (bounds / wait deadlines)

## Non-negotiables

- Compiler rejects; never silently inserts gates
- Non-Crux counterparties allowed; inferred state is Belief
- No agent-invoke primitive — catalog operations only
