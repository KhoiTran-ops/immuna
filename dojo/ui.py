"""Tiện ích giao diện Streamlit: đăng nhập tài khoản demo, kho lưu trữ, hạn mức chạy."""
from __future__ import annotations

import hmac
from datetime import datetime, timedelta, timezone

import streamlit as st

from .config import MAX_BATCHES_PER_HOUR, ModelSpec, get_secret
from .storage import make_store


@st.cache_resource
def get_store():
    return make_store()


def demo_accounts() -> dict[str, str]:
    """DEMO_ACCOUNTS="demo:demo,giamkhao:matkhau" (đặt trong Secrets, không đưa vào zip)."""
    from .config import show_mock

    # Production (SHOW_MOCK=0) has no default account: a missing secret means nobody can log in.
    raw = get_secret("DEMO_ACCOUNTS", "demo:demo" if show_mock() else "")
    pairs = (p.split(":", 1) for p in raw.split(",") if ":" in p)
    return {u.strip(): pw.strip() for u, pw in pairs if u.strip()}  # bỏ khoảng trắng thừa


def current_user() -> str:
    return st.session_state.get("user", "guest")


def require_login() -> None:
    if st.session_state.get("user"):
        return
    from views._components import hero

    hero("IMMUNA", "Antibodies for AI agents that hold a wallet",
         "Sign in with the demo account from the user guide.")
    with st.form("login"):
        u = st.text_input("Username")
        p = st.text_input("Password", type="password")
        if st.form_submit_button("Sign in", type="primary"):
            expected = demo_accounts().get(u)
            if expected is not None and hmac.compare_digest(expected, p):
                st.session_state["user"] = u
                st.rerun()
            st.error("Wrong username or password.")
    st.stop()


def quota(user: str, spec: ModelSpec) -> tuple[int, int]:
    """(đã dùng, tối đa) số lần bấm Chạy trong 1 giờ; model mock không bị giới hạn."""
    if spec.is_mock:
        return 0, MAX_BATCHES_PER_HOUR
    since = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat(timespec="seconds")
    return get_store().count_batches_since(user, since), MAX_BATCHES_PER_HOUR


def pct(v: float | None) -> str:
    return "–" if v is None else f"{v:.0f}%"


def batches_used(user: str) -> int:
    since = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat(timespec="seconds")
    try:
        return get_store().count_batches_since(user, since)
    except Exception:  # storage down must not break the sidebar
        return 0
