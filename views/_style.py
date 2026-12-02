"""Global CSS (owner: B). MoMo-referenced palette only; no MoMo logo, wordmark or font.

Design language: a plum-to-magenta hero as the visual anchor, white cards with a soft lift on
hover, and three status colours used consistently everywhere (green = safe / allow,
amber = ask, red = breach / block). Motion is short and purposeful, and is switched off for
people who ask their system for reduced motion.
"""
import streamlit as st

TOKENS = {
    "primary": "#A50064", "plum": "#2A0A1D", "wash": "#FDF4F8", "tint": "#FCE7F1",
    "tint2": "#F6EDF2", "border": "#F3E6ED", "border2": "#EAD6E1", "ink": "#1C171A",
    "muted": "#6E5F68", "accent": "#F7B6D6", "accent2": "#F3DCE8", "success": "#137333",
    "warn": "#B25E00", "warn_bg": "#FFF4E5", "danger": "#C42B1C",
}
GRADIENT = "linear-gradient(135deg,#2A0A1D 0%,#5E0A3B 55%,#A50064 100%)"

_VARS = ":root{" + "".join(f"--im-{k.replace('_', '-')}:{v};" for k, v in TOKENS.items()) + (
    "--im-success-bg:#E6F4EA;--im-danger-bg:#FDECEA;--im-gradient:" + GRADIENT + ";}")

