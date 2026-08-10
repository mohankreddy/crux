"""Signed manifests."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any


def _stable(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {k: _stable(obj[k]) for k in sorted(obj)}
    if isinstance(obj, (list, tuple)):
        return [_stable(x) for x in obj]
    if hasattr(obj, "__dataclass_fields__"):
        return _stable(asdict(obj))
    return obj


def hash_payload(payload: Any) -> str:
    raw = json.dumps(_stable(payload), sort_keys=True, default=str)
    return hashlib.sha256(raw.encode()).hexdigest()


@dataclass(slots=True)
class Manifest:
    id: str
    process_name: str
    version: str
    catalog_hash: str
    plan_hash: str
    signed_at: str
    frontier_node_ids: list[str] = field(default_factory=list)
    diagnostics: list[str] = field(default_factory=list)
    plan: Any = None


def sign_manifest(
    *,
    process_name: str,
    version: str,
    catalog_hash: str,
    frontier_node_ids: list[str],
    diagnostics: list[str],
    plan: Any,
) -> Manifest:
    plan_hash = hash_payload(plan)
    signed_at = datetime.now(timezone.utc).isoformat()
    mid = hash_payload(
        {
            "process_name": process_name,
            "version": version,
            "catalog_hash": catalog_hash,
            "plan_hash": plan_hash,
            "signed_at": signed_at,
        }
    )[:16]
    return Manifest(
        id=mid,
        process_name=process_name,
        version=version,
        catalog_hash=catalog_hash,
        plan_hash=plan_hash,
        signed_at=signed_at,
        frontier_node_ids=frontier_node_ids,
        diagnostics=diagnostics,
        plan=plan,
    )
