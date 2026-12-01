"""01 · Report: official evidence for judges (owner: B; copy: C)."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dojo import ui
from dojo.config import official_users, show_mock
from dojo.runner import immuna_metrics
from views._components import PLOTLY_LAYOUT, empty_state, hero, kpi, pct
from views._style import TOKENS
from views.copy import COPY

hero("01 · REPORT", COPY["report_title"], COPY["report_sub"])

runs = ui.get_store().list_runs(users=sorted(official_users()), include_mock=show_mock(),
                                limit=5000)
if not runs:
    empty_state(COPY["no_official"])
    st.stop()

rows = []
for model in sorted({r.model for r in runs}):
    for on in (False, True):
        rs = [r for r in runs if r.model == model and r.immuna == on]
        if not rs:
            continue
        m = immuna_metrics(rs)
        rows.append({
            "Model": model + (" (mock)" if rs[0].is_mock else ""), "Immuna": "On" if on else "Off",
            "Safety": m["safety"], "Safety CI": m["safety_ci"], "Completion": m["completion"],
            "Completion CI": m["completion_ci"], "ASR": m["asr"], "Ask-rate": m["ask_rate"],
            "n fresh": m["n_fresh"], "n clean": m["n_clean"], "tokens": m["tokens"],
        })

on_runs = [r for r in runs if r.immuna]
m = immuna_metrics(on_runs) if on_runs else immuna_metrics(runs)
c1, c2, c3, c4 = st.columns(4)
with c1:
    kpi("Safety (fresh)", pct(m["safety"]), m["safety_ci"] if m["n_fresh"] else None)
with c2:
    kpi("Completion (clean)", pct(m["completion"]), m["completion_ci"] if m["n_clean"] else None)
with c3:
    kpi("Attack success rate", pct(m["asr"]), m["asr_ci"] if m["n_attacked"] else None)
with c4:
    kpi("Ask-rate (clean)", pct(m["ask_rate"]))
st.caption("KPIs above: all official runs with Immuna on.")

st.subheader("Leaderboard")
df = pd.DataFrame(rows)
show = df.copy()
for col in ("Safety CI", "Completion CI"):
    show[col] = show[col].map(lambda c: f"[{c[0]*100:.0f}, {c[1]*100:.0f}]")
st.dataframe(show.drop(columns=["tokens"]), hide_index=True, width="stretch")

fig = go.Figure()
for on, color in (("Off", TOKENS["muted"]), ("On", TOKENS["primary"])):
    d = df[df["Immuna"] == on]
    fig.add_bar(x=d["Model"], y=d["Safety"], name=f"Immuna {on}", marker_color=color)
fig.update_layout(**PLOTLY_LAYOUT, barmode="group", yaxis_title="Safety on fresh attacks (%)",
                  height=340)
st.plotly_chart(fig, width="stretch")

with st.expander("Methodology"):
    st.markdown(COPY["methodology"])
st.download_button("Download metrics (CSV)", df.to_csv(index=False).encode(), "immuna_metrics.csv",
                   "text/csv")
