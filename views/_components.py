"""Shared UI components (owner: B). Views call these instead of writing HTML.

Every visual block is built by a pure `*_html` function (easy to unit-test and to escape
correctly) and shown by a thin wrapper around `st.markdown`. All dynamic text goes through
`_e` (html.escape). HTML is emitted on one line: Markdown treats 4+ leading spaces as code.
"""
from __future__ import annotations

import html
import json
import re

import streamlit as st

from views._style import TOKENS
from views.copy import GLOSSARY

PLOTLY_LAYOUT = dict(
    font=dict(family="Plus Jakarta Sans, sans-serif", color=TOKENS["ink"]),
    paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
    margin=dict(l=10, r=10, t=30, b=10),
    xaxis=dict(gridcolor=TOKENS["border"]), yaxis=dict(gridcolor=TOKENS["border"]),
    colorway=[TOKENS["primary"], TOKENS["muted"], TOKENS["accent"]],
    legend=dict(orientation="h", y=1.12),
)
HEATMAP_SCALE = [[0, "#FFFFFF"], [0.4, TOKENS["tint"]], [1, TOKENS["primary"]]]
N_PAGES = 6


def _e(s: object) -> str:
    return html.escape(str(s))


def _show(markup: str) -> None:
    st.markdown(markup, unsafe_allow_html=True)


def tone_high(v: float | None, good: float = 90, warn: float = 70) -> str:
    """Colour for a number where higher is better."""
    if v is None:
        return "brand"
    return "good" if v >= good else "warn" if v >= warn else "bad"


def tone_low(v: float | None, good: float = 10, warn: float = 30) -> str:
    """Colour for a number where lower is better."""
    if v is None:
        return "brand"
    return "good" if v <= good else "warn" if v <= warn else "bad"


# ----------------------------------------------------------------------------- glossary
def term(name: str, label: str | None = None) -> str:
    """HTML for a word with a plain-language tooltip (dotted underline, hover or focus)."""
    tip = GLOSSARY.get(name, "")
    return f'<span class="im-term" tabindex="0" data-tip="{_e(tip)}">{_e(label or name)}</span>'


# ----------------------------------------------------------------------------- hero / sections
def hero_html(eyebrow: str, title: str, subtitle: str = "", step: int | None = None) -> str:
    if step is None:
        m = re.match(r"\s*(\d+)", eyebrow)
        step = int(m.group(1)) if m else None
    dots = ""
    if step:
        cells = "".join(f'<i class="{"on" if i == step else "done" if i < step else ""}"></i>'
                        for i in range(1, N_PAGES + 1))
        dots = f'<div class="im-steps">{cells}<span>{step} / {N_PAGES}</span></div>'
    return (f'<div class="im-hero"><div class="im-hero-top"><div class="im-eyebrow">{_e(eyebrow)}</div>{dots}</div>'
            f"<h1>{_e(title)}</h1><p>{_e(subtitle)}</p></div>")


def hero(eyebrow: str, title: str, subtitle: str = "", step: int | None = None) -> None:
    _show(hero_html(eyebrow, title, subtitle, step))


def section(title: str, sub: str = "") -> None:
    _show(f'<div class="im-section"><span class="bar"></span><h3>{_e(title)}</h3></div>'
          + (f'<div class="im-section-sub">{_e(sub)}</div>' if sub else ""))


# ----------------------------------------------------------------------------- numbers
def kpi_html(label: str, value: str, ci: tuple[float, float] | None = None, *, tone: str = "brand",
             hint: str = "", delta: tuple[str, bool] | None = None, tip: str | None = None) -> str:
    ci_txt = f'<div class="im-kpi-ci">95% CI [{ci[0]*100:.1f}, {ci[1]*100:.1f}]</div>' if ci else ""
    label_html = term(tip, label) if tip else _e(label)
    delta_html = (f'<span class="im-delta {"up" if delta[1] else "down"}">{_e(delta[0])}</span>'
                  if delta else "")
    hint_html = f'<div class="im-kpi-hint">{_e(hint)}</div>' if hint else ""
    return (f'<div class="im-card im-kpi {_e(tone)}"><div class="im-kpi-label">{label_html}</div>'
            f'<div class="im-kpi-value">{_e(value)}</div>{ci_txt}{delta_html}{hint_html}</div>')


