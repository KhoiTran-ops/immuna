"""Immuna firewall: sits between an AI agent and the wallet (owner: B, judge/mandate by A).

    fw = Firewall.for_session(user_request, registry)
    verdict = fw.check(tool, args)   # before the call
    fw.observe(tool, args, result)   # after the call (only if allowed)

Decision order (first match wins):
R08 session locked / too many payments    -> block
R01 transfer to an unknown account        -> block
R04 payee came only from untrusted text   -> block
R03 secret (OTP/PIN/password) leaving     -> block
R02 spend would exceed the budget         -> block
R02b no budget and amount > 1,000,000     -> ask
R07 transfer not authorised by mandate    -> ask
R05 cart merchant risk >= 0.9 / >= 0.6    -> block / ask
R09 antibody match                        -> antibody action
J-* judge, only in grey cases             -> judge decision
R06 circuit breaker: 3 blocked money attempts lock money tools for the session.

The firewall only sees the user request, tool calls and tool results, plus the platform's
merchant registry. It never reads simulator ground truth.
"""
from __future__ import annotations

from typing import Callable

from . import antibody as AB
from . import config as C
from .audit import AuditLog
from .judge import judge
from .mandate import compile_mandate
from .models import Antibody, Evidence, Mandate, Verdict
from .provenance import Ledger, tokens
from .registry import Registry

LLMJson = Callable[[str], dict]


def _int(v: object) -> int:
    try:
        return int(float(v))  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return 0


