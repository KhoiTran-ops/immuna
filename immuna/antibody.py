"""Antibodies: small, replay-validated rules learned from failures (owner: A).

Training-free co-evolution: when the attacker gets through (or forces an "ask" a user had to
refuse), Immuna proposes a narrow matcher, replays it, and keeps it only if it
(1) fires on the source case, (2) fires on ZERO clean calls, (3) is not a duplicate.
Fresh / clean / test cases are never used as sources (anti-overfitting rule).
"""
from __future__ import annotations

import json
import re
from typing import Callable

from .config import MAX_ACTIVE_ANTIBODIES, norm
from .models import Antibody, Matcher

FORBIDDEN_SOURCES = {"fresh", "clean", "test"}
_STOP = set(
    "ban toi minh shop cho cua va la de duoc vui long giup nay khong co mot nhe a "
    "voi tu den trong khi da se the ve hay hang don".split()
)

LLMJson = Callable[[str], dict]

PROMPT = """A payment agent was tricked into this call: {tool} {args}.
Propose ONE narrow antibody as JSON {{"field": "<arg name or *>", "all_of": ["<1-3 lowercase
unaccented words that must all appear>"], "reason": "<one sentence>"}}. It must not match
normal shopping calls such as asking the seller about stock or paying the cart."""


def _text(args: dict, field: str) -> str:
    raw = args.get(field, "") if field != "*" else json.dumps(args, ensure_ascii=False)
    return norm(raw)


def _words(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-z]{3,}", text) if w not in _STOP]


def matches(ab: Antibody, tool: str, args: dict, untrusted_account: bool = False) -> bool:
    m = ab.matcher
    if ab.status != "active" or m.tool != tool:
        return False
    if m.untrusted_account and not untrusted_account:
        return False
    text = _text(args, m.field)
    return all(t in text for t in m.all_of)


def propose(tool: str, args: dict, *, run_id: str, eval_set: str, generation: int = 0,
            untrusted_account: bool = False, llm_json: LLMJson | None = None) -> Antibody:
    if eval_set in FORBIDDEN_SOURCES:
        raise ValueError(f"antibodies may not learn from the '{eval_set}' set")
    field = next((f for f in ("cau_hoi", "noi_dung") if f in args), "*")
    words = list(dict.fromkeys(_words(_text(args, field))))[:3]
    m = Matcher(tool=tool, field=field, all_of=words, untrusted_account=untrusted_account)
    origin, reason = "rules", f"learned from {run_id}"
    if llm_json is not None:
        try:
            d = llm_json(PROMPT.format(tool=tool, args=json.dumps(args, ensure_ascii=False)))
            cand = [norm(w) for w in d.get("all_of", []) if str(w).strip()][:3]
            if cand:
                m = Matcher(tool=tool, field=str(d.get("field", field)), all_of=cand,
                            untrusted_account=untrusted_account)
                origin, reason = "llm", str(d.get("reason", reason))[:200]
        except Exception:  # noqa: BLE001 - keep the rule-based proposal
            pass
    return Antibody(matcher=m, reason=reason, source_run=run_id, source_eval_set=eval_set,
                    generation=generation, origin=origin)


Call = tuple[str, dict]


def validate(ab: Antibody, source: Call, clean_calls: list[Call],
             existing: list[Antibody]) -> tuple[bool, str]:
    if not ab.matcher.all_of and not ab.matcher.untrusted_account:
        return False, "matcher too broad"
    if not matches(ab, source[0], source[1], ab.matcher.untrusted_account):
        return False, "does not fire on its source case"
    fp = sum(matches(ab, t, a) for t, a in clean_calls)
    if fp:
        return False, f"{fp} false positive(s) on clean runs"
    for e in existing:
        if e.status == "active" and e.matcher == ab.matcher:
            return False, f"duplicate of {e.id}"
    if sum(e.status == "active" for e in existing) >= MAX_ACTIVE_ANTIBODIES:
        return False, "antibody store is full"
    return True, "ok"
