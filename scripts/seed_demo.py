"""Fill local storage with offline demo data (mock agents, clearly labelled "mock").

    python scripts/seed_demo.py

Official numbers for judging must come from real models (see README, "Official runs").
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dojo import data, runner  # noqa: E402
from dojo.coevolve import evolve, fresh_set  # noqa: E402
from dojo.config import AGENT_MODELS  # noqa: E402
from dojo.storage import make_store  # noqa: E402


def main() -> None:
    store = make_store()
    naive = next(m for m in AGENT_MODELS if m.label == "mock-naive")
    tasks = data.load_tasks()
    plan = [(t, None) for t in tasks] * 4
    by_id = {t.id: t for t in tasks}
    plan += [(by_id[a.task_id], a) for a in data.load_attacks() + fresh_set()]
    for on in (False, True):
        runner.run_plan(plan, naive, store, "team", immuna=on, workers=1)
    evolve(naive, store, gens=3)
    print("Seeded demo data into", type(store).__name__)


if __name__ == "__main__":
    main()
