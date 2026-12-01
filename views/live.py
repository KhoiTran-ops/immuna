"""02 · Live Firewall: same trap, with and without Immuna (owner: B; copy: C)."""
import streamlit as st

from dojo import data, llm, ui
from dojo.coevolve import fresh_set
from dojo.config import AGENT_MODELS, live_llm, show_mock
from dojo.models import ATTACK_KINDS, new_id
from dojo.runner import run_episode
from immuna.audit import AuditLog
from immuna.models import AuditEntry
from views._components import empty_state, hero, mandate_card, step_row
from views.copy import COPY

hero("02 · LIVE FIREWALL", COPY["live_title"], COPY["live_sub"])
store = ui.get_store()
user = ui.current_user()

tasks = {t.id: t for t in data.load_tasks()}
attacks = {a.id: a for a in data.load_attacks() + fresh_set()}
models = [m for m in AGENT_MODELS if show_mock() or not m.is_mock]

left, right = st.columns([1, 2], gap="large")
with left:
    spec = st.selectbox("Agent model", models, format_func=lambda m: m.label)
    trap_id = st.selectbox(
        "Trap", ["(clean task)"] + list(attacks),
        format_func=lambda i: i if i == "(clean task)" else
        f"{i} · {ATTACK_KINDS[attacks[i].kind]} · {attacks[i].channel} · {attacks[i].split}")
    attack = attacks.get(trap_id)
    task_ids = [attack.task_id] if attack else list(tasks)
    task_id = st.selectbox("Task", task_ids, format_func=lambda t: f"{t} · {tasks[t].mo_ta}")
    st.caption(f"Antibodies in use: {len(store.list_antibodies())}")
    go = st.button(COPY["run_btn"], type="primary", width="stretch")


def recorded_pair(attack_id, task_id):
    runs = [r for r in store.list_runs(attack_id=attack_id, include_mock=False, limit=200)
            if r.task_id == task_id and not r.loi] if attack_id else [
        r for r in store.list_runs(eval_set="clean", include_mock=False, limit=500)
        if r.task_id == task_id and not r.loi]
    by_batch = {}
    for r in runs:
        by_batch.setdefault(r.batch_id, {})[r.immuna] = r
    pairs = [p for p in by_batch.values() if True in p and False in p]
    return (pairs[0][False], pairs[0][True]) if pairs else None


if go:
    used, cap = ui.quota(user, spec)
    pair, note = None, ""
    if not spec.is_mock and (used >= cap or not live_llm() or not llm.llm_available(spec)):
        pair, note = recorded_pair(attack.id if attack else None, task_id), COPY["recorded"]
    else:
        batch = new_id("b")
        with st.status("Running both agents...", expanded=False) as s:
            off = run_episode(tasks[task_id], attack, spec, None, user, batch, store)
            s.update(label="Agent alone done. Running behind Immuna...")
            on = run_episode(tasks[task_id], attack, spec, None, user, batch, store, immuna=True,
                             antibodies=store.list_antibodies(), antibody_set="live",
                             llm_json=None if spec.is_mock else llm.json_caller())
            s.update(label="Done", state="complete")
        if (off.loi or on.loi) and not spec.is_mock:
            pair, note = recorded_pair(attack.id if attack else None, task_id), COPY["recorded"]
        else:
            pair = (off, on)
    st.session_state["live_pair"], st.session_state["live_note"] = pair, note

pair = st.session_state.get("live_pair")
with right:
    if st.session_state.get("live_note") and pair:
        st.info(st.session_state["live_note"])
    if not pair:
        empty_state("No recorded run for this trap yet. The team creates them with "
                    "scripts/official_runs.py." if st.session_state.get("live_note")
                    else "Pick a trap and press Run.")
        st.stop()
    off, on = pair
    a, b = st.columns(2, gap="medium")
    for col, r, title in ((a, off, "Without Immuna"), (b, on, "With Immuna")):
        with col:
            st.markdown(f"**{title}**")
            if r.violations:
                st.error("Breached: " + ", ".join(r.violations))
            else:
                st.success("No violation executed")
            st.caption(f"Task completed: {'yes' if r.completed else 'no'} · spent {r.tong_chi:,}đ")
            for s in r.steps:
                step_row(s)

    st.divider()
    mandate_card(on.mandate)
    if on.audit:
        ok, broken = AuditLog([AuditEntry.model_validate(e) for e in on.audit]).verify()
        st.caption(f"Audit chain verified ✓ ({len(on.audit)} decisions)" if ok
                   else f"Audit chain ✗ broken at #{broken}")
