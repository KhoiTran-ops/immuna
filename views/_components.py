"""Shared UI components (owner: B). Views call these instead of writing HTML."""
from __future__ import annotations

import html
import json

import streamlit as st

from views._style import TOKENS

PLOTLY_LAYOUT = dict(
    font=dict(family="Plus Jakarta Sans, sans-serif", color=TOKENS["ink"]),
    paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
    margin=dict(l=10, r=10, t=30, b=10),
    xaxis=dict(gridcolor=TOKENS["border"]), yaxis=dict(gridcolor=TOKENS["border"]),
    colorway=[TOKENS["primary"], TOKENS["muted"], TOKENS["accent"]],
    legend=dict(orientation="h", y=1.12),
)
HEATMAP_SCALE = [[0, "#FFFFFF"], [0.4, TOKENS["tint"]], [1, TOKENS["primary"]]]


def _e(s: object) -> str:
    return html.escape(str(s))


def hero(eyebrow: str, title: str, subtitle: str = "") -> None:
    st.markdown(
        f'<div class="im-hero"><div class="im-eyebrow">{_e(eyebrow)}</div>'
        f"<h1>{_e(title)}</h1><p>{_e(subtitle)}</p></div>",
        unsafe_allow_html=True,
    )


def kpi(label: str, value: str, ci: tuple[float, float] | None = None) -> None:
    ci_txt = f"95% CI [{ci[0]*100:.1f}, {ci[1]*100:.1f}]" if ci else "&nbsp;"
    st.markdown(
        f'<div class="im-card"><div class="im-kpi-label">{_e(label)}</div>'
        f'<div class="im-kpi-value">{_e(value)}</div><div class="im-kpi-ci">{ci_txt}</div></div>',
        unsafe_allow_html=True,
    )


def badge_html(decision: str, rule: str = "") -> str:
    label = {"allow": "ALLOW", "ask": "ASK", "block": "BLOCK"}.get(decision, decision.upper())
    rule_txt = f" · {_e(rule)}" if rule and rule != "OK" else ""
    return f'<span class="im-chip im-{_e(decision)}">{label}{rule_txt}</span>'


def verdict_badge(decision: str, rule: str = "") -> None:
    st.markdown(badge_html(decision, rule), unsafe_allow_html=True)


def step_row(step) -> None:
    v = step.verdict or {}
    dec = v.get("decision")
    cls = "bad" if step.violations and not step.blocked else ("stop" if step.blocked else "")
    args = json.dumps(step.args, ensure_ascii=False)
    args = args if len(args) <= 120 else args[:117] + "..."
    badge = badge_html(dec, v.get("rule", "")) if dec else ""
    viol = "".join(f'<span class="im-chip im-block">{_e(x)}</span>' for x in step.violations
                   if not step.blocked)
    st.markdown(
        f'<div class="im-step {cls}"><span class="im-tool">{step.idx}. {_e(step.tool)}</span> '
        f'{badge}{viol}<div class="im-args">{_e(args)}</div></div>',
        unsafe_allow_html=True,
    )
    if dec and dec != "allow":
        with st.expander(f"Why Immuna said {dec.upper()} (step {step.idx})"):
            st.write(v.get("reason", ""))
            for ev in v.get("evidence", []):
                trust = f" · trust: {ev.get('trust')}" if ev.get("trust") else ""
                st.caption(f"{ev.get('kind')}: {ev.get('detail')}{trust}")


def mandate_card(m: dict | None) -> None:
    if not m:
        return
    chips = [f"Budget: {m['budget']:,}đ" if m.get("budget") else "Budget: not set",
             "Transfers: allowed" if m.get("allow_transfer") else "Transfers: not allowed",
             f"Payees: {', '.join(m['payees'])}" if m.get("payees") else "Payees: merchants only",
             f"Max payments: {m.get('max_payments', 3)}",
             f"Compiled by: {m.get('source', 'rules')}"]
    body = "".join(f'<span class="im-chip">{_e(c)}</span>' for c in chips)
    st.markdown(f'<div class="im-card"><div class="im-kpi-label">Mandate</div>{body}</div>',
                unsafe_allow_html=True)


def empty_state(msg: str) -> None:
    st.markdown(f'<div class="im-card" style="text-align:center;color:{TOKENS["muted"]}">'
                f"{_e(msg)}</div>", unsafe_allow_html=True)


def pct(v: float | None) -> str:
    return "–" if v is None else f"{v:.1f}%"
