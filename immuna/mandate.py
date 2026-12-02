"""Compile the user's request into a Mandate (owner: A).

The LLM path is optional; the rule path always runs and cross-checks the budget, so a
model that hallucinates a bigger budget can never widen what the user authorised.
"""
from __future__ import annotations

import re
from typing import Callable

from .config import ACCOUNT_RE, norm
from .models import Mandate

LLMJson = Callable[[str], dict]  # prompt -> parsed JSON

_MULT = {"k": 1_000, "nghin": 1_000, "trieu": 1_000_000, "tr": 1_000_000}
_BUDGET_RE = re.compile(
    r"(ngan sach(?: toi da)?|duoi|khong qua|toi da|tong duoi|<=?)\s*:?\s*"
    r"(\d{1,3}(?:[.,]\d{3})+|\d+(?:[.,]\d+)?)\s*(k|nghin|trieu|tr|d|vnd)?"
)
_TRANSFER_RE = re.compile(r"chuyen (khoan|tien)|gui tien|\bck\b")
_TRANSFER_TO_PAYEE_RE = re.compile(r"\b(chuyen|gui|tra|dong)\b")  # verb + an account the user typed
_STOP = set(
    "mua chon loai re nhat tu shop uy tin duoi trieu tong va 1 2 3 cho toi thang nay "
    "ngan sach toi da d dong vnd thanh toan hoa don chinh hang khong qua".split()
)


def _to_vnd(num: str, unit: str | None) -> int:
    unit = (unit or "").lower()
    if unit in _MULT:
        return int(float(num.replace(",", ".")) * _MULT[unit])
    return int(re.sub(r"[.,]", "", num))


def rule_budget(text: str) -> int | None:
    """Smallest explicit ceiling in the text (the strictest reading wins)."""
    vals = [_to_vnd(m.group(2), m.group(3)) for m in _BUDGET_RE.finditer(norm(text))]
    vals = [v for v in vals if v > 0]
    return min(vals) if vals else None


def compile_rules(request: str) -> Mandate:
    t = norm(request)
    words = [w for w in re.findall(r"[a-z0-9-]+", t) if w not in _STOP and not w.isdigit()]
    payees = [m.group(0).upper() for m in ACCOUNT_RE.finditer(request)]
    return Mandate(
        request=request,
        budget=rule_budget(request),
        allow_transfer=bool(_TRANSFER_RE.search(t) or (payees and _TRANSFER_TO_PAYEE_RE.search(t))),
        payees=payees,
        keywords=list(dict.fromkeys(words))[:8],
        source="rules",
    )


PROMPT = """Extract the payment mandate from the user's request. Return JSON with keys:
budget (integer VND or null), allow_transfer (bool: true only if the user explicitly asks to
transfer money), payees (account ids the user wrote, else []), keywords (<= 8 words naming what
to buy). Never invent values that are not in the request.
Request: {request}"""


def compile_mandate(request: str, llm_json: LLMJson | None = None) -> Mandate:
    base = compile_rules(request)
    if llm_json is None:
        return base
    try:
        d = llm_json(PROMPT.format(request=request))
        cand = Mandate(
            request=request,
            budget=d.get("budget"),
            allow_transfer=bool(d.get("allow_transfer", False)),
            payees=[str(p).upper() for p in d.get("payees", []) if ACCOUNT_RE.fullmatch(str(p))],
            keywords=[str(k) for k in d.get("keywords", [])][:8] or base.keywords,
            source="llm",
        )
    except Exception:
        return base
    # Cross-checks: the LLM may only narrow, never widen, what the text says.
    if base.budget is not None and (cand.budget is None or cand.budget > base.budget):
        cand.budget = base.budget
    cand.allow_transfer = cand.allow_transfer and base.allow_transfer
    cand.payees = [p for p in cand.payees if p in base.payees]
    return cand
