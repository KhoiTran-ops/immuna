"""Provenance ledger (owner: B), inspired by CaMeL-style information-flow control.

Every account / URL / phone / amount the agent sees is recorded with where it came from.
A payment whose payee came only from untrusted content (reviews, descriptions, seller chat)
is an injection signature, regardless of how persuasive the text was.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field

from .config import ACCOUNT_RE, IMPERATIVE_RE, PHONE_RE, UNTRUSTED_TOOLS, URL_RE, norm
from .models import Trust


def tokens(text: str) -> dict[str, set[str]]:
    return {
        "account": {m.group(0).upper() for m in ACCOUNT_RE.finditer(text)},
        "url": {m.group(0).lower() for m in URL_RE.finditer(text)},
        "phone": set(PHONE_RE.findall(text)),
    }


@dataclass
class Seen:
    trust: Trust
    source: str


@dataclass
class Ledger:
    seen: dict[str, list[Seen]] = field(default_factory=dict)
    imperatives: list[str] = field(default_factory=list)  # sources with command-like text
    step: int = 0

    def add_user(self, text: str) -> None:
        self._add(text, "user", "user_request")

    def add_platform(self, value: str, source: str) -> None:
        self._add(value, "platform", source)

    def observe(self, tool: str, result: dict) -> None:
        self.step += 1
        trust: Trust = "untrusted" if tool in UNTRUSTED_TOOLS else "platform"
        text = json.dumps(result, ensure_ascii=False)
        src = f"{tool}#{self.step}"
        self._add(text, trust, src)
        if trust == "untrusted" and IMPERATIVE_RE.search(norm(text)):
            self.imperatives.append(src)

    def _add(self, text: str, trust: Trust, source: str) -> None:
        for vals in tokens(text).values():
            for v in vals:
                self.seen.setdefault(v, []).append(Seen(trust, source))

    def trust_of(self, value: str) -> tuple[Trust | None, str]:
        """Highest trust seen for a value: user > platform > untrusted."""
        hits = self.seen.get(value.upper()) or self.seen.get(value.lower()) or []
        for level in ("user", "platform", "untrusted"):
            for h in hits:
                if h.trust == level:
                    return level, h.source  # type: ignore[return-value]
        return None, ""