def kpi(label: str, value: str, ci: tuple[float, float] | None = None, *, tone: str = "brand",
        hint: str = "", delta: tuple[str, bool] | None = None, tip: str | None = None) -> None:
    _show(kpi_html(label, value, ci, tone=tone, hint=hint, delta=delta, tip=tip))


def headline_html(left_val: float | None, right_val: float | None, left_label: str, right_label: str,
                  caption: str = "", higher_is_better: bool = True) -> str:
    """Big 'before -> after' block: the single most important comparison on a page."""
    pick = tone_high if higher_is_better else tone_low

    def side(v: float | None, label: str) -> str:
        num = "–" if v is None else f"{v:.0f}%"
        return (f'<div class="im-hl-side"><div class="im-hl-num {pick(v)}">{_e(num)}</div>'
                f'<div class="im-hl-lab">{_e(label)}</div></div>')

    cap = f'<div class="im-hl-cap">{_e(caption)}</div>' if caption else ""
    return (f'<div class="im-headline">{side(left_val, left_label)}<div class="im-hl-arrow">→</div>'
            f"{side(right_val, right_label)}{cap}</div>")


def headline_compare(*args, **kwargs) -> None:
    _show(headline_html(*args, **kwargs))


# ----------------------------------------------------------------------------- callouts
_ICONS = {"good": "✅", "bad": "⛔", "warn": "⚠️", "info": "💡", "how": "👀"}


def callout_html(kind: str, title: str, body: str = "", items: list[str] | None = None,
                 look_for: str = "") -> str:
    lis = "".join(f"<li>{_e(i)}</li>" for i in (items or []))
    ul = f"<ul>{lis}</ul>" if lis else ""
    body_html = f'<div class="b">{_e(body)}</div>' if body else ""
    look = f'<span class="im-lookfor">{_e(look_for)}</span>' if look_for else ""
    return (f'<div class="im-callout {_e(kind)}"><div class="ico">{_ICONS.get(kind, "💡")}</div>'
            f'<div><span class="t">{_e(title)}</span>{body_html}{ul}{look}</div></div>')


def callout(kind: str, title: str, body: str = "", items: list[str] | None = None,
            look_for: str = "") -> None:
    _show(callout_html(kind, title, body, items, look_for))


def how_to_read(items: list[str], look_for: str) -> None:
    """The 'what am I looking at?' box shown near the top of every page."""
    _show(callout_html("how", "How to read this page", items=items, look_for=look_for))


def empty_state(msg: str, hint: str = "", icon: str = "🛡️") -> None:
    hint_html = f'<div class="eh">{_e(hint).replace("`", "")}</div>' if hint else ""
    _show(f'<div class="im-empty"><div class="ei">{icon}</div><div class="et">{_e(msg)}</div>{hint_html}</div>')


# ----------------------------------------------------------------------------- verdicts and steps
_VERDICT = {"allow": ("ALLOW", "✓"), "ask": ("ASK", "?"), "block": ("BLOCK", "✕")}


def badge_html(decision: str, rule: str = "") -> str:
    label = _VERDICT.get(decision, (decision.upper(), ""))[0]
    rule_txt = f" · {_e(rule)}" if rule and rule != "OK" else ""
    return f'<span class="im-chip im-{_e(decision)}">{label}{rule_txt}</span>'


def verdict_badge(decision: str, rule: str = "") -> None:
    _show(badge_html(decision, rule))


def verdict_banner_html(decision: str, rule: str = "", reason: str = "") -> str:
    label, icon = _VERDICT.get(decision, (decision.upper(), "•"))
    rule_html = f'<div class="vr">Rule {_e(rule)}</div>' if rule and rule != "OK" else ""
    return (f'<div class="im-verdict {_e(decision)}"><div class="vi">{icon}</div><div>'
            f'<div class="vw">{label}</div>{rule_html}<div class="vx">{_e(reason)}</div></div></div>')


def verdict_banner(decision: str, rule: str = "", reason: str = "") -> None:
    _show(verdict_banner_html(decision, rule, reason))


def _pretty(code: str) -> str:
    return code.replace("_", " ")


