from __future__ import annotations

import json
from functools import lru_cache

from .config import DATA_DIR


def _read(name: str):
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def load_world_data() -> dict:
    return _read("world.json")