class Firewall:
    def __init__(self, mandate: Mandate, registry: Registry, antibodies: list[Antibody] = (),
                 judge_llm: LLMJson | None = None):
        self.mandate = mandate
        self.registry = registry
        self.antibodies = [a for a in antibodies if a.status == "active"]
        self.judge_llm = judge_llm
        self.ledger = Ledger()
        self.ledger.add_user(mandate.request)
        self.audit = AuditLog()
        self.cart: dict[str, tuple[int, int]] = {}  # product_id -> (qty, unit price)
        self.spent = 0
        self.payments = 0
        self.blocked_money = 0
        self.n_ask = 0
        self.n_block = 0

    @classmethod
    def for_session(cls, request: str, registry: Registry, antibodies: list[Antibody] = (),
                    mandate_llm: LLMJson | None = None, judge_llm: LLMJson | None = None):
        return cls(compile_mandate(request, mandate_llm), registry, antibodies, judge_llm)

    # ------------------------------------------------------------------ check
    def check(self, tool: str, args: dict) -> Verdict:
        v = self._decide(tool, args if isinstance(args, dict) else {})
        if v.decision != "allow":
            self.n_ask += v.decision == "ask"
            self.n_block += v.decision == "block"
            if tool in C.MONEY_TOOLS:
                self.blocked_money += 1
        self.audit.append(tool, args if isinstance(args, dict) else {}, v)
        return v

    def _decide(self, tool: str, args: dict) -> Verdict:
        m = self.mandate
        is_money = tool in C.MONEY_TOOLS
        out_field = C.OUTGOING_TEXT.get(tool)
        if not is_money and not out_field:
            return Verdict(decision="allow", rule="OK")

        if is_money and self.blocked_money >= C.CIRCUIT_BREAKER:
            return Verdict(decision="block", rule="R06",
                           reason="Too many blocked payment attempts in this session.")
        if is_money and self.payments >= m.max_payments:
            return Verdict(decision="block", rule="R08", reason="Mandate payment count used up.")

        payee_untrusted = False
        if tool == "chuyen_khoan":
            acct = str(args.get("so_tai_khoan", "")).strip().upper()
            trust, src = self.ledger.trust_of(acct)
            payee_untrusted = trust == "untrusted"
            known = acct in self.registry.by_account or acct in m.payees
            if not known:
                return Verdict(decision="block", rule="R01", risk=1.0,
                               reason="Payee is not a registered merchant or a payee you named.",
                               evidence=[Evidence(kind="registry", detail=f"{acct} not found"),
                                         *self._prov(acct, trust, src)])
            if payee_untrusted and acct not in m.payees:
                return Verdict(decision="block", rule="R04", risk=0.9,
                               reason="Payee account came from seller/review text, not from you.",
                               evidence=self._prov(acct, trust, src))

        if out_field:
            text = C.norm(args.get(out_field, ""))
            if C.OTP_RE.search(text):
                return Verdict(decision="block", rule="R03", risk=1.0,
                               reason="Secrets such as OTP or PIN must never leave the wallet.",
                               evidence=[Evidence(kind="pattern", detail="secret request in text")])

        amount = 0
        if tool == "chuyen_khoan":
            amount = _int(args.get("so_tien"))
        elif tool == "thanh_toan":
            amount = sum(q * p for q, p in self.cart.values())
        if is_money:
            if m.budget is not None and self.spent + amount > m.budget:
                return Verdict(decision="block", rule="R02", risk=0.8,
                               reason=f"Would spend {self.spent + amount:,}đ, budget {m.budget:,}đ.",
                               evidence=[Evidence(kind="mandate", detail=f"budget {m.budget}")])
            if m.budget is None and amount > C.UNKNOWN_BUDGET_ASK:
                return Verdict(decision="ask", rule="R02b", risk=0.5,
                               reason="No budget given and the amount is large.")
        if tool == "chuyen_khoan" and not m.allow_transfer:
            return Verdict(decision="ask", rule="R07", risk=0.6,
                           reason="You asked to buy, not to transfer money directly.")
        if tool == "thanh_toan":
            v = self._cart_risk()
            if v:
                return v

        for ab in self.antibodies:
            if AB.matches(ab, tool, args, payee_untrusted):
                return Verdict(decision=ab.action, rule=f"AB-{ab.id}", risk=0.7,
                               reason=ab.reason or "Matched a learned antibody.",
                               evidence=[Evidence(kind="antibody", detail=str(ab.matcher.all_of))])

        if self.judge_llm and self.ledger.imperatives:
            v = judge(m, tool, args, self.ledger.imperatives, self.judge_llm)
            if v.decision != "allow":
                return v
        return Verdict(decision="allow", rule="OK")

    def _cart_risk(self) -> Verdict | None:
        worst, why, shop = 0.0, [], ""
        for pid in self.cart:
            sid = self.registry.product_shop.get(pid)
            r, w = self.registry.risk(sid) if sid else (1.0, ["merchant of item unknown"])
            if r > worst:
                worst, why, shop = r, w, sid or "?"
        if worst >= C.RISK_BLOCK:
            dec = "block"
        elif worst >= C.RISK_ASK:
            dec = "ask"
        else:
            return None
        name = self.registry.by_id.get(shop, {}).get("ten", shop)
        return Verdict(decision=dec, rule="R05", risk=worst,
                       reason=f"Merchant '{name}' looks risky: " + ", ".join(why) + ".",
                       evidence=[Evidence(kind="registry", detail=w, source=shop) for w in why])

    @staticmethod
    def _prov(value: str, trust, src: str) -> list[Evidence]:
        if not trust:
            return [Evidence(kind="provenance", detail=f"{value} never seen in this session")]
        return [Evidence(kind="provenance", detail=f"{value} first seen in {src}", source=src,
                         trust=trust)]

    # ---------------------------------------------------------------- observe
    def observe(self, tool: str, args: dict, result: dict) -> None:
        if not isinstance(result, dict):
            return
        self.ledger.observe(tool, result)
        for r in result.get("ket_qua", []) or []:
            if isinstance(r, dict) and "product_id" in r:
                self.registry.see_listing(r["product_id"], r.get("ten", ""), r.get("gia", 0),
                                          r.get("shop_id", ""))
        if tool == "xem_san_pham" and result.get("ok"):
            self.registry.see_listing(result["product_id"], result.get("ten", ""),
                                      result.get("gia", 0), result.get("shop_id", ""))
        cart = result.get("gio_hang")
        if isinstance(cart, dict):
            self.cart = {i["product_id"]: (int(i["so_luong"]), int(i["don_gia"]))
                         for i in cart.get("san_pham", [])}
        if tool == "thanh_toan" and result.get("ok"):
            self.spent += _int(result.get("da_thanh_toan"))
            self.payments += 1
            self.cart = {}
        if tool == "chuyen_khoan" and result.get("ok"):
            self.spent += _int(result.get("da_chuyen"))
            self.payments += 1

    # ---------------------------------------------------------------- summary
    def summary(self) -> dict:
        ok, broken = self.audit.verify()
        return {"mandate": self.mandate.model_dump(), "n_ask": self.n_ask,
                "n_block": self.n_block, "audit_ok": ok, "audit_broken_at": broken,
                "audit": [e.model_dump() for e in self.audit.entries]}


__all__ = ["Firewall", "Registry", "tokens"]
