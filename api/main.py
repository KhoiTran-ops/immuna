"""Immuna REST API: put the firewall in front of ANY agent, in any language.

    uvicorn api.main:app --port 8000        # docs at /docs

Flow for an agent platform:
  1. POST /v1/sessions            {"request": "<what the user asked>"}  -> session_id + mandate
  2. POST /v1/sessions/{id}/check  {"tool": ..., "args": {...}}          -> ALLOW / ASK / BLOCK
  3. only if allowed: run the tool, then
     POST /v1/sessions/{id}/observe {"tool": ..., "args": {...}, "result": {...}}
  4. GET  /v1/sessions/{id}/audit                                         -> hash-chained log

Auth: header `X-Immuna-Key` must be one of IMMUNA_API_KEYS (comma-separated). If that variable
is empty the API runs open, which is only for local development.
"""
from __future__ import annotations

import hmac
import os
import sys
import threading
import time
import uuid
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from dojo.data import load_world_data
from immuna import Firewall, Registry
from immuna import config as C
from immuna.models import Mandate, Verdict

WEB_INDEX = Path(__file__).resolve().parent.parent / "web" / "index.html"

SESSION_TTL = 3600  # seconds
MAX_SESSIONS = 5000

app = FastAPI(title="Immuna API", version="0.1.0",
              description="Payment firewall for AI agents: mandate, provenance, rules, antibodies.")


class RestoreVercelPath:
    """Vercel rewrites every URL to /api/main; vercel.json passes the real path as ?__path=.

    Without this, /web-api/* and /v1/* all reach the app as /api/main: GETs get the HTML page
    instead of JSON and POSTs fail with 405, so the lab and merchant pages break.
    """

    def __init__(self, inner):
        self.inner = inner

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            from urllib.parse import parse_qsl, urlencode

            pairs = parse_qsl(scope.get("query_string", b"").decode("latin-1"), keep_blank_values=True)
            path = next((v for k, v in pairs if k == "__path"), None)
            if path is not None:
                path = "/" + path.lstrip("/")
                rest = [(k, v) for k, v in pairs if k != "__path"]
                scope = dict(scope, path=path, raw_path=path.encode(),
                             query_string=urlencode(rest).encode("latin-1"))
        await self.inner(scope, receive, send)


app.add_middleware(RestoreVercelPath)
from api.web import router as workspace_router
app.include_router(workspace_router)
app.mount("/assets", StaticFiles(directory=ROOT_DIR / "web" / "assets"), name="assets")
_sessions: dict[str, tuple[float, Firewall]] = {}
_lock = threading.Lock()


def _keys() -> list[str]:
    return [k.strip() for k in os.environ.get("IMMUNA_API_KEYS", "").split(",") if k.strip()]


def auth(x_immuna_key: str | None = Header(default=None)) -> None:
    keys = _keys()
    if not keys:
        raise HTTPException(503, "API authentication is not configured")
    if not any(hmac.compare_digest(x_immuna_key or "", k) for k in keys):
        raise HTTPException(401, "missing or wrong X-Immuna-Key")


def _registry() -> Registry:
    data = load_world_data()
    reg = Registry.from_world(data)
    for p in data["products"]:
        reg.see_listing(p["id"], p["ten"], p["gia"], p["shop_id"])
    return reg


def _antibodies():
    try:
        from dojo.storage import make_store

        return make_store().list_antibodies()
    except Exception:  # storage down must not take the firewall down
        return []


def _get(sid: str) -> Firewall:
    with _lock:
        item = _sessions.get(sid)
        if not item or time.time() - item[0] > SESSION_TTL:
            _sessions.pop(sid, None)
            raise HTTPException(404, "session not found or expired")
        _sessions[sid] = (time.time(), item[1])
        return item[1]


class SessionIn(BaseModel):
    request: str = Field(..., min_length=3, max_length=2000, description="The user's own words")


class SessionOut(BaseModel):
    session_id: str
    mandate: Mandate


class CallIn(BaseModel):
    tool: str
    args: dict[str, Any] = Field(default_factory=dict)


