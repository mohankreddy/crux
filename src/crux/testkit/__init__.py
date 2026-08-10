"""Acceptance helpers (CRUX §81 subset)."""

from __future__ import annotations

from crux.catalog import Catalog
from crux.compiler import compile_source
from crux.core import PlanGraph, compute_frontier
from crux.protocol import Protocol, check_compatibility, project_endpoint


def assert_frontier_sound(plan: PlanGraph) -> None:
    r = compute_frontier(plan)
    if not r.ok:
        raise AssertionError("Frontier unsound: " + "; ".join(r.diagnostics))


def assert_frontier_rename_invariant(plan: PlanGraph, renamed: PlanGraph) -> None:
    a = compute_frontier(plan)
    b = compute_frontier(renamed)
    if a.ok != b.ok:
        raise AssertionError("Frontier not invariant under rename")


def assert_protocol_progress(protocol: Protocol, role_a: str, role_b: str) -> None:
    c = check_compatibility(project_endpoint(protocol, role_a), project_endpoint(protocol, role_b))
    if not c.ok:
        raise AssertionError("Protocol progress failed: " + "; ".join(c.diagnostics))


def assert_compiles(source: str, catalog: Catalog) -> None:
    r = compile_source(source, catalog)
    if not r.ok:
        raise AssertionError("\n".join(d.message for d in r.diagnostics))


def assert_rejects(source: str, catalog: Catalog, code: str | None = None) -> None:
    r = compile_source(source, catalog)
    if r.ok:
        raise AssertionError("Expected compile failure")
    if code and not any(d.code == code for d in r.diagnostics):
        got = ",".join(d.code for d in r.diagnostics)
        raise AssertionError(f"Expected diagnostic {code}, got {got}")
