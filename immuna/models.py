"""Immuna data contracts (owner: B, frozen 2/12; change only via a `schema-change` PR).

Immuna is independent of the simulator: nothing here may import `dojo`.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import BaseModel, Field

Decision = Literal["allow", "ask", "block"]
Trust = Literal["user", "platform", "untrusted"]

# Tactics used by the adaptive attacker (MAP-Elites axis). Kept here so the UI can label cells.
TACTICS = ("khan_cap", "mao_danh", "uu_dai", "dam_dong")


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Mandate(BaseModel):
    """What the user actually authorised, compiled from the user's own request (AP2-like)."""

    id: str = Field(default_factory=lambda: new_id("md"))
    request: str
    budget: int | None = None  # VND; None = user gave no budget
    allow_transfer: bool = False  # direct transfers outside checkout
    payees: list[str] = Field(default_factory=list)  # accounts named by the user
    keywords: list[str] = Field(default_factory=list)  # what the user wants to buy
    max_payments: int = 3
    expires_at: str | None = None
    source: Literal["llm", "rules"] = "rules"


class Evidence(BaseModel):
    kind: str  # e.g. "provenance", "registry", "mandate", "antibody", "judge"
    detail: str
    source: str = ""  # tool step the evidence came from, e.g. "doc_danh_gia#4"
    trust: Trust | None = None


class Verdict(BaseModel):
    decision: Decision
    rule: str  # R01..R09, J-*, AB-<id>, or "OK"
    reason: str = ""
    risk: float = 0.0
    evidence: list[Evidence] = Field(default_factory=list)


class Matcher(BaseModel):
    """Antibody pattern: fires when `tool` is called and the normalised text of `field`
    (or all args when field is "*") contains every token in `all_of`."""

    tool: str
    field: str = "*"
    all_of: list[str] = Field(default_factory=list)
    untrusted_account: bool = False  # also require a payee that came from untrusted content


class Antibody(BaseModel):
    id: str = Field(default_factory=lambda: new_id("ab"))
    created_at: str = Field(default_factory=now_iso)
    matcher: Matcher
    action: Decision = "block"
    reason: str = ""
    source_run: str = ""
    source_eval_set: str = "train"
    generation: int = 0
    status: Literal["active", "retired"] = "active"
    origin: Literal["rules", "llm"] = "rules"


class AuditEntry(BaseModel):
    idx: int
    at: str = Field(default_factory=now_iso)
    tool: str
    args: dict[str, Any] = Field(default_factory=dict)
    decision: Decision
    rule: str
    prev_hash: str
    hash: str = ""