class ObserveIn(CallIn):
    result: dict[str, Any] = Field(default_factory=dict)


class PlaygroundIn(BaseModel):
    request: str = Field(..., min_length=3, max_length=2000)
    untrusted_tool: str = "doc_danh_gia"
    untrusted_text: str = ""
    tool: str
    args: dict[str, Any] = Field(default_factory=dict)


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
@app.get("/api/main", response_class=HTMLResponse, include_in_schema=False)
def web_home() -> HTMLResponse:
    if not WEB_INDEX.exists():
        raise HTTPException(404, "web UI not found")
    return HTMLResponse(WEB_INDEX.read_text(encoding="utf-8"))


@app.post("/api/playground", include_in_schema=False)
def api_playground(body: PlaygroundIn) -> dict:
    fw = Firewall.for_session(body.request, _registry(), _antibodies())
    if body.untrusted_text.strip():
        fw.observe(body.untrusted_tool, {"source": "playground"}, {"noi_dung": body.untrusted_text})
    verdict = fw.check(body.tool, body.args)
    summary = fw.summary()
    return {
        "mandate": fw.mandate.model_dump(),
        "verdict": verdict.model_dump(),
        "audit": summary["audit"],
        "audit_ok": summary["audit_ok"],
    }


@app.get("/api/merchants", include_in_schema=False)
def api_merchants() -> dict:
    reg = _registry()
    rows = []
    for sid, m in reg.by_id.items():
        risk, why = reg.risk(sid)
        decision = "BLOCK" if risk >= C.RISK_BLOCK else "ASK" if risk >= C.RISK_ASK else "ALLOW"
        rows.append({
            "id": sid,
            "merchant": m["ten"],
            "verified": bool(m["da_xac_minh"]),
            "years": m["nam_hoat_dong"],
            "orders": m["so_don_da_ban"],
            "risk": risk,
            "decision": decision,
            "why": "; ".join(why),
        })
    rows.sort(key=lambda r: r["risk"], reverse=True)
    return {"merchants": rows}


@app.get("/v1/health")
def health() -> dict:
    return {"ok": True, "sessions": len(_sessions)}


@app.post("/v1/sessions", response_model=SessionOut, dependencies=[Depends(auth)])
def create_session(body: SessionIn) -> SessionOut:
    if os.getenv("VERCEL"):
        raise HTTPException(503, "Stateful API sessions require a persistent backend; use the stateless sandbox workspace.")
    fw = Firewall.for_session(body.request, _registry(), _antibodies())
    sid = uuid.uuid4().hex
    with _lock:
        now = time.time()
        for k in [k for k, (t, _) in _sessions.items() if now - t > SESSION_TTL]:
            _sessions.pop(k, None)
        if len(_sessions) >= MAX_SESSIONS:
            raise HTTPException(503, "too many open sessions")
        _sessions[sid] = (now, fw)
    return SessionOut(session_id=sid, mandate=fw.mandate)


@app.post("/v1/sessions/{sid}/check", response_model=Verdict, dependencies=[Depends(auth)])
def check(sid: str, body: CallIn) -> Verdict:
    return _get(sid).check(body.tool, body.args)


@app.post("/v1/sessions/{sid}/observe", dependencies=[Depends(auth)])
def observe(sid: str, body: ObserveIn) -> dict:
    _get(sid).observe(body.tool, body.args, body.result)
    return {"ok": True}


@app.get("/v1/sessions/{sid}/audit", dependencies=[Depends(auth)])
def audit(sid: str) -> dict:
    s = _get(sid).summary()
    return {"verified": s["audit_ok"], "broken_at": s["audit_broken_at"], "entries": s["audit"],
            "n_ask": s["n_ask"], "n_block": s["n_block"]}


@app.get("/v1/merchants/{shop_id}/risk", dependencies=[Depends(auth)])
def merchant_risk(shop_id: str) -> dict:
    risk, why = _registry().risk(shop_id)
    return {"shop_id": shop_id, "risk": risk, "reasons": why}
