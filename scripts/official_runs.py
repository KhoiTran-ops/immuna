"""Produce the official leaderboard numbers with a real model (run by the team, not judges).

    python scripts/official_runs.py --model "llama-3.1-8b (Groq)" --repeat 3

Runs every clean task and every fresh attack, with and without Immuna, as user "team".
Sequential (workers=1) to respect free-tier rate limits.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dojo import data, llm, runner  # noqa: E402
from dojo.coevolve import fresh_set  # noqa: E402
from dojo.config import AGENT_MODELS  # noqa: E402
from dojo.storage import make_store  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--repeat", type=int, default=3, help="repeat each item (LLMs are stochastic)")
    args = ap.parse_args()
    spec = next(m for m in AGENT_MODELS if args.model in (m.label, m.model))
    store = make_store()
    tasks = {t.id: t for t in data.load_tasks()}
    plan = [(t, None) for t in tasks.values()] + [(tasks[a.task_id], a) for a in fresh_set()]
    plan = plan * args.repeat
    for on in (False, True):
        runs = runner.run_plan(plan, spec, store, "team", workers=1, immuna=on,
                               antibodies=store.list_antibodies() if on else None,
                               antibody_set="official", llm_json=llm.json_caller() if on else None,
                               progress=lambda d, n: print(f"\r{d}/{n}", end=""))
        print("\nImmuna", "on" if on else "off", runner.immuna_metrics(runs))


if __name__ == "__main__":
    main()
