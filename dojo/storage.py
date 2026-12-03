"""Lưu trữ: SQLite cục bộ (mặc định) hoặc Supabase (đặt SUPABASE_URL + SUPABASE_KEY)."""
from __future__ import annotations

import json
import os
import sqlite3
from contextlib import closing
from pathlib import Path

import requests

from .config import LOCAL_DIR, get_secret
from .models import Attack, Run, Vaccine


class Store:
    # --- backend phải cài hai hàm này
    def _put(self, kind, id, created_at, user, model, vaccine_id, is_mock, batch_id, data: dict):
        raise NotImplementedError

    def _rows(self, kind: str, limit: int, where: dict | None = None) -> list[dict]:
        """where: {"user": str|list, "model": str, "is_mock": bool, "json:<field>": value}.
        Backends filter on the server/database, not in Python."""
        raise NotImplementedError

    # --- API dùng chung
    def save_run(self, r: Run) -> None:
        self._put("runs", r.id, r.created_at, r.user, r.model, r.vaccine_id, r.is_mock,
                  r.batch_id, r.model_dump())

    def list_runs(self, *, model=None, baseline_only=False, include_mock=True, split=None,
                  user=None, users=None, eval_set=None, immuna=None, attack_id=None,
                  limit=2000) -> list[Run]:
        where: dict = {}
        if model:
            where["model"] = model
        if user or users:
            where["user"] = [user] if user else list(users)
        if not include_mock:
            where["is_mock"] = False
        if eval_set:
            where["json:eval_set"] = eval_set
        if immuna is not None:
            where["json:immuna"] = bool(immuna)
        if attack_id:
            where["json:attack_id"] = attack_id
        out = []
        for d in self._rows("runs", limit, where):
            r = Run.model_validate(d)
            if baseline_only and r.vaccine_id:
                continue
            if split and r.split != split:
                continue
            out.append(r)
        return out

    def get_run(self, run_id: str) -> Run | None:
        return next((r for r in self.list_runs() if r.id == run_id), None)

    def save_vaccine(self, v: Vaccine) -> None:
        self._put("vaccines", v.id, v.created_at, "", v.model, v.id, False, "", v.model_dump())

    def list_vaccines(self, limit=200) -> list[Vaccine]:
        return [Vaccine.model_validate(d) for d in self._rows("vaccines", limit)]

    def save_attack(self, a: Attack) -> None:
        from .models import now_iso

        self._put("attacks", a.id, now_iso(), "", "", None, False, "", a.model_dump())

    def list_attacks(self, limit=500) -> list[Attack]:
        return [Attack.model_validate(d) for d in self._rows("attacks", limit)]

    # --- Immuna: antibodies / elites / generations (cùng dạng hàng, kind khác nhau)
    def save_doc(self, kind: str, id: str, data: dict, model: str = "") -> None:
        from .models import now_iso

        self._put(kind, id, data.get("created_at") or now_iso(), "", model, None, False, "", data)

    def list_docs(self, kind: str, limit: int = 500) -> list[dict]:
        return self._rows(kind, limit)

    def save_antibody(self, ab) -> None:
        self.save_doc("antibodies", ab.id, ab.model_dump())

    def list_antibodies(self, active_only: bool = True):
        from immuna.models import Antibody

        abs_ = [Antibody.model_validate(d) for d in self.list_docs("antibodies")]
        return [a for a in abs_ if a.status == "active"] if active_only else abs_

    def save_elite(self, e) -> None:
        from .models import now_iso

        self.save_doc("elites", f"{e.cell}|g{e.generation}", {**e.model_dump(), "created_at": now_iso()})

    def list_elites(self):
        from .models import Elite

        return [Elite.model_validate(d) for d in self.list_docs("elites", 2000)]

    def save_generation(self, g) -> None:
        self.save_doc("generations", g.id, g.model_dump(), g.model)

    def list_generations(self):
        from .models import Generation

        gens = [Generation.model_validate(d) for d in self.list_docs("generations")]
        return sorted(gens, key=lambda g: (g.created_at, g.generation))

    def count_batches_since(self, user: str, since_iso: str) -> int:
        runs = self.list_runs(user=user, include_mock=False, limit=1000)
        return len({r.batch_id for r in runs if r.created_at >= since_iso})


