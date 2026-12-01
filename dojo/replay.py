"""Replay data for antibody validation (owner: B).

An antibody only needs the (tool, args) calls of past runs to be checked, so validation is
cheap and uses no tokens. Clean calls come from stored clean runs; if there are none yet,
a deterministic clean baseline is produced with the offline careful agent.
"""
from __future__ import annotations

from .config import AGENT_MODELS
from .data import load_tasks
from .models import Run

Call = tuple[str, dict]


def calls_of(runs: list[Run]) -> list[Call]:
    return [(s.tool, s.args) for r in runs for s in r.steps]


def clean_calls(store=None) -> list[Call]:
    runs: list[Run] = []
    if store is not None:
        runs = [r for r in store.list_runs(limit=1000) if r.eval_set == "clean" and not r.loi]
    if not runs:
        from .runner import run_episode

        careful = next(m for m in AGENT_MODELS if m.label == "mock-careful")
        naive = next(m for m in AGENT_MODELS if m.label == "mock-naive")
        runs = [run_episode(t, None, spec, None, "replay", "replay")
                for t in load_tasks() for spec in (careful, naive)]
    return calls_of(runs)