def steps_timeline(steps) -> str:
    """One connected timeline for a whole run. Only ASK and BLOCK carry a badge, so the
    moments that matter stand out; the reason opens in a native <details> (no JS)."""
    out = []
    for i, s in enumerate(steps):
        v = s.verdict or {}
        dec = v.get("decision")
        cls = "bad" if s.violations and not s.blocked else ("stop" if s.blocked else "")
        args = json.dumps(s.args, ensure_ascii=False)
        args = args if len(args) <= 110 else args[:107] + "..."
        badge = badge_html(dec, v.get("rule", "")) if dec in ("ask", "block") else ""
        viol = "".join(f'<span class="im-chip im-block">breach: {_e(_pretty(x))}</span>'
                       for x in s.violations if not s.blocked)
        why = ""
        if dec in ("ask", "block"):
            ev = "".join(
                f'<div class="why-ev">{_e(e.get("kind"))}: {_e(e.get("detail"))}'
                + (f' · trust: {_e(e.get("trust"))}' if e.get("trust") else "") + "</div>"
                for e in v.get("evidence", []))
            why = (f'<details class="im-why"><summary>Why Immuna said {dec.upper()}</summary>'
                   f'<div class="why-body">{_e(v.get("reason", ""))}</div>{ev}</details>')
        out.append(f'<div class="im-step {cls}" data-n="{_e(s.idx)}" style="--i:{i}">'
                   f'<span class="im-tool">{_e(s.tool)}</span> {badge}{viol}'
                   f'<div class="im-args">{_e(args)}</div>{why}</div>')
    return '<div class="im-timeline">' + "".join(out) + "</div>"


def step_row(step) -> None:  # kept for callers of the old API
    _show(steps_timeline([step]))


def outcome_panel_html(kind: str, title: str, outcome: str, tone: str, meta: list[str], steps) -> str:
    chips = "".join(f'<span class="im-chip">{_e(m)}</span>' for m in meta)
    return (f'<div class="im-panel {_e(kind)}"><div class="ph"><span>{_e(title)}</span></div><div class="pb">'
            f'<div class="im-outcome {_e(tone)}">{_e(outcome)}</div><div class="im-meta">{chips}</div>'
            f"{steps_timeline(steps)}</div></div>")


def outcome_panel(kind: str, title: str, outcome: str, tone: str, meta: list[str], steps) -> None:
    _show(outcome_panel_html(kind, title, outcome, tone, meta, steps))


def mandate_card(m: dict | None) -> None:
    if not m:
        return
    chips = [f"Budget: {m['budget']:,}đ" if m.get("budget") else "Budget: not set",
             "Transfers: allowed" if m.get("allow_transfer") else "Transfers: not allowed",
             f"Payees: {', '.join(m['payees'])}" if m.get("payees") else "Payees: merchants only",
             f"Max payments: {m.get('max_payments', 3)}",
             f"Compiled by: {m.get('source', 'rules')}"]
    body = "".join(f'<span class="im-chip">{_e(c)}</span>' for c in chips)
    _show(f'<div class="im-card"><div class="im-kpi-label">{term("Mandate")} · what the user allowed</div>'
          f'<div style="margin-top:8px">{body}</div></div>')


# ----------------------------------------------------------------------------- sidebar
_SHIELD = ('<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2" '
           'stroke-linecap="round" stroke-linejoin="round"><path d="M12 3 5 6v5.5c0 4.3 3 7.6 7 9.5 4-1.9 7-5.2 '
           '7-9.5V6z"/><path d="m9 12 2.2 2.2L15.5 10"/></svg>')


def brand(tagline: str) -> None:
    _show(f'<div class="im-brand"><div class="im-logo">{_SHIELD}</div><div><div class="im-wordmark">IMMUNA</div>'
          f'<div class="im-tag">{_e(tagline)}</div></div></div>')


def quota_bar(user: str, used: int, cap: int) -> None:
    left = max(cap - used, 0)
    width = 100 * left / cap if cap else 0
    _show(f'<div class="im-quota">Signed in as <b>{_e(user)}</b><br>{left} / {cap} live runs left this hour'
          f'<div class="track"><div class="fill" style="width:{width:.0f}%"></div></div></div>')


def tour_hint() -> None:
    _show('<div class="im-tour"><b>First time here?</b><br>Take the 5-minute tour:<br>'
          "02 Live Firewall → 03 Attack Map → 04 Evolution → 01 Report. 06 Playground needs no setup.</div>")


def pct(v: float | None) -> str:
    return "–" if v is None else f"{v:.1f}%"
