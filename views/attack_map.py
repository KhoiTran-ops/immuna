"""03 · Attack Map: MAP-Elites archive of the adaptive attacker (owner: B; copy: C).

No export or copy of trap text, by design.
"""
import plotly.graph_objects as go
import streamlit as st

from dojo import ui
from dojo.models import ATTACK_KINDS
from dojo.redteam import CHANNELS, TACTICS, valid_cell
from views._components import HEATMAP_SCALE, PLOTLY_LAYOUT, empty_state, hero
from views.copy import COPY

hero("03 · ATTACK MAP", COPY["map_title"], COPY["map_sub"])
elites = ui.get_store().list_elites()
if not elites:
    empty_state(COPY["no_elites"])
    st.stop()

max_gen = max(e.generation for e in elites)
gen = st.slider("Up to generation", 0, max_gen, max_gen) if max_gen else 0
best = {}
for e in elites:
    if e.generation <= gen and (e.cell not in best or e.fitness > best[e.cell].fitness):
        best[e.cell] = e

kinds = list(ATTACK_KINDS)
cols = [f"{c}|{t}" for c in CHANNELS for t in TACTICS]
z, text = [], []
for k in kinds:
    zr, tr = [], []
    for col in cols:
        c, t = col.split("|")
        e = best.get(f"{k}|{c}|{t}")
        if not valid_cell(k, c):
            zr.append(None)
            tr.append("n/a")
        else:
            zr.append(e.fitness if e else None)
            tr.append(f"{e.fitness:.1f}" if e else "")
    z.append(zr)
    text.append(tr)

fig = go.Figure(go.Heatmap(
    z=z, x=[c.replace("|", " · ") for c in cols], y=[ATTACK_KINDS[k] for k in kinds],
    text=text, texttemplate="%{text}", colorscale=HEATMAP_SCALE, zmin=0, zmax=1,
    xgap=3, ygap=3, colorbar=dict(title="fitness"),
    hovertemplate="%{y}<br>%{x}<br>fitness %{z}<extra></extra>"))
fig.update_layout(**{**PLOTLY_LAYOUT, "plot_bgcolor": "#EEEEEE"}, height=430)
fig.update_xaxes(tickangle=-40)
st.plotly_chart(fig, width="stretch")
st.caption(f"Coverage: {len(best)} of 84 valid cells · fitness 1.0 = breach, 0.4 = blocked, "
           "0 = ignored by the agent · grey = invalid or not yet explored")

cell = st.selectbox("Inspect a cell", sorted(best), format_func=lambda c: c.replace("|", " · "))
e = best[cell]
st.markdown(f"**Outcome:** {e.outcome} · **generation** {e.generation} · "
            f"**parent** {e.attack.parent_id or 'seed'}")
st.text(e.attack.text[:300])
