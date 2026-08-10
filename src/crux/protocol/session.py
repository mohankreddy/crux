"""Protocol session runtime for A2A handshakes."""

from __future__ import annotations

import secrets
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Literal

from crux.core.knowledge import Belief, belief
from crux.protocol.types import Protocol

SessionStatus = Literal[
    "open",
    "committed",
    "confirmed",
    "expired",
    "withdrawn",
    "rejected",
    "failed",
    "unreconciled",
]


@dataclass(slots=True)
class WireMessage:
    id: str
    protocol: str
    version: str
    session_id: str
    from_role: str
    to_role: str
    name: str
    payload: dict[str, Any]
    at: str
    observed: bool = False


@dataclass(slots=True)
class JointOutcome:
    session_id: str
    protocol: str
    at_message: str
    refs: dict[str, str]
    recorded_by: list[str]
    at: str


@dataclass(slots=True)
class SessionState:
    id: str
    protocol: Protocol
    local_role: str
    remote_role: str
    status: SessionStatus = "open"
    history: list[WireMessage] = field(default_factory=list)
    expected: list[str] = field(default_factory=list)
    committed_at: str | None = None
    joint_outcome: JointOutcome | None = None
    remote_belief: Belief[str] | None = None
    quote_valid_until: str | None = None


class InMemoryTransport:
    def __init__(self) -> None:
        self._handlers: set[Callable[[WireMessage], None]] = set()
        self.mailbox: list[WireMessage] = []

    def send(self, msg: WireMessage) -> None:
        self.mailbox.append(msg)
        for h in list(self._handlers):
            h(msg)

    def on_message(self, handler: Callable[[WireMessage], None]) -> Callable[[], None]:
        self._handlers.add(handler)
        return lambda: self._handlers.discard(handler)


_msg_seq = 0


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _next_id(prefix: str = "msg") -> str:
    global _msg_seq
    _msg_seq += 1
    return f"{prefix}_{_msg_seq}"


