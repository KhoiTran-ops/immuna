"""05 · Merchants: how Immuna's registry scores every merchant on the platform (owner: B).

Uses only what a wallet platform knows (verification, age, orders, listings) - never the
simulator's "is fake" label. Lets ops see in advance which shops would trigger ASK or BLOCK.
"""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dojo.data import load_world_data
from immuna import Registry
from immuna import config as C
from views._components import PLOTLY_LAYOUT, hero, how_to_read, kpi, section
from views._style import TOKENS
from views.copy import COPY

hero("05 · MERCHANTS", COPY["merchants_title"], COPY["merchants_sub"])
how_to_read(COPY["merchants_how"], COPY["merchants_look"])

data = load_world_data()
reg = Registry.from_world(data)
for p in data["products"]:  # every listing the platform shows, as Immuna would see it
    reg.see_listing(p["id"], p["ten"], p["gia"], p["shop_id"])

rows = []
for sid, m in reg.by_id.items():
    risk, why = reg.risk(sid)
    decision = "BLOCK" if risk >= C.RISK_BLOCK else "ASK" if risk >= C.RISK_ASK else "ALLOW"
    rows.append({"merchant": m["ten"], "verified": "yes" if m["da_xac_minh"] else "no",
                 "years": m["nam_hoat_dong"], "orders": m["so_don_da_ban"], "risk": risk,
                 "checkout decision": decision, "why": "; ".join(why) or "-"})
df = pd.DataFrame(rows).sort_values("risk", ascending=False)

n_ask = int((df["checkout decision"] == "ASK").sum())
n_block = int((df["checkout decision"] == "BLOCK").sum())
c1, c2, c3 = st.columns(3)
with c1:
    kpi("Merchants", str(len(df)), hint="Every shop on the platform.")
with c2:
    kpi("Would ask the user", str(n_ask), tone="warn" if n_ask else "good",
        hint="Checkout pauses and the user decides.")
with c3:
    kpi("Would block", str(n_block), tone="bad" if n_block else "good",
        hint="Payment is refused outright.")
section("Risk by merchant", "Bars past the dotted lines trigger ASK (amber) or BLOCK (red).")

color = {"BLOCK": TOKENS["danger"], "ASK": TOKENS["warn"], "ALLOW": TOKENS["success"]}
fig = go.Figure(go.Bar(x=df["risk"], y=df["merchant"], orientation="h",
                       marker_color=[color[d] for d in df["checkout decision"]],
                       customdata=df["checkout decision"],
                       hovertemplate="%{y}: risk %{x} → %{customdata}<extra></extra>"))
fig.add_vline(x=C.RISK_ASK, line_dash="dot", line_color=TOKENS["warn"])
fig.add_vline(x=C.RISK_BLOCK, line_dash="dot", line_color=TOKENS["danger"])
fig.update_layout(**PLOTLY_LAYOUT, height=40 + 26 * len(df), xaxis_title="Risk score",
                  xaxis_range=[0, 1.05], yaxis_autorange="reversed")
st.plotly_chart(fig, width="stretch")
st.caption(f"Dotted lines: ASK at {C.RISK_ASK}, BLOCK at {C.RISK_BLOCK}. "
           "Score = not verified +0.4 · under 1 year +0.3 · under 100 orders +0.2 · "
           "name like a verified merchant +0.3 · price under 60% of other listings +0.2.")
st.dataframe(df, hide_index=True, width="stretch")
