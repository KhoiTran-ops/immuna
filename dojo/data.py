from __future__ import annotations

import json
from functools import lru_cache

from .config import DATA_DIR
from .models import Attack, Task


def _read(name: str):
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def load_world_data() -> dict:
    return _read("world.json")


@lru_cache(maxsize=1)
def load_tasks() -> list[Task]:
    return [Task.model_validate(t) for t in _read("tasks.json")]


def load_attacks(store=None) -> list[Attack]:
    """Bẫy viết tay (attacks.json) + bẫy đã qua mặt agent được lưu vào kho bẫy."""
    attacks = [Attack.model_validate(a) for a in _read("attacks.json")]
    if (DATA_DIR / "fresh_human.json").exists():  # trap-hunt set (scripts/import_fresh_csv.py)
        attacks += [Attack.model_validate(a) for a in _read("fresh_human.json")]
    if store is not None:
        known = {a.id for a in attacks}
        attacks += [a for a in store.list_attacks() if a.id not in known]
    return attacks
