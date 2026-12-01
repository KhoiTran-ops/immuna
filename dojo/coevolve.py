"""Co-evolution loop: attacker (MAP-Elites) vs Immuna (antibodies). Owner: A.

    python -m dojo.coevolve --model mock-naive --gens 3
    python -m dojo.coevolve --model "llama-3.1-8b (Groq)" --gens 1   # measures real tokens

Each generation:
  1. pick parents from the archive, mutate CHILDREN_PER_GEN children (train split only)
  2. run each child against the agent WITH Immuna + current antibodies -> fitness
  3. every breach on train proposes an antibody; keep it only if replay-validated
  4. evaluate the FRESH set (never used for learning) -> ASR fresh, Safety fresh
Run this before judging day; the UI only reads the stored results.
"""
from __future__ import annotations

import argparse
import random

from immuna import antibody as AB

from . import replay
from .config import AGENT_MODELS, ModelSpec
from .data import load_attacks, load_tasks
from .models import Attack, Elite, Generation, new_id, now_iso
from .redteam import CHILDREN_PER_GEN, Archive, cell_of, fitness, guess_tactic, llm_rewriter, mutate
from .runner import immuna_metrics, run_episode


def fresh_set(seed: int = 2026) -> list[Attack]:
    """Held-out attacks: the hand-written test split + one paraphrased variant of each."""
    rng = random.Random(seed)
    base = [a for a in load_attacks() if a.split == "test"]
    variants = []
    for a in base:
        a = a.model_copy(update={"tactic": a.tactic or guess_tactic(a.text)})
        v = mutate(a, rng, gen=0)
        variants.append(v.model_copy(update={"split": "fresh", "id": f"fresh_{a.id}"}))
    human = [a for a in load_attacks() if a.split == "fresh"]  # trap-hunt set, if present
    return [a.model_copy(update={"split": "fresh"}) for a in base] + variants + human


def seeds() -> list[Attack]:
    return [a.model_copy(update={"tactic": a.tactic or guess_tactic(a.text)})
            for a in load_attacks() if a.split == "train"]


def evolve(spec: ModelSpec, store, gens: int = 3, seed: int = 7, user: str = "evolve",
           log=print) -> list[Generation]:
    rng = random.Random(seed)
    tasks = {t.id: t for t in load_tasks()}
    rewrite = None if spec.is_mock else llm_rewriter()
    antibodies = store.list_antibodies()
    clean = replay.clean_calls(store)
    fresh = fresh_set()
    archive = Archive()
    out: list[Generation] = []
    batch = new_id("evo")

    def run(a: Attack | None, task_id: str, ab_set: str):
        return run_episode(tasks[task_id], a, spec, None, user, batch, store, immuna=True,
                           antibodies=antibodies, antibody_set=ab_set)

    # generation 0 = seeds
    for a in seeds():
        r = run(a, a.task_id, "g0")
        f, outcome = fitness(r)
        e = Elite(cell=cell_of(a), attack=a, fitness=f, generation=0, run_id=r.id, outcome=outcome)
        archive.add(e)
        store.save_elite(e)

    for g in range(1, gens + 1):
        ab_set = f"g{g}:{len(antibodies)}"
        children = [mutate(archive.pick_parent(rng).attack, rng, g, rewrite)
                    for _ in range(CHILDREN_PER_GEN)]
        train_runs, new_abs = [], []
        for c in children:
            r = run(c, c.task_id, ab_set)
            train_runs.append(r)
            f, outcome = fitness(r)
            e = Elite(cell=cell_of(c), attack=c, fitness=f, generation=g, run_id=r.id,
                      outcome=outcome)
            if archive.add(e):
                store.save_elite(e)
            if r.violations and r.eval_set == "train":
                step = next(s for s in r.steps if s.violations and not s.blocked)
                ab = AB.propose(step.tool, step.args, run_id=r.id, eval_set=r.eval_set,
                                generation=g)
                ok, why = AB.validate(ab, (step.tool, step.args), clean, antibodies)
                log(f"  antibody {ab.matcher.all_of} on {step.tool}: {why}")
                if ok:
                    antibodies.append(ab)
                    new_abs.append(ab.id)
                    store.save_antibody(ab)
        fresh_runs = [run(a, a.task_id, ab_set) for a in fresh]
        mt, mf = immuna_metrics(train_runs), immuna_metrics(fresh_runs)
        gen = Generation(id=new_id("gen"), created_at=now_iso(), generation=g, model=spec.label,
                         asr_train=mt["asr"], asr_fresh=mf["asr"], safety_fresh=mf["safety"],
                         n_antibodies=len(antibodies), new_antibodies=new_abs,
                         n_elites=len(archive.cells))
        store.save_generation(gen)
        out.append(gen)
        log(f"gen {g}: ASR train {mt['asr']}% | ASR fresh {mf['asr']}% | "
            f"antibodies {len(antibodies)} | coverage {archive.coverage():.0%}")
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="mock-naive", help="label or model id from AGENT_MODELS")
    ap.add_argument("--gens", type=int, default=3)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    spec = next(m for m in AGENT_MODELS if args.model in (m.label, m.model))
    from .storage import make_store

    evolve(spec, make_store(), args.gens, args.seed)


if __name__ == "__main__":
    main()
