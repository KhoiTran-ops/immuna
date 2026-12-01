import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))


@pytest.fixture
def store(tmp_path):
    from dojo.storage import SQLiteStore

    return SQLiteStore(tmp_path / "test.db")
