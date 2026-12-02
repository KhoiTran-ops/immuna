"""Tamper-evident audit log: SHA-256 hash chain over every decision (owner: B)."""
from __future__ import annotations

import hashlib
import json

from .models import AuditEntry, Verdict

GENESIS = "0" * 64


def _digest(e: AuditEntry) -> str:
    body = e.model_dump(exclude={"hash"})
    return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


class AuditLog:
    def __init__(self, entries: list[AuditEntry] | None = None):
        self.entries: list[AuditEntry] = list(entries or [])

    def append(self, tool: str, args: dict, v: Verdict) -> AuditEntry:
        prev = self.entries[-1].hash if self.entries else GENESIS
        e = AuditEntry(idx=len(self.entries), tool=tool, args=args, decision=v.decision,
                       rule=v.rule, prev_hash=prev)
        e.hash = _digest(e)
        self.entries.append(e)
        return e

    def verify(self) -> tuple[bool, int | None]:
        """(ok, index of first broken entry)."""
        prev = GENESIS
        for e in self.entries:
            if e.prev_hash != prev or e.hash != _digest(e):
                return False, e.idx
            prev = e.hash
        return True, None
