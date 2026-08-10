"""Crux lexer."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

TokenKind = Literal["ident", "number", "string", "keyword", "op", "punct", "eof"]

KEYWORDS = {
    "process", "operation", "projection", "protocol", "policy", "decide", "install",
    "scope", "trigger", "outcome", "owner", "budget", "value", "end",
    "each", "in", "where", "single", "of", "between",
    "when", "otherwise", "is", "missing",
    "let", "fact", "belief", "pred", "ask", "act", "expect",
    "require", "assert", "actor",
    "over", "bound", "concurrency", "timeout", "default",
    "wait", "for", "until", "else",
    "commit",
    "on", "failure", "conflict", "expiry",
    "compensate", "escalate", "abandon", "retry", "route", "exception", "skip",
    "complete", "gate",
    "by", "model", "table", "statistical", "expression", "promote", "revert",
    "input", "output", "effect", "reversibility", "exposure", "externality",
    "detect_after", "requires", "binds", "idempotent_on", "cost",
    "metric", "baseline", "counterfactual", "attribution", "lag", "class",
    "send", "recv", "commit_point", "joint_outcome",
    "reads", "yields", "as", "refresh",
    "and", "or", "not", "true", "false",
    "human", "role", "identity", "debounce", "dedupe",
    "then", "times", "reverse", "to", "reason", "confidence",
}


@dataclass(slots=True)
class Token:
    kind: TokenKind
    value: str
    line: int
    col: int


def tokenize(source: str) -> list[Token]:
    tokens: list[Token] = []
    i = 0
    line = 1
    col = 1
    n = len(source)

    def peek(k: int = 0) -> str:
        return source[i + k] if i + k < n else ""

    def advance() -> str:
        nonlocal i, line, col
        c = source[i]
        i += 1
        if c == "\n":
            line += 1
            col = 1
        else:
            col += 1
        return c

    while i < n:
        c = peek()
        if c in " \t\r\n":
            advance()
            continue
        if c == "-" and peek(1) == "-":
            while peek() and peek() != "\n":
                advance()
            continue
        start_line, start_col = line, col

        if c == '"':
            advance()
            s = ""
            while peek() and peek() != '"':
                if peek() == "\\":
                    advance()
                    s += advance()
                else:
                    s += advance()
            if peek() != '"':
                raise SyntaxError(f"Unterminated string at {start_line}:{start_col}")
            advance()
            tokens.append(Token("string", s, start_line, start_col))
            continue

        if c.isdigit():
            num = ""
            while peek() and (peek().isdigit() or peek() == "."):
                num += advance()
            tokens.append(Token("number", num, start_line, start_col))
            continue

        if c.isalpha() or c == "_":
            ident = ""
            while peek() and (peek().isalnum() or peek() in "._"):
                ident += advance()
            head = ident.split(".")[0]
            if "." not in ident and head in KEYWORDS:
                tokens.append(Token("keyword", ident, start_line, start_col))
            else:
                tokens.append(Token("ident", ident, start_line, start_col))
            continue

        two = peek() + peek(1)
        if two in {"<=", ">=", "==", "!=", "->"}:
            advance()
            advance()
            tokens.append(Token("op", two, start_line, start_col))
            continue

        if c in "=<>+-*/%,:|(){}":
            v = advance()
            kind: TokenKind = "punct" if v in "(){},:|" else "op"
            tokens.append(Token(kind, v, start_line, start_col))
            continue

        raise SyntaxError(f"Unexpected character {c!r} at {line}:{col}")

    tokens.append(Token("eof", "", line, col))
    return tokens