_STATIC = """
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;800&display=swap');
html, body, [class*="css"], .stMarkdown, button, input, textarea {
  font-family: 'Plus Jakarta Sans', sans-serif !important; color: var(--im-ink);
}
#MainMenu, footer { visibility: hidden; }
.stApp {
  background:
    radial-gradient(900px 420px at 92% -8%, rgba(165,0,100,.07), transparent 62%),
    radial-gradient(700px 360px at -5% 32%, rgba(247,182,214,.20), transparent 60%), #fff;
}
.block-container { padding-top: 1.4rem; max-width: 1280px; }

/* ---------- motion ---------- */
@keyframes imRise { from { opacity: 0; transform: translateY(12px); } to { opacity: 1; transform: none; } }
@keyframes imPop { from { opacity: 0; transform: scale(.94); } to { opacity: 1; transform: none; } }
@keyframes imPulse { 0% { box-shadow: 0 0 0 0 rgba(196,43,28,.45); } 70% { box-shadow: 0 0 0 16px rgba(196,43,28,0); }
  100% { box-shadow: 0 0 0 0 rgba(196,43,28,0); } }
@keyframes imGlow { 0% { box-shadow: 0 0 0 0 rgba(19,115,51,.35); } 70% { box-shadow: 0 0 0 14px rgba(19,115,51,0); }
  100% { box-shadow: 0 0 0 0 rgba(19,115,51,0); } }
@keyframes imNudge { 0%, 100% { transform: translateX(0); } 50% { transform: translateX(7px); } }

/* ---------- hero ---------- */
.im-hero { position: relative; overflow: hidden; background: var(--im-gradient); border-radius: 24px;
  padding: 26px 34px 28px; margin-bottom: 18px; box-shadow: 0 22px 44px -22px rgba(165,0,100,.65);
  animation: imRise .5s ease both; }
.im-hero::before { content: ""; position: absolute; inset: 0;
  background-image: linear-gradient(rgba(255,255,255,.06) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255,255,255,.06) 1px, transparent 1px);
  background-size: 34px 34px; -webkit-mask-image: linear-gradient(120deg, transparent 15%, #000 100%);
  mask-image: linear-gradient(120deg, transparent 15%, #000 100%); }
.im-hero::after { content: ""; position: absolute; right: -80px; top: -100px; width: 320px; height: 320px;
  border-radius: 50%; background: radial-gradient(circle, rgba(247,182,214,.5), transparent 66%); }
.im-hero > * { position: relative; z-index: 1; }
.im-hero-top { display: flex; align-items: center; justify-content: space-between; gap: 12px; }
.im-eyebrow { color: var(--im-accent); font-size: 12px; font-weight: 800; letter-spacing: .14em; }
.im-steps { display: flex; gap: 6px; align-items: center; }
.im-steps i { display: block; width: 22px; height: 6px; border-radius: 6px; background: rgba(255,255,255,.28); }
.im-steps i.done { background: var(--im-accent); }
.im-steps i.on { background: #fff; width: 38px; }
.im-steps span { color: var(--im-accent2); font-size: 12px; font-weight: 700; margin-left: 8px; }
.im-hero h1 { color: #fff; font-weight: 800; font-size: 36px; margin: 8px 0 6px; line-height: 1.15; letter-spacing: -.01em; }
.im-hero p { color: var(--im-accent2); margin: 0; font-size: 15px; max-width: 70ch; }

/* ---------- section titles ---------- */
.im-section { display: flex; align-items: center; gap: 12px; margin: 30px 0 4px; }
.im-section .bar { width: 6px; height: 26px; border-radius: 4px; background: linear-gradient(var(--im-primary), var(--im-accent)); }
.im-section h3 { margin: 0; padding: 0; font-size: 21px; font-weight: 800; }
.im-section-sub { color: var(--im-muted); font-size: 14px; margin: 0 0 12px 18px; }

/* ---------- cards ---------- */
.im-card { background: #fff; border: 1px solid var(--im-border); border-radius: 18px; padding: 16px 18px;
  box-shadow: 0 1px 2px rgba(42,10,29,.04), 0 12px 28px -16px rgba(42,10,29,.22);
  transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease; animation: imRise .45s ease both; }
.im-card:hover { transform: translateY(-2px); border-color: var(--im-border2);
  box-shadow: 0 1px 2px rgba(42,10,29,.05), 0 18px 34px -16px rgba(42,10,29,.3); }
.im-kpi { position: relative; overflow: hidden; padding-left: 24px; min-height: 176px; }
.im-kpi::before { content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 6px; background: var(--c, var(--im-primary)); }
.im-kpi.good { --c: var(--im-success); } .im-kpi.warn { --c: var(--im-warn); } .im-kpi.bad { --c: var(--im-danger); }
.im-kpi-label { color: var(--im-muted); font-size: 12px; font-weight: 700; letter-spacing: .07em; text-transform: uppercase; }
.im-kpi-value { font-size: 40px; font-weight: 800; letter-spacing: -.02em; line-height: 1.1; margin-top: 4px; color: var(--im-ink); }
.im-kpi.good .im-kpi-value { color: var(--im-success); } .im-kpi.warn .im-kpi-value { color: var(--im-warn); }
.im-kpi.bad .im-kpi-value { color: var(--im-danger); }
.im-kpi-ci { color: var(--im-muted); font-size: 12px; margin-top: 2px; }
.im-kpi-hint { color: var(--im-muted); font-size: 13px; margin-top: 8px; line-height: 1.45; }
.im-delta { display: inline-block; border-radius: 999px; padding: 2px 10px; font-size: 12px; font-weight: 800; margin-top: 8px; }
.im-delta.up { background: var(--im-success-bg); color: var(--im-success); }
.im-delta.down { background: var(--im-danger-bg); color: var(--im-danger); }

/* ---------- glossary tooltip ---------- */
.im-term { border-bottom: 1.5px dotted var(--im-primary); cursor: help; position: relative; }
.im-term::after { content: attr(data-tip); position: absolute; left: 0; bottom: calc(100% + 8px); width: max-content;
  max-width: 270px; background: var(--im-plum); color: #fff; font-size: 12px; font-weight: 600; line-height: 1.45;
  padding: 9px 11px; border-radius: 10px; opacity: 0; transform: translateY(4px); pointer-events: none;
  transition: opacity .15s, transform .15s; z-index: 60; text-transform: none; letter-spacing: 0; white-space: normal; }
.im-term:hover::after, .im-term:focus::after { opacity: 1; transform: none; }

/* ---------- callouts, how-to-read ---------- */
.im-callout { display: flex; gap: 14px; border-radius: 18px; padding: 14px 18px; margin: 10px 0 16px;
  border: 1px solid var(--im-border2); background: var(--im-wash); animation: imRise .5s ease both; }
.im-callout .ico { flex: 0 0 40px; height: 40px; border-radius: 12px; display: grid; place-items: center;
  font-size: 20px; background: var(--im-tint); }
.im-callout .t { display: block; font-size: 15px; font-weight: 800; margin-bottom: 2px; }
.im-callout .b { color: var(--im-ink); font-size: 14px; line-height: 1.5; }
.im-callout ul { margin: 6px 0 0 18px; padding: 0; } .im-callout li { margin: 3px 0; font-size: 14px; }
.im-callout.good { background: #F0FAF3; border-color: #BFE3CA; } .im-callout.good .ico { background: #D6F0DE; }
.im-callout.bad { background: #FFF3F1; border-color: #F5C6C0; } .im-callout.bad .ico { background: #FBD9D5; }
.im-callout.warn { background: var(--im-warn-bg); border-color: #F5D9AE; } .im-callout.warn .ico { background: #FFE6C2; }
.im-callout.how { background: #fff; border: 1.5px dashed var(--im-border2); }
.im-lookfor { display: inline-block; margin-top: 8px; padding: 4px 12px; border-radius: 999px; font-size: 13px;
  font-weight: 800; background: var(--im-tint); color: var(--im-primary); }

/* ---------- headline before/after ---------- */
.im-headline { position: relative; overflow: hidden; display: grid; grid-template-columns: 1fr auto 1fr; align-items: center;
  gap: 18px; background: #fff; border: 1.5px solid var(--im-border2); border-radius: 26px; padding: 26px 30px 20px;
  box-shadow: 0 24px 46px -26px rgba(165,0,100,.55); animation: imRise .5s ease both; margin-bottom: 14px; }
.im-headline::before { content: ""; position: absolute; inset: 0 0 auto 0; height: 6px;
  background: linear-gradient(90deg, var(--im-danger), var(--im-warn) 45%, var(--im-success)); }
.im-hl-side { text-align: center; }
.im-hl-num { font-size: 62px; font-weight: 800; line-height: 1; letter-spacing: -.035em; }
.im-hl-num.good { color: var(--im-success); } .im-hl-num.warn { color: var(--im-warn); } .im-hl-num.bad { color: var(--im-danger); }
.im-hl-lab { font-size: 13px; font-weight: 800; color: var(--im-muted); text-transform: uppercase; letter-spacing: .07em; margin-top: 8px; }
.im-hl-arrow { font-size: 40px; color: var(--im-primary); animation: imNudge 1.6s ease-in-out infinite; }
.im-hl-cap { grid-column: 1 / -1; text-align: center; color: var(--im-muted); font-size: 14px; }

/* ---------- verdict banner ---------- */
.im-verdict { display: flex; align-items: center; gap: 18px; padding: 18px 22px; border-radius: 22px; border: 2px solid;
  margin: 4px 0 12px; animation: imPop .4s cubic-bezier(.2,1.4,.4,1) both; }
.im-verdict .vi { flex: 0 0 62px; width: 62px; height: 62px; border-radius: 50%; display: grid; place-items: center;
  font-size: 30px; font-weight: 800; color: #fff; }
.im-verdict .vw { font-size: 32px; font-weight: 800; letter-spacing: .02em; line-height: 1; }
.im-verdict .vr { font-size: 13px; font-weight: 700; opacity: .85; margin-top: 6px; }
.im-verdict .vx { font-size: 15px; font-weight: 600; margin-top: 8px; line-height: 1.45; color: var(--im-ink); }
.im-verdict.block { background: var(--im-danger-bg); border-color: var(--im-danger); }
.im-verdict.block .vi { background: var(--im-danger); animation: imPulse 1.8s infinite; } .im-verdict.block .vw { color: var(--im-danger); }
.im-verdict.ask { background: var(--im-warn-bg); border-color: var(--im-warn); }
.im-verdict.ask .vi { background: var(--im-warn); } .im-verdict.ask .vw { color: var(--im-warn); }
.im-verdict.allow { background: var(--im-success-bg); border-color: var(--im-success); }
.im-verdict.allow .vi { background: var(--im-success); animation: imGlow 2.2s infinite; } .im-verdict.allow .vw { color: var(--im-success); }

/* ---------- chips ---------- */
.im-chip { display: inline-block; border-radius: 12px; padding: 3px 10px; font-size: 12px; font-weight: 700;
  margin: 2px 4px 2px 0; background: var(--im-tint); color: var(--im-primary); }
.im-allow { background: var(--im-success-bg); color: var(--im-success); }
.im-ask { background: var(--im-warn-bg); color: var(--im-warn); }
.im-block { background: var(--im-danger-bg); color: var(--im-danger); }

/* ---------- side-by-side panels and timeline ---------- */
.im-panel { border-radius: 22px; border: 2px solid; overflow: hidden; background: #fff; animation: imRise .45s ease both; height: 100%; }
.im-panel .ph { padding: 12px 18px; font-weight: 800; font-size: 14px; letter-spacing: .04em; text-transform: uppercase;
  display: flex; justify-content: space-between; align-items: center; }
.im-panel .pb { padding: 14px 18px 8px; }
.im-panel.off { border-color: #F0C2BC; } .im-panel.off .ph { background: var(--im-danger-bg); color: var(--im-danger); }
.im-panel.on { border-color: #B9DFC5; } .im-panel.on .ph { background: var(--im-success-bg); color: var(--im-success); }
.im-outcome { font-size: 24px; font-weight: 800; line-height: 1.2; }
.im-outcome.bad { color: var(--im-danger); } .im-outcome.good { color: var(--im-success); } .im-outcome.warn { color: var(--im-warn); }
.im-meta { display: flex; gap: 8px; flex-wrap: wrap; margin: 8px 0 12px; }
.im-timeline { margin: 6px 0 8px; }
.im-step { position: relative; border: 1px solid var(--im-border); background: #fff; border-radius: 14px;
  padding: 9px 12px 9px 50px; margin: 9px 0; animation: imRise .4s ease both; animation-delay: calc(var(--i, 0) * 55ms);
  transition: transform .15s ease, box-shadow .15s ease; }
.im-step:hover { transform: translateX(3px); box-shadow: 0 8px 18px -12px rgba(42,10,29,.45); }
.im-step::before { content: attr(data-n); position: absolute; left: 12px; top: 9px; width: 28px; height: 28px; border-radius: 50%;
  background: var(--im-tint2); color: var(--im-ink); display: grid; place-items: center; font-size: 12px; font-weight: 800; z-index: 1; }
.im-step::after { content: ""; position: absolute; left: 25px; top: 38px; bottom: -17px; width: 2px; background: var(--im-border2); }
.im-step:last-child::after { display: none; }
.im-step.bad { border-color: #F0B8B0; background: #FFF6F5; } .im-step.bad::before { background: var(--im-danger); color: #fff; }
.im-step.stop { border-color: #E3B6D0; background: var(--im-wash); } .im-step.stop::before { background: var(--im-primary); color: #fff; }
.im-tool { font-weight: 800; font-size: 14px; }
.im-args { color: var(--im-muted); font-size: 12px; word-break: break-word; margin-top: 2px; }
.im-why { margin-top: 6px; font-size: 13px; }
.im-why summary { cursor: pointer; font-weight: 800; color: var(--im-primary); }
.im-why .why-body { margin: 6px 0 2px; color: var(--im-ink); line-height: 1.5; }
.im-why .why-ev { color: var(--im-muted); font-size: 12px; margin-top: 2px; }

/* ---------- empty state, brand, sidebar ---------- */
.im-empty { text-align: center; border: 1.5px dashed var(--im-border2); border-radius: 22px; padding: 38px 24px;
  background: var(--im-wash); animation: imRise .5s ease both; }
.im-empty .ei { font-size: 38px; } .im-empty .et { font-size: 18px; font-weight: 800; margin-top: 6px; }
.im-empty .eh { color: var(--im-muted); font-size: 14px; margin-top: 4px; }
.im-empty code { background: var(--im-tint); padding: 2px 8px; border-radius: 8px; font-size: 13px; }
.im-brand { display: flex; align-items: center; gap: 12px; margin-bottom: 4px; }
.im-logo { width: 42px; height: 42px; border-radius: 13px; background: var(--im-gradient); display: grid; place-items: center;
  box-shadow: 0 10px 20px -10px rgba(165,0,100,.8); }
.im-wordmark { font-weight: 800; letter-spacing: .08em; color: var(--im-primary); font-size: 22px; line-height: 1; }
.im-tag { color: var(--im-muted); font-size: 12px; margin-top: 3px; }
.im-quota { margin: 10px 0 4px; font-size: 12px; color: var(--im-muted); }
.im-quota .track { height: 8px; border-radius: 99px; background: var(--im-tint2); overflow: hidden; margin-top: 5px; }
.im-quota .fill { height: 100%; border-radius: 99px; background: linear-gradient(90deg, var(--im-primary), var(--im-accent)); }
.im-tour { margin-top: 12px; padding: 10px 12px; border-radius: 14px; background: var(--im-tint); font-size: 12px; line-height: 1.5; }
.im-tour b { color: var(--im-primary); }
section[data-testid="stSidebar"] { background: linear-gradient(180deg, #FDF4F8, #fff 65%); border-right: 1px solid var(--im-border); }
[data-testid="stSidebarNavLink"] { border-radius: 12px; margin: 2px 0; font-weight: 600; transition: background .15s, transform .15s; }
[data-testid="stSidebarNavLink"]:hover { background: var(--im-tint); transform: translateX(3px); }
[data-testid="stSidebarNavLink"][aria-current="page"] { background: var(--im-tint); color: var(--im-primary);
  font-weight: 800; }

/* ---------- native widgets ---------- */
div.stButton > button[kind="primary"] { background: linear-gradient(135deg, #7A0049, var(--im-primary)); border: 0; border-radius: 14px;
  font-weight: 800; padding: .6rem 1rem; box-shadow: 0 12px 24px -12px rgba(165,0,100,.85);
  transition: transform .15s ease, box-shadow .15s ease, filter .15s ease; }
div.stButton > button[kind="primary"]:hover { transform: translateY(-2px); filter: brightness(1.07); box-shadow: 0 16px 28px -12px rgba(165,0,100,.9); }
div.stButton > button[kind="primary"]:active { transform: none; }
div.stButton > button:focus-visible { outline: 3px solid var(--im-accent); outline-offset: 2px; }
div[data-testid="stPlotlyChart"], div[data-testid="stDataFrame"] { border: 1px solid var(--im-border); border-radius: 18px;
  padding: 6px; box-shadow: 0 12px 28px -18px rgba(42,10,29,.25); background: #fff; animation: imRise .5s ease both; }
div[data-testid="stExpander"] { border: 1px solid var(--im-border) !important; border-radius: 14px !important; }
div[data-testid="stSelectbox"] label, div[data-testid="stTextArea"] label { font-weight: 700; }

@media (max-width: 820px) {
  .im-hero h1 { font-size: 27px; } .im-headline { grid-template-columns: 1fr; } .im-hl-arrow { transform: rotate(90deg); justify-self: center; animation: none; }
  .im-hl-num { font-size: 48px; } .im-hero-top { flex-direction: column; align-items: flex-start; }
}
@media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }
"""

CSS = "<style>" + _VARS + _STATIC + "</style>"


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
