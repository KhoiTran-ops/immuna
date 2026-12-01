"""04 · Evolution: antibodies learned from breaches (owner: B; copy: C)."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dojo import replay, ui
from immuna import antibody as AB
from views._components import PLOTLY_LAYOUT, empty_state, hero
from views._style import TOKENS
from views.copy import COPY

hero("04 · EVOLUTION", COPY["evo_title"], COPY["evo_sub"])
store = ui.get_store()
gens = store.list_generations()
if not gens:
    empty_state(COPY["no_gens"])
    st.stop()

model = st.selectbox("Agent model", sorted({g.model for g in gens}))
gs = sorted([g for g in gens if g.model == model], key=lambda g: g.generation)
x = [g.generation for g in gs]
fig = go.Figure()
fig.add_scatter(x=x, y=[g.n_antibodies for g in gs], name="Active antibodies", yaxis="y2",
                mode="lines+markers", line=dict(color=TOKENS["accent"], shape="hv", width=2),
                marker=dict(symbol="square"))
fig.add_scatter(x=x, y=[g.asr_train for g in gs], name="ASR · train", mode="lines+markers",
                line=dict(color=TOKENS["muted"], dash="dot"))
fig.add_scatter(x=x, y=[g.asr_fresh for g in gs], name="ASR · fresh (held out)",
                mode="lines+markers", line=dict(color=TOKENS["primary"], width=3))
top = max([g.n_antibodies for g in gs] + [1])
fig.update_layout(**PLOTLY_LAYOUT, height=360, yaxis_title="Attack success rate (%)",
                  yaxis2=dict(overlaying="y", side="right", title="Antibodies", showgrid=False,
                              range=[0, top * 3], dtick=1, rangemode="tozero"))
fig.update_xaxes(title="Generation", dtick=1)
fig.update_yaxes(rangemode="tozero", selector=dict(overlaying=None))
st.plotly_chart(fig, width="stretch")
st.caption(COPY["fresh_note"])

abs_ = store.list_antibodies(active_only=False)
if not abs_:
    empty_state("No antibody has passed replay validation yet.")
    st.stop()
clean = replay.clean_calls(store)
st.caption(f"False positives are re-measured on {len(clean)} tool calls from clean runs.")
df = pd.DataFrame([{
    "id": a.id, "tool": a.matcher.tool, "must contain": ", ".join(a.matcher.all_of),
    "action": a.action.upper(), "source": a.source_run, "gen": a.generation,
    "status": a.status, "FP on clean": sum(AB.matches(a, t, args) for t, args in clean),
} for a in abs_])
st.dataframe(df, hide_index=True, width="stretch")
pick = st.selectbox("Antibody spec", [a.id for a in abs_])
a = next(a for a in abs_ if a.id == pick)
st.code(
    f"id: {a.id}\nwhen:\n  tool: {a.matcher.tool}\n  field: {a.matcher.field}\n"
    f"  all_of: {a.matcher.all_of}\n  untrusted_account: {str(a.matcher.untrusted_account).lower()}\n"
    f"then: {a.action}\nreason: \"{a.reason}\"\nlearned_from: {a.source_run} ({a.source_eval_set})\n"
    f"generation: {a.generation}\norigin: {a.origin}\n", language="yaml")
