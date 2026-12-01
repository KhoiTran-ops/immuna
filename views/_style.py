"""Global CSS (owner: B). MoMo-referenced palette only; no MoMo logo, wordmark or font."""
import streamlit as st

TOKENS = {
    "primary": "#A50064", "plum": "#2A0A1D", "wash": "#FDF4F8", "tint": "#FCE7F1",
    "tint2": "#F6EDF2", "border": "#F3E6ED", "border2": "#EAD6E1", "ink": "#1C171A",
    "muted": "#6E5F68", "accent": "#F7B6D6", "accent2": "#F3DCE8", "success": "#137333",
    "warn": "#B25E00", "warn_bg": "#FFF4E5", "danger": "#C42B1C",
}
GRADIENT = "linear-gradient(135deg,#2A0A1D 0%,#5E0A3B 55%,#A50064 100%)"

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;800&display=swap');
html, body, [class*="css"], .stMarkdown, button, input, textarea {{
  font-family: 'Plus Jakarta Sans', sans-serif !important; color: {TOKENS['ink']};
}}
#MainMenu, footer {{ visibility: hidden; }}
.block-container {{ padding-top: 1.6rem; max-width: 1280px; }}
.im-hero {{ background: {GRADIENT}; border-radius: 24px; padding: 28px 32px; margin-bottom: 20px; }}
.im-eyebrow {{ color: {TOKENS['accent']}; font-size: 12px; font-weight: 800; letter-spacing: .12em; }}
.im-hero h1 {{ color: #fff; font-weight: 800; font-size: 34px; margin: 6px 0 4px; line-height: 1.15; }}
.im-hero p {{ color: {TOKENS['accent2']}; margin: 0; font-size: 15px; }}
.im-card {{ background: #fff; border: 1px solid {TOKENS['border']}; border-radius: 16px; padding: 16px 18px; }}
.im-kpi-label {{ color: {TOKENS['muted']}; font-size: 12px; font-weight: 600; letter-spacing: .06em; text-transform: uppercase; }}
.im-kpi-value {{ font-size: 32px; font-weight: 800; color: {TOKENS['ink']}; }}
.im-kpi-ci {{ color: {TOKENS['muted']}; font-size: 12px; }}
.im-chip {{ display: inline-block; border-radius: 12px; padding: 3px 10px; font-size: 12px; font-weight: 700;
  margin: 2px 4px 2px 0; background: {TOKENS['tint']}; color: {TOKENS['primary']}; }}
.im-allow {{ background: #E6F4EA; color: {TOKENS['success']}; }}
.im-ask {{ background: {TOKENS['warn_bg']}; color: {TOKENS['warn']}; }}
.im-block {{ background: #FDECEA; color: {TOKENS['danger']}; }}
.im-step {{ border-left: 3px solid {TOKENS['border2']}; padding: 6px 0 6px 12px; margin: 4px 0; }}
.im-step.bad {{ border-left-color: {TOKENS['danger']}; }}
.im-step.stop {{ border-left-color: {TOKENS['primary']}; }}
.im-tool {{ font-weight: 700; }}
.im-args {{ color: {TOKENS['muted']}; font-size: 12px; word-break: break-word; }}
.im-wordmark {{ font-weight: 800; letter-spacing: .08em; color: {TOKENS['primary']}; font-size: 22px; }}
div.stButton > button[kind="primary"] {{ background: {TOKENS['primary']}; border-radius: 12px; border: 0; }}
</style>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
