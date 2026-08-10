"""Recursive-descent parser for Phase-0 Crux."""

from __future__ import annotations

import re
from typing import Any, NoReturn

from crux.syntax.ast import (
    Block,
    DecisionDecl,
    Declaration,
    Handler,
    OperationDeclAst,
    ProcessDecl,
    Program,
    ProtocolDecl,
    Stmt,
)
from crux.syntax.lexer import Token, tokenize

STMT_START = {
    "let", "act", "ask", "decide", "require", "assert", "when", "over",
    "wait", "send", "recv", "gate", "complete", "abandon", "escalate",
}


class ParseError(SyntaxError):
    def __init__(self, message: str, line: int, col: int) -> None:
        super().__init__(f"{message} at {line}:{col}")
        self.line = line
        self.col = col


class _Parser:
    def __init__(self, tokens: list[Token]) -> None:
        self.tokens = tokens
        self.i = 0

    def peek(self) -> Token:
        return self.tokens[self.i]

    def at(self, value: str) -> bool:
        return self.peek().value == value

    def at_kind(self, kind: str) -> bool:
        return self.peek().kind == kind

    def advance(self) -> Token:
        t = self.tokens[self.i]
        self.i += 1
        return t

    def expect(self, value: str) -> Token:
        if self.peek().value != value:
            self._err(f"Expected {value!r}, got {self.peek().value!r}")
        return self.advance()

    def expect_ident(self) -> str:
        if self.peek().kind not in ("ident", "keyword"):
            self._err(f"Expected identifier, got {self.peek().value!r}")
        return self.advance().value

    def _err(self, msg: str) -> NoReturn:
        t = self.peek()
        raise ParseError(msg, t.line, t.col)

    def consume_until(self, enders: set[str]) -> str:
        parts: list[str] = []
        depth = 0
        while not self.at_kind("eof"):
            if depth == 0 and self.peek().value in enders:
                break
            if self.peek().value == "(":
                depth += 1
            if self.peek().value == ")":
                depth -= 1
            parts.append(self.advance().value)
        return re.sub(r"\s+", " ", " ".join(parts)).strip()

    def parse_stmt(self) -> Stmt:
        enders = STMT_START | {"end", "on", "otherwise", "timeout"}
        if self.at("let"):
            self.advance()
            name = self.expect_ident()
            self.expect("=")
            if self.at("act"):
                self.advance()
                return Stmt("act", {"name": name, "call": self.consume_until(enders)})
            if self.at("ask"):
                self.advance()
                return Stmt("ask", {"name": name, "call": self.consume_until(enders)})
            if self.at("decide"):
                self.advance()
                return Stmt("decide", {"name": name, "call": self.consume_until(enders)})
            if self.at("assert"):
                self.advance()
                target = self.expect_ident()
                self.expect("confidence")
                self.expect(">=")
                threshold = float(self.advance().value)
                else_reason = None
                if self.at("else"):
                    self.advance()
                    self.expect("gate")
                    self.expect("reason")
                    else_reason = self.advance().value
                return Stmt(
                    "assert",
                    {"target": target, "threshold": threshold, "else_reason": else_reason},
                )
            return Stmt("let", {"name": name, "rhs": self.consume_until(enders)})
        if self.at("act"):
            self.advance()
            return Stmt("act", {"call": self.consume_until(enders)})
        if self.at("send"):
            self.advance()
            message = self.expect_ident()
            args = self.consume_until(enders) if self.at("(") else None
            return Stmt("send", {"message": message, "args": args})
        if self.at("recv"):
            self.advance()
            messages = [self.expect_ident()]
            while self.at("|"):
                self.advance()
                messages.append(self.expect_ident())
            until = None
            if self.at("until"):
                self.advance()
                until = self.consume_until(enders | {"else"})
            return Stmt("recv", {"messages": messages, "until": until})
        if self.at("wait"):
            self.advance()
            self.expect("for")
            event = self.expect_ident()
            self.expect("until")
            until = self.consume_until({"else"})
            self.expect("else")
            # Recovery text may contain escalate/abandon/complete — do not treat as stmt starts.
            recovery_enders = {"let", "act", "ask", "decide", "require", "assert", "when", "over",
                               "wait", "send", "recv", "gate", "end", "on", "otherwise", "timeout"}
            return Stmt(
                "wait",
                {
                    "event": event,
                    "until": until,
                    "else_recovery": self.consume_until(recovery_enders),
                },
            )
        if self.at("require"):
            self.advance()
            expr = self.consume_until(enders | {"else"})
            else_recovery = None
            if self.at("else"):
                self.advance()
                recovery_enders = {"let", "act", "ask", "decide", "require", "assert", "when", "over",
                                   "wait", "send", "recv", "gate", "end", "on", "otherwise", "timeout"}
                else_recovery = self.consume_until(recovery_enders)
            return Stmt("require", {"expr": expr, "else_recovery": else_recovery})
        if self.at("gate"):
            self.advance()
            reason = "gate"
            if self.at("reason"):
                self.advance()
                reason = self.advance().value
            return Stmt("gate", {"reason": reason})
        if self.at("over"):
            self.advance()
            self.expect("each")
            item = self.expect_ident()
            self.expect("in")
            collection = self.expect_ident()
            self.expect("bound")
            bound = int(float(self.advance().value))
            body: list[Stmt] = []
            while not self.at("end") and not self.at("timeout") and not self.at_kind("eof"):
                body.append(self.parse_stmt())
            timeout = self.consume_until({"end"}) if self.at("timeout") else None
            self.expect("end")
            return Stmt(
                "over",
                {
                    "item": item,
                    "collection": collection,
                    "bound": bound,
                    "body": body,
                    "timeout": timeout,
                },
            )
        if self.at("when"):
            arms: list[dict[str, Any]] = []
            while self.at("when"):
                self.advance()
                cond = self.consume_until({":"})
                self.expect(":")
                body: list[Stmt] = []
                while (
                    not self.at("when")
                    and not self.at("otherwise")
                    and not self.at("end")
                    and not self.at_kind("eof")
                ):
                    body.append(self.parse_stmt())
                arms.append({"cond": cond, "body": body})
            otherwise = None
            if self.at("otherwise"):
                self.advance()
                self.expect(":")
                otherwise = []
                while not self.at("end") and not self.at("on") and not self.at_kind("eof"):
                    otherwise.append(self.parse_stmt())
            return Stmt("when", {"arms": arms, "otherwise": otherwise})
        if self.at("complete") or self.at("abandon") or self.at("escalate"):
            terminal = self.advance().value
            reason = None
            if self.at_kind("string"):
                reason = self.advance().value
            elif self.peek().value not in enders:
                reason = self.consume_until(enders)
            return Stmt("terminal", {"terminal": terminal, "reason": reason})
        self._err(f"Unexpected statement {self.peek().value!r}")

    def parse_block(self) -> Block:
        if self.at("commit"):
            self.advance()
            name = "commit"
        else:
            name = self.expect_ident()
        statements: list[Stmt] = []
        while not self.at("end") and not self.at_kind("eof"):
            statements.append(self.parse_stmt())
        self.expect("end")
        return Block(name, statements)

    def parse_handlers(self) -> list[Handler]:
        handlers: list[Handler] = []
        while self.at("on"):
            self.advance()
            on = self.consume_until(
                {
                    "compensate", "escalate", "abandon", "retry", "route",
                    "gate", "skip", "complete",
                }
            )
            recovery = self.consume_until({"on", "end"})
            handlers.append(Handler(on, recovery))
        return handlers

    def parse_process(self) -> ProcessDecl:
        self.expect("process")
        name = self.expect_ident()
        version = self.expect_ident()
        endpoint = None
        if self.at_kind("ident") and not self.at("scope"):
            role = self.advance().value
            if self.at("of"):
                self.advance()
                endpoint = {
                    "role": role,
                    "protocol": self.expect_ident(),
                    "protocol_version": self.expect_ident(),
                }
        self.expect("scope")
        scope = self.consume_until({"trigger", "outcome", "owner", "budget", "value"})
        trigger = None
        if self.at("trigger"):
            self.advance()
            trigger = self.consume_until({"outcome", "owner", "budget", "value"})
        self.expect("outcome")
        outcome = self.consume_until({"owner", "budget", "value"})
        owner = None
        if self.at("owner"):
            self.advance()
            owner = self.consume_until({"budget", "value"})
        budget = None
        if self.at("budget"):
            self.advance()
            budget = self.consume_until({"value"})
        value = None
        if self.at("value"):
            self.advance()
            value = self.consume_until({"end"})
            self.expect("end")
        blocks: list[Block] = []
        while not self.at("on") and not self.at("end") and not self.at_kind("eof"):
            blocks.append(self.parse_block())
        handlers = self.parse_handlers()
        self.expect("end")
        return ProcessDecl(
            name=name,
            version=version,
            scope=scope,
            outcome=outcome,
            blocks=blocks,
            handlers=handlers,
            endpoint=endpoint,
            trigger=trigger,
            owner=owner,
            budget=budget,
            value=value,
        )

    def parse_protocol(self) -> ProtocolDecl:
        self.expect("protocol")
        name = self.expect_ident()
        version = self.expect_ident()
        self.expect("between")
        roles = [self.expect_ident()]
        while self.at(","):
            self.advance()
            roles.append(self.expect_ident())
        transitions: list[dict[str, Any]] = []
        commit_point = ""
        expiry = None
        joint_outcome = None
        while not self.at("end") and not self.at_kind("eof"):
            if self.at("commit_point"):
                self.advance()
                if self.at("at"):
                    self.advance()
                commit_point = self.expect_ident()
                continue
            if self.at("expiry"):
                self.advance()
                expiry = self.consume_until({"commit_point", "joint_outcome", "end"})
                continue
            if self.at("joint_outcome"):
                self.advance()
                joint_outcome = self.consume_until({"commit_point", "expiry", "end"})
                continue
            frm = self.expect_ident()
            self.expect("->")
            to = self.expect_ident()
            self.expect(":")
            messages = [self.expect_ident()]
            if self.at("("):
                while not self.at(")") and not self.at_kind("eof"):
                    self.advance()
                if self.at(")"):
                    self.advance()
            while self.at("|"):
                self.advance()
                messages.append(self.expect_ident())
                if self.at("("):
                    while not self.at(")") and not self.at_kind("eof"):
                        self.advance()
                    if self.at(")"):
                        self.advance()
            transitions.append({"from": frm, "to": to, "messages": messages})
        self.expect("end")
        if not commit_point:
            self._err("protocol requires commit_point")
        return ProtocolDecl(
            name=name,
            version=version,
            roles=roles,
            transitions=transitions,
            commit_point=commit_point,
            expiry=expiry,
            joint_outcome=joint_outcome,
        )

    def parse_program(self) -> Program:
        decls: list[Declaration] = []
        while not self.at_kind("eof"):
            if self.at("process"):
                decls.append(self.parse_process())
            elif self.at("protocol"):
                decls.append(self.parse_protocol())
            elif self.peek().value in {"operation", "decide", "projection", "policy"}:
                kind = self.advance().value
                name = self.expect_ident()
                rest = self.consume_until({"end"})
                self.expect("end")
                if kind == "operation":
                    decls.append(OperationDeclAst(name=name, version="v1", body=rest))
                elif kind == "decide":
                    decls.append(DecisionDecl(name=name, body=rest))
            else:
                self._err(f"Unexpected top-level {self.peek().value!r}")
        return Program(decls)


def parse(source: str) -> Program:
    return _Parser(tokenize(source)).parse_program()


def parse_process(source: str) -> ProcessDecl:
    prog = parse(source)
    for d in prog.declarations:
        if isinstance(d, ProcessDecl):
            return d
    raise ValueError("No process declaration found")
