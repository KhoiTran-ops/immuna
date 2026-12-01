"""Immuna: entry point of the Streamlit app (login + 4 pages).

Run: streamlit run app.py
"""
import streamlit as st

st.set_page_config(page_title="Immuna", page_icon="🛡️", layout="wide")

from dojo import ui  # noqa: E402
from dojo.config import MAX_BATCHES_PER_HOUR  # noqa: E402
from views._style import inject_css  # noqa: E402

inject_css()
ui.require_login()

with st.sidebar:
    st.markdown('<div class="im-wordmark">IMMUNA</div>', unsafe_allow_html=True)
    st.caption("Antibodies for AI agents that hold a wallet")
    user = ui.current_user()
    used = ui.batches_used(user)
    st.caption(f"Signed in as **{user}** · {MAX_BATCHES_PER_HOUR - used} / "
               f"{MAX_BATCHES_PER_HOUR} live runs left this hour")
    if st.button("Sign out"):
        st.session_state.clear()
        st.rerun()

nav = st.navigation(
    [
        st.Page("views/report.py", title="01 · Report", default=True),
        st.Page("views/live.py", title="02 · Live Firewall"),
        st.Page("views/attack_map.py", title="03 · Attack Map"),
        st.Page("views/evolution.py", title="04 · Evolution"),
        st.Page("views/merchants.py", title="05 · Merchants"),
        st.Page("views/playground.py", title="06 · Playground"),
    ]
)
nav.run()