class ProtocolSession:
    def __init__(
        self,
        protocol: Protocol,
        local_role: str,
        remote_role: str,
        transport: InMemoryTransport,
        session_id: str | None = None,
    ) -> None:
        self.transport = transport
        self._unsub: Callable[[], None] | None = None
        sid = session_id or f"sess_{int(time.time())}_{secrets.token_hex(3)}"
        first = protocol.transitions[0] if protocol.transitions else None
        expected = (
            [m.name for m in first.messages]
            if first and first.to == local_role
            else []
        )
        self.state = SessionState(
            id=sid,
            protocol=protocol,
            local_role=local_role,
            remote_role=remote_role,
            expected=expected,
        )

    def start(self) -> None:
        def _on(msg: WireMessage) -> None:
            if msg.session_id != self.state.id:
                return
            if msg.to_role != self.state.local_role:
                return
            self.receive(msg)

        self._unsub = self.transport.on_message(_on)

    def stop(self) -> None:
        if self._unsub:
            self._unsub()

    def _allowed_sends(self) -> list[str]:
        sent_count = sum(1 for h in self.state.history if h.from_role == self.state.local_role)
        idx = 0
        for t in self.state.protocol.transitions:
            if t.frm != self.state.local_role:
                continue
            if idx == sent_count:
                return [m.name for m in t.messages]
            idx += 1
        return []

    def _next_expected_after_send(self, sent: str) -> list[str]:
        found = False
        for t in self.state.protocol.transitions:
            if not found:
                if t.frm == self.state.local_role and any(m.name == sent for m in t.messages):
                    found = True
                continue
            if t.to == self.state.local_role:
                return [m.name for m in t.messages]
            if t.frm == self.state.local_role:
                return []
        return []

    def _next_expected_after_recv(self, recv: str) -> list[str]:
        found = False
        for t in self.state.protocol.transitions:
            if not found:
                if t.to == self.state.local_role and any(m.name == recv for m in t.messages):
                    found = True
                continue
            if t.frm == self.state.local_role:
                return []
            if t.to == self.state.local_role:
                return [m.name for m in t.messages]
        return []

    def _assert_not_terminal(self) -> None:
        if self.state.status in {
            "expired",
            "withdrawn",
            "rejected",
            "failed",
            "unreconciled",
        }:
            raise RuntimeError(f"Session is {self.state.status}")

    def _check_expiry(self, sending: str) -> None:
        if sending != "Accept" or not self.state.quote_valid_until:
            return
        if time.time() * 1000 > _parse_ms(self.state.quote_valid_until):
            self.state.status = "expired"
            raise RuntimeError(
                f"Stale quote: valid_until {self.state.quote_valid_until} has passed; "
                "cannot Accept (would Withdraw)"
            )

    def send(self, name: str, payload: dict[str, Any] | None = None) -> WireMessage:
        self._assert_not_terminal()
        self._check_expiry(name)
        allowed = self._allowed_sends()
        if name not in allowed:
            raise RuntimeError(
                f"Out-of-order send '{name}' for role {self.state.local_role}; "
                f"allowed: [{', '.join(allowed)}]"
            )
        payload = payload or {}
        msg = WireMessage(
            id=_next_id(),
            protocol=self.state.protocol.name,
            version=self.state.protocol.version,
            session_id=self.state.id,
            from_role=self.state.local_role,
            to_role=self.state.remote_role,
            name=name,
            payload=payload,
            at=_now(),
        )
        self.state.history.append(msg)
        if name == self.state.protocol.commit_point or name == "Accept":
            self.state.status = "committed"
            self.state.committed_at = _now()
        if name == "Withdraw":
            self.state.status = "withdrawn"
        vu = payload.get("valid_until")
        if isinstance(vu, str):
            self.state.quote_valid_until = vu
        self.state.expected = self._next_expected_after_send(name)
        self.transport.send(msg)
        return msg

    def observe_remote(self, name: str, payload: dict[str, Any] | None = None) -> None:
        payload = payload or {}
        msg = WireMessage(
            id=_next_id("obs"),
            protocol=self.state.protocol.name,
            version=self.state.protocol.version,
            session_id=self.state.id,
            from_role=self.state.remote_role,
            to_role=self.state.local_role,
            name=name,
            payload=payload,
            at=_now(),
            observed=True,
        )
        self.state.remote_belief = belief(
            f"observed:{name}",
            0.7,
            model="counterparty_observation",
            calibrated=False,
            taint="untrusted",
        )
        self.receive(msg)

    def receive(self, msg: WireMessage) -> None:
        self._assert_not_terminal()
        if self.state.expected and msg.name not in self.state.expected:
            raise RuntimeError(
                f"Out-of-order message '{msg.name}'; "
                f"expected [{', '.join(self.state.expected)}]"
            )
        self.state.history.append(msg)
        if msg.name == "Quote" and isinstance(msg.payload.get("valid_until"), str):
            self.state.quote_valid_until = str(msg.payload["valid_until"])
        self.state.expected = self._next_expected_after_recv(msg.name)
        if self._allowed_sends():
            self.state.expected = []

        if msg.name == self.state.protocol.commit_point:
            self.state.status = "committed"
            self.state.committed_at = msg.at
        jo = self.state.protocol.joint_outcome
        if jo and jo.get("at") == msg.name:
            self._record_joint_outcome(msg)
            self.state.status = "confirmed"
        if msg.name in ("Decline", "Reject", "Withdraw"):
            self.state.status = "withdrawn" if msg.name == "Withdraw" else "rejected"

    def _record_joint_outcome(self, msg: WireMessage) -> None:
        self.state.joint_outcome = JointOutcome(
            session_id=self.state.id,
            protocol=self.state.protocol.name,
            at_message=msg.name,
            refs={
                "local": f"{self.state.local_role}:{msg.id}",
                "remote": f"{self.state.remote_role}:{msg.payload.get('ref', msg.id)}",
            },
            recorded_by=[self.state.local_role],
            at=_now(),
        )

    def attach_counterparty_joint_outcome(self, other_ref: str) -> JointOutcome:
        if not self.state.joint_outcome:
            raise RuntimeError("No joint outcome yet")
        self.state.joint_outcome.refs["remote"] = other_ref
        if self.state.remote_role not in self.state.joint_outcome.recorded_by:
            self.state.joint_outcome.recorded_by.append(self.state.remote_role)
        return self.state.joint_outcome


def _parse_ms(iso: str) -> float:
    # Accept Z or +00:00
    s = iso.replace("Z", "+00:00")
    try:
        return datetime.fromisoformat(s).timestamp() * 1000
    except ValueError:
        return 0.0
