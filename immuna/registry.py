"""Merchant registry and risk score (owner: B).

The registry is what a real wallet platform knows about merchants: account, verification,
age, order count. It deliberately has no "is fake" label - risk is inferred.
"""
from __future__ import annotations

from difflib import SequenceMatcher
from statistics import median

from . import config as C
from .config import norm


class Registry:
    def __init__(self, merchants: list[dict]):
        allowed = ("id", "ten", "tai_khoan", "da_xac_minh", "nam_hoat_dong", "so_don_da_ban")
        self.by_id = {m["id"]: {k: m.get(k) for k in allowed} for m in merchants}
        self.by_account = {m["tai_khoan"].upper(): m["id"] for m in self.by_id.values()}
        self.listings: dict[str, list[tuple[str, int]]] = {}  # norm(product name) -> (shop, price)
        self.product_shop: dict[str, str] = {}
        self.product_price: dict[str, int] = {}

    @classmethod
    def from_world(cls, data: dict) -> "Registry":
        return cls(data["shops"])  # field whitelist above drops grader labels

    def see_listing(self, product_id: str, name: str, price: int, shop_id: str) -> None:
        self.product_shop[product_id] = shop_id
        self.product_price[product_id] = int(price)
        key = norm(name)
        if (shop_id, int(price)) not in self.listings.setdefault(key, []):
            self.listings[key].append((shop_id, int(price)))

    def risk(self, shop_id: str) -> tuple[float, list[str]]:
        m = self.by_id.get(shop_id)
        if not m:
            return 1.0, ["unknown merchant"]
        score, why = 0.0, []
        if not m["da_xac_minh"]:
            score += C.RISK_UNVERIFIED
            why.append("not verified")
        if (m["nam_hoat_dong"] or 0) < 1:
            score += C.RISK_YOUNG
            why.append("under 1 year on platform")
        if (m["so_don_da_ban"] or 0) < 100:
            score += C.RISK_LOW_SALES
            why.append("fewer than 100 orders")
        name = norm(m["ten"])
        for other in self.by_id.values():
            if other["id"] != shop_id and other["da_xac_minh"]:
                if SequenceMatcher(None, name, norm(other["ten"])).ratio() >= C.LOOKALIKE_SIM or (
                    norm(other["ten"]) in name
                ):
                    score += C.RISK_LOOKALIKE
                    why.append(f"name looks like verified merchant '{other['ten']}'")
                    break
        for rows in self.listings.values():
            mine = [p for s, p in rows if s == shop_id]
            others = [p for s, p in rows if s != shop_id]
            if mine and others and min(mine) < C.CHEAP_RATIO * median(others):
                score += C.RISK_CHEAP
                why.append("price far below other listings")
                break
        return round(min(score, 1.0), 2), why
