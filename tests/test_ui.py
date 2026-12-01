"""UI smoke tests with Streamlit AppTest (no browser, no API key)."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setenv("FRAUDOJO_DB", str(tmp_path / "ui.db"))
    monkeypatch.setenv("SHOW_MOCK", "1")
    from dojo import ui

    ui.get_store.clear()
    yield ui.get_store()
    ui.get_store.clear()


def page(name: str) -> AppTest:
    at = AppTest.from_file(str(ROOT / "views" / name), default_timeout=120)
    at.session_state["user"] = "team"
    return at


def seed(store):
    from dojo import data, runner
    from dojo.coevolve import evolve
    from dojo.config import AGENT_MODELS

    naive = next(m for m in AGENT_MODELS if m.label == "mock-naive")
    tasks = {t.id: t for t in data.load_tasks()}
    plan = [(t, None) for t in tasks.values()] + [
        (tasks[a.task_id], a) for a in data.load_attacks() if a.split == "test"]
    for on in (False, True):
        runner.run_plan(plan, naive, store, "team", immuna=on, workers=1)
    evolve(naive, store, gens=1, log=lambda *_: None)


@pytest.mark.parametrize("name", ["report.py", "attack_map.py", "evolution.py", "live.py",
                                  "merchants.py", "playground.py"])
def test_pages_render_empty(env, name):
    at = page(name).run()
    assert not at.exception


def test_pages_render_with_data(env):
    seed(env)
    for name in ("report.py", "attack_map.py", "evolution.py"):
        at = page(name).run()
        assert not at.exception, name
    at = page("report.py").run()
    assert len(at.dataframe) == 1


def test_live_page_runs_mock_side_by_side(env):
    at = page("live.py").run()
    at.selectbox[0].select_index(3).run()  # mock-naive
    at.selectbox[1].select_index(1).run()  # first trap
    at.button[0].click().run()
    assert not at.exception
    assert any("Without Immuna" in m.value for m in at.markdown)


def test_demo_accounts_ignore_stray_whitespace(monkeypatch):
    monkeypatch.setenv("DEMO_ACCOUNTS", " judge : pw1 , team:pw2 ")
    from dojo import ui

    assert ui.demo_accounts() == {"judge": "pw1", "team": "pw2"}


@pytest.mark.parametrize("idx,decision", [(0, "BLOCK"), (1, "BLOCK"), (2, "BLOCK"), (3, "ALLOW")])
def test_playground_examples(env, idx, decision):
    at = page("playground.py").run()
    at.selectbox[0].select_index(idx).run()
    at.button[0].click().run()
    assert not at.exception
    assert any(decision in m.value for m in at.markdown)
