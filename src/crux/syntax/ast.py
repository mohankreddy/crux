"""Crux AST."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal


@dataclass(slots=True)
class Stmt:
    kind: str
    data: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class Block:
    name: str
    statements: list[Stmt]


@dataclass(slots=True)
class Handler:
    on: str
    recovery: str


@dataclass(slots=True)
class ProcessDecl:
    name: str
    version: str
    scope: str
    outcome: str
    blocks: list[Block]
    handlers: list[Handler]
    endpoint: dict[str, str] | None = None
    trigger: str | None = None
    owner: str | None = None
    budget: str | None = None
    value: str | None = None
    kind: Literal["process"] = "process"


@dataclass(slots=True)
class ProtocolDecl:
    name: str
    version: str
    roles: list[str]
    transitions: list[dict[str, Any]]
    commit_point: str
    expiry: str | None = None
    joint_outcome: str | None = None
    kind: Literal["protocol"] = "protocol"


@dataclass(slots=True)
class OperationDeclAst:
    name: str
    version: str
    body: str
    kind: Literal["operation"] = "operation"


@dataclass(slots=True)
class DecisionDecl:
    name: str
    body: str
    kind: Literal["decide"] = "decide"


Declaration = ProcessDecl | ProtocolDecl | OperationDeclAst | DecisionDecl


@dataclass(slots=True)
class Program:
    declarations: list[Declaration]
