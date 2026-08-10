"""Compile Crux source to a signed Plan IR manifest."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from crux.catalog import Catalog
from crux.core import (
    Codes,
    CostInterval,
    Diagnostic,
    EffectRecord,
    Exposure,
    Manifest,
    PlanGraph,
    PlanNode,
    aggregate_post_frontier_exposure,
    check_bounded_overs,
    compute_frontier,
    err,
    money,
    sign_manifest,
)
from crux.protocol import (
    MessageDecl,
    Protocol,
    Transition,
    check_compatibility,
    project_endpoint,
)
from crux.syntax import ProcessDecl, ProtocolDecl, Stmt, parse


@dataclass(slots=True)
class CompileResult:
    ok: bool
    diagnostics: list[Diagnostic] = field(default_factory=list)
    manifest: Manifest | None = None
    plan: PlanGraph | None = None
    protocols: list[Protocol] = field(default_factory=list)


def _extract_op_name(call: str) -> str:
    m = re.match(r"^([A-Za-z0-9_.]+)\s*\(", call)
    if m:
        return m.group(1)
    return call.strip().split()[0]


def _stmts_to_nodes(
    stmts: list[Stmt],
    catalog: Catalog,
    id_prefix: str,
    diagnostics: list[Diagnostic],
    commit_messages: set[str],
) -> tuple[list[PlanNode], list[tuple[str, str]], list[str]]:
    nodes: list[PlanNode] = []
    edges: list[tuple[str, str]] = []
    ids: list[str] = []
    prev: str | None = None
    n = 0

    def link(nid: str) -> None:
        nonlocal prev
        if prev:
            edges.append((prev, nid))
        prev = nid
        ids.append(nid)

    for s in stmts:
        n += 1
        nid = f"{id_prefix}_{n}"
        d = s.data
        if s.kind == "let":
            rhs = d["rhs"]
            if rhs.startswith("fact "):
                nodes.append(
                    PlanNode(
                        id=nid,
                        kind="read",
                        projection=rhs[5:].strip(),
                        as_name=d["name"],
                        knowledge="fact",
                    )
                )
            elif rhs.startswith("belief "):
                nodes.append(
                    PlanNode(
                        id=nid,
                        kind="read",
                        projection=rhs[7:].strip(),
                        as_name=d["name"],
                        knowledge="belief",
                    )
                )
            else:
                nodes.append(PlanNode(id=nid, kind="pure", expr=f"{d['name']} = {rhs}"))
            link(nid)
        elif s.kind == "act":
            op_name = _extract_op_name(d["call"])
            op = catalog.get(op_name)
            if not op:
                diagnostics.append(
                    err(Codes.UNKNOWN_OPERATION, f"Unknown operation '{op_name}'", node_id=nid)
                )
            elif op and not catalog.has_inverse(op) and op.effect.reversibility in ("R1", "R2"):
                diagnostics.append(
                    err(
                        Codes.MISSING_INVERSE,
                        f"Operation '{op_name}' declares {op.effect.reversibility} "
                        "but inverse missing/invalid",
                        node_id=nid,
                    )
                )
            nodes.append(
                PlanNode(
                    id=nid,
                    kind="act",
                    operation=op_name,
                    bind_as=d.get("name"),
                    effect=op.effect if op else None,
                )
            )
            link(nid)
        elif s.kind == "ask":
            op_name = _extract_op_name(d["call"])
            op = catalog.get(op_name)
            if not op:
                diagnostics.append(
                    err(Codes.UNKNOWN_OPERATION, f"Unknown operation '{op_name}'", node_id=nid)
                )
            nodes.append(
                PlanNode(
                    id=nid,
                    kind="ask",
                    operation=op_name,
                    bind_as=d["name"],
                    effect=op.effect if op else None,
                )
            )
            link(nid)
        elif s.kind == "decide":
            nodes.append(
                PlanNode(
                    id=nid,
                    kind="decide",
                    decision=_extract_op_name(d["call"]),
                    bind_as=d["name"],
                )
            )
            link(nid)
        elif s.kind == "assert":
            nodes.append(
                PlanNode(
                    id=nid,
                    kind="assert",
                    target=d["target"],
                    threshold=d["threshold"],
                    else_gate_reason=d.get("else_reason"),
                )
            )
            link(nid)
        elif s.kind == "require":
            nodes.append(
                PlanNode(
                    id=nid,
                    kind="require",
                    condition=d["expr"],
                    else_recovery=d.get("else_recovery"),
                )
            )
            link(nid)
        elif s.kind == "gate":
            nodes.append(PlanNode(id=nid, kind="gate", reason=d["reason"]))
            link(nid)
        elif s.kind == "send":
            is_commit = d["message"] in commit_messages
            nodes.append(
                PlanNode(
                    id=nid,
                    kind="send",
                    message=d["message"],
                    effect=EffectRecord(
                        kind="emit",
                        reversibility="R3" if is_commit else "R1",
                        undo_op=None if is_commit else "protocol.withdraw",
                        exposure=Exposure(1, money(0), 1),
                        cost=CostInterval(0.01, 0.05),
                        externality="counterparty_visible",
                    ),
                )
            )
            link(nid)
        elif s.kind == "recv":
            nodes.append(
                PlanNode(id=nid, kind="recv", messages=d["messages"], until=d.get("until"))
            )
            link(nid)
        elif s.kind == "wait":
            nodes.append(
                PlanNode(
                    id=nid,
                    kind="wait",
                    event=d["event"],
                    until=d["until"],
                    else_recovery=d["else_recovery"],
                )
            )
            link(nid)
        elif s.kind == "terminal":
            nodes.append(
                PlanNode(id=nid, kind="terminal", terminal=d["terminal"], reason=d.get("reason"))
            )
            link(nid)
        elif s.kind == "over":
            body_nodes, body_edges, body_ids = _stmts_to_nodes(
                d["body"], catalog, nid, diagnostics, commit_messages
            )
            nodes.append(
                PlanNode(
                    id=nid,
                    kind="over",
                    item=d["item"],
                    collection=d["collection"],
                    bound=d["bound"],
                    body=body_ids,
                    timeout=d.get("timeout"),
                )
            )
            nodes.extend(body_nodes)
            edges.extend(body_edges)
            link(nid)
        elif s.kind == "when":
            nodes.append(
                PlanNode(
                    id=nid,
                    kind="pure",
                    expr="when " + " | ".join(a["cond"] for a in d["arms"]),
                )
            )
            link(nid)
            for arm in d["arms"]:
                bn, be, bids = _stmts_to_nodes(
                    arm["body"], catalog, f"{nid}_arm", diagnostics, commit_messages
                )
                nodes.extend(bn)
                edges.extend(be)
                if bids:
                    edges.append((nid, bids[0]))

    return nodes, edges, ids


def _process_to_plan(
    proc: ProcessDecl,
    catalog: Catalog,
    diagnostics: list[Diagnostic],
    commit_messages: set[str],
) -> PlanGraph:
    nodes: list[PlanNode] = []
    edges: list[tuple[str, str]] = []
    commit_ids: list[str] = []
    prev_tail: str | None = None

    if not proc.value:
        diagnostics.append(err(Codes.MISSING_VALUE, f"Process '{proc.name}' missing value block"))

    has_write = any(
        s.kind == "act" or (s.kind == "send" and s.data["message"] in commit_messages)
        for b in proc.blocks
        for s in b.statements
    )
    if has_write and not proc.handlers:
        diagnostics.append(
            err(Codes.MISSING_HANDLER, f"Process '{proc.name}' writes but has no handlers")
        )

    for block in proc.blocks:
        built_nodes, built_edges, built_ids = _stmts_to_nodes(
            block.statements, catalog, block.name, diagnostics, commit_messages
        )
        nodes.extend(built_nodes)
        edges.extend(built_edges)
        if prev_tail and built_ids:
            edges.append((prev_tail, built_ids[0]))
        if built_ids:
            prev_tail = built_ids[-1]
        if block.name == "commit":
            commit_ids.extend(built_ids)

    return PlanGraph(
        id=f"{proc.name}_{proc.version}",
        process_name=proc.name,
        version=proc.version,
        nodes=nodes,
        edges=edges,
        commit_block_node_ids=commit_ids,
    )


def _protocol_from_ast(p: ProtocolDecl) -> Protocol:
    return Protocol(
        name=p.name,
        version=p.version,
        roles=p.roles,
        transitions=[
            Transition(
                frm=t["from"],
                to=t["to"],
                messages=[MessageDecl(name=m) for m in t["messages"]],
            )
            for t in p.transitions
        ],
        commit_point=p.commit_point,
        expiry={"message": "Quote", "field": "valid_until", "then": "Withdraw"}
        if p.expiry
        else None,
        joint_outcome={"at": "Confirm"} if p.joint_outcome else None,
    )


def compile_source(source: str, catalog: Catalog) -> CompileResult:
    diagnostics: list[Diagnostic] = []
    try:
        program = parse(source)
    except Exception as e:
        return CompileResult(ok=False, diagnostics=[err(Codes.PARSE_ERROR, str(e))])

    protocols: list[Protocol] = []
    commit_messages: set[str] = set()
    for d in program.declarations:
        if isinstance(d, ProtocolDecl):
            proto = _protocol_from_ast(d)
            protocols.append(proto)
            commit_messages.add(proto.commit_point)
            if len(proto.roles) >= 2:
                a = project_endpoint(proto, proto.roles[0])
                b = project_endpoint(proto, proto.roles[1])
                c = check_compatibility(a, b)
                if not c.ok:
                    for diag in c.diagnostics:
                        code = (
                            Codes.PROTOCOL_DEADLOCK
                            if c.deadlock_states
                            else Codes.PROTOCOL_INCOMPATIBLE
                        )
                        diagnostics.append(err(code, diag))

    processes = [d for d in program.declarations if isinstance(d, ProcessDecl)]
    if not processes and not protocols:
        return CompileResult(
            ok=False,
            diagnostics=[err(Codes.PARSE_ERROR, "No process or protocol to compile")],
        )

    plan: PlanGraph | None = None
    for proc in processes:
        commit_messages.add("Accept")
        plan = _process_to_plan(proc, catalog, diagnostics, commit_messages)
        for msg in check_bounded_overs(plan):
            diagnostics.append(err(Codes.UNBOUNDED_OVER, msg))
        frontier = compute_frontier(plan)
        for dmsg in frontier.diagnostics:
            code = Codes.FRONTIER_LEAK if "leak" in dmsg else Codes.FRONTIER_MISMATCH
            diagnostics.append(err(code, dmsg))
        exposure = aggregate_post_frontier_exposure(plan)
        if proc.budget:
            m = re.search(r"exposure value\s*<=\s*([0-9.]+)", proc.budget)
            if m and exposure.value.amount > float(m.group(1)):
                diagnostics.append(
                    err(
                        Codes.EXPOSURE_CEILING,
                        f"Post-frontier exposure {exposure.value.amount} exceeds "
                        f"budget ceiling {m.group(1)}",
                    )
                )
        if frontier.leaking_nodes:
            diagnostics.append(
                err(
                    Codes.GATE_AUTO_INSERT,
                    "Compiler will not insert gates; move R2+ effects into commit "
                    "or add an explicit gate",
                )
            )

    errors = [d for d in diagnostics if d.severity == "error"]
    if errors or plan is None:
        return CompileResult(ok=False, diagnostics=diagnostics, plan=plan, protocols=protocols)

    manifest = sign_manifest(
        process_name=plan.process_name,
        version=plan.version,
        catalog_hash=catalog.hash(),
        frontier_node_ids=plan.commit_block_node_ids,
        diagnostics=[d.message for d in diagnostics],
        plan=plan,
    )
    return CompileResult(
        ok=True, diagnostics=diagnostics, manifest=manifest, plan=plan, protocols=protocols
    )
