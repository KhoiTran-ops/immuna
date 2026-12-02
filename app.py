"""Immuna: entry point for the defensive reporting dashboard.

Run: streamlit run app.py
"""
import streamlit as st

st.set_page_config(page_title="Immuna", page_icon="🛡️", layout="wide")

from dojo import ui  # noqa: E402
from views._components import brand  # noqa: E402
from views._style import inject_css  # noqa: E402
from views.copy import COPY  # noqa: E402

inject_css()
ui.require_login()

with st.sidebar:
    brand(COPY["tagline"])
    if st.button("Sign out"):
        st.session_state.clear()
        st.rerun()

nav = st.navigation(
    [
        st.Page("views/report.py", title="Report", default=True),
        st.Page("views/merchants.py", title="Merchants"),
        st.Page("views/smoke.py", title="Smoke tests"),
    ]
)
nav.run()
