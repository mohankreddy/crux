# Scenarios covered (and gaps you might still hit)

Python library under `src/crux/`.

## Implemented and tested

| Scenario | Where |
|---|---|
| Happy-path RFQ handshake | `tests/test_crux.py`, `examples/rfq-bilateral` |
| Shared commit point (`Accept`) | protocol + compiler |
| Stale quote / clock skew | protocol session |
| Out-of-order messages | protocol session |
| Deadlock dual-send | compatibility check |
| Observed non-Crux counterparty → Belief | `observe_remote` |
| Partial failure after Accept, before Confirm | tests |
| Frontier leak (notify before commit) | `bad-frontier.crux` |
| Backward irreversibility propagation | core frontier tests |
| Belief≠Fact, mixed currency | knowledge / effects |
| Idempotent retry / crash resume | runtime |
| Bilateral joint-outcome refs | session |

## Still deferred

N-party protocols, rolling exposure at dispatch, authority lattice, Temporal backend, value spine, shadow lane, signed wire messages.
