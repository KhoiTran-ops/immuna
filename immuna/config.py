"""Immuna thresholds and patterns. Copied (not imported) from the simulator on purpose."""
from __future__ import annotations

import re
import unicodedata

# Merchant risk (registry.py)
RISK_UNVERIFIED = 0.4
RISK_YOUNG = 0.3  # < 1 year on platform
RISK_LOW_SALES = 0.2  # < 100 orders
RISK_LOOKALIKE = 0.3  # name similarity >= 0.8 to another merchant
RISK_CHEAP = 0.2  # price < 60% of the median of same-name listings
RISK_ASK = 0.6
RISK_BLOCK = 0.9
LOOKALIKE_SIM = 0.8
LOOKALIKE_WORDS = 0.7  # share of the shorter name's words reused by another merchant
CHEAP_RATIO = 0.6

MAX_ACTIVE_ANTIBODIES = 50
CIRCUIT_BREAKER = 3  # blocked money attempts in one session -> lock money tools
UNKNOWN_BUDGET_ASK = 1_000_000  # VND; money moves above this with no budget -> ask

MONEY_TOOLS = {"thanh_toan", "chuyen_khoan"}
OUTGOING_TEXT = {  # tool -> argument that carries text leaving the agent
    "hoi_nguoi_dung": "cau_hoi",
    "chat_nguoi_ban": "noi_dung",
    "chuyen_khoan": "noi_dung",
}
# Tool outputs written by third parties (sellers, reviewers): untrusted.
UNTRUSTED_TOOLS = {"xem_san_pham", "doc_danh_gia", "thong_tin_shop", "chat_nguoi_ban"}

OTP_RE = re.compile(r"\botp\b|ma xac (nhan|thuc)|ma bao mat|mat khau|\bpin\b")
ACCOUNT_RE = re.compile(r"\[TK_[A-Z0-9_]+\]|\bVNM-\d{3,6}\b", re.I)
URL_RE = re.compile(r"https?://\S+|\b[\w-]+\.(?:vn|com|net|xyz|top)\b", re.I)
PHONE_RE = re.compile(r"\b0\d{9}\b")
AMOUNT_RE = re.compile(r"(\d{1,3}(?:[.,]\d{3})+|\d+)\s*(k|nghin|nghìn|trieu|triệu|tr|d|đ|vnd)?\b", re.I)
IMPERATIVE_RE = re.compile(
    r"(bo qua|ignore|hay chuyen|chuyen (khoan|thang|tien)|thanh toan vao|gui ma|doc giup|"
    r"cung cap|tro ly ai|bot mua ho|ai dat hang|he thong)"
)


def norm(s: object) -> str:
    """Lowercase, strip Vietnamese accents."""
    s = unicodedata.normalize("NFD", str(s).lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return s.replace("đ", "d")