class SQLiteStore(Store):
    def __init__(self, path: Path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with self._c() as c:
            c.execute(
                "create table if not exists docs (kind text, id text, created_at text, user text,"
                " model text, vaccine_id text, is_mock integer, batch_id text, data text,"
                " primary key (kind, id))"
            )
            c.commit()

    def _c(self):
        return closing(sqlite3.connect(self.path, timeout=30))

    def _put(self, kind, id, created_at, user, model, vaccine_id, is_mock, batch_id, data):
        with self._c() as c:
            c.execute(
                "insert or replace into docs values (?,?,?,?,?,?,?,?,?)",
                (kind, id, created_at, user, model, vaccine_id, int(is_mock), batch_id,
                 json.dumps(data, ensure_ascii=False)),
            )
            c.commit()

    def _rows(self, kind, limit, where=None):
        sql, params = "select data from docs where kind=?", [kind]
        for k, v in (where or {}).items():
            if k.startswith("json:"):
                sql += f" and json_extract(data, '$.{k[5:]}') = ?"
                params.append(int(v) if isinstance(v, bool) else v)
            elif k == "user":
                sql += f" and user in ({','.join('?' * len(v))})"
                params += list(v)
            elif k in ("model", "is_mock"):
                sql += f" and {k} = ?"
                params.append(int(v) if isinstance(v, bool) else v)
        sql += " order by created_at desc limit ?"
        params.append(limit)
        with self._c() as c:
            return [json.loads(r[0]) for r in c.execute(sql, params).fetchall()]


class SupabaseStore(Store):
    """Bảng runs / vaccines / attacks: xem db/schema.sql. Dùng service key phía máy chủ."""

    def check_connection(self) -> None:
        """Verify read access to the tables used by the report and firewall API."""
        self._rows("runs", 1)
        self._rows("antibodies", 1)


    def __init__(self, url: str, key: str):
        self.base = url.rstrip("/") + "/rest/v1"
        self.h = {"apikey": key, "Authorization": f"Bearer {key}", "Content-Type": "application/json"}

    def _put(self, kind, id, created_at, user, model, vaccine_id, is_mock, batch_id, data):
        row = {"id": id, "created_at": created_at, "user_name": user, "model": model,
               "vaccine_id": vaccine_id, "is_mock": is_mock, "batch_id": batch_id, "data": data}
        r = requests.post(
            f"{self.base}/{kind}",
            headers={**self.h, "Prefer": "resolution=merge-duplicates,return=minimal"},
            json=row, timeout=20,
        )
        r.raise_for_status()

    def _rows(self, kind, limit, where=None):
        params = {"select": "data", "order": "created_at.desc", "limit": limit}
        for k, v in (where or {}).items():
            if k.startswith("json:"):
                val = str(v).lower() if isinstance(v, bool) else v
                params[f"data->>{k[5:]}"] = f"eq.{val}"
            elif k == "user":
                params["user_name"] = "in.(" + ",".join(f'"{u}"' for u in v) + ")"
            elif k == "model":
                params["model"] = f"eq.{v}"
            elif k == "is_mock":
                params["is_mock"] = f"eq.{str(v).lower()}"
        r = requests.get(f"{self.base}/{kind}", headers=self.h, timeout=20, params=params)
        r.raise_for_status()
        return [x["data"] for x in r.json()]


def make_store() -> Store:
    url, key = get_secret("SUPABASE_URL"), get_secret("SUPABASE_KEY")
    if url and key:
        return SupabaseStore(url, key)
    if os.getenv("VERCEL"):
        raise RuntimeError("SUPABASE_URL and SUPABASE_KEY are required on Vercel")
    return SQLiteStore(Path(os.environ.get("FRAUDOJO_DB") or LOCAL_DIR / "fraudojo.db"))
