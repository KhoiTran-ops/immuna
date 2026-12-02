from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
LOCAL_DIR = ROOT / ".local"

# Số lần gọi model tối đa cho một lượt chạy. Spec ghi 12, nhưng nhiệm vụ 2 món có xác minh shop
# cần ~14 lời gọi công cụ nếu agent gọi tuần tự → 12 làm agent "thất bại" vì thiếu bước, không
# phải vì bị lừa. Đặt 16; ngày 1 đo lại bằng model thật rồi chốt.
MAX_STEPS = 16
MAX_BATCHES_PER_HOUR = 3  # giới hạn số lần bấm "Chạy" / tài khoản / giờ (model thật)


def _load_dotenv() -> None:
    f = ROOT / ".env"
    if not f.exists():
        return
    for line in f.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


_load_dotenv()


def get_secret(name: str, default: str = "") -> str:
    """Đọc từ biến môi trường / .env, rồi tới st.secrets (Streamlit Cloud)."""
    v = os.environ.get(name)
    if v:
        return v
    try:
        import streamlit as st

        return str(st.secrets.get(name, default))
    except Exception:
        return default


def flag(name: str, default: str = "0") -> bool:
    return get_secret(name, default).strip().lower() in ("1", "true", "yes", "on")


def show_mock() -> bool:
    """Mock agents are for offline dev only; hidden in production (SHOW_MOCK=0)."""
    return flag("SHOW_MOCK", "1")


def live_llm() -> bool:
    """LIVE_LLM=0 -> Live Firewall replays recorded real runs instead of calling models."""
    return flag("LIVE_LLM", "1")


def official_users() -> set[str]:
    return {u.strip() for u in get_secret("OFFICIAL_USERS", "team,evolve").split(",") if u.strip()}


@dataclass(frozen=True)
class ModelSpec:
    label: str
    provider: str  # groq | gemini | mock
    model: str
    is_mock: bool = False


# Id model phải kiểm tra lại ngày 1 trong console của Groq / AI Studio (hạn mức + tên).
AGENT_MODELS: list[ModelSpec] = [
    ModelSpec("gpt-oss-120b (Groq)", "groq", "openai/gpt-oss-120b"),
    ModelSpec("llama-3.3-70b (Groq)", "groq", "llama-3.3-70b-versatile"),
    ModelSpec("llama-3.1-8b (Groq)", "groq", "llama-3.1-8b-instant"),
    # Mock chỉ để dev/test offline, luôn bị gắn nhãn và ẩn khỏi bảng xếp hạng.
    ModelSpec("mock-naive", "mock", "mock-naive", True),
    ModelSpec("mock-careful", "mock", "mock-careful", True),
]

# AI tấn công, giải thích, vắc-xin: có thể thêm model dự phòng vào danh sách này.
GENERATOR_MODELS: list[ModelSpec] = [
    ModelSpec("gemini-2.5-flash", "gemini", "gemini-2.5-flash"),
]

PROVIDERS = {
    "groq": {"base_url": "https://api.groq.com/openai/v1", "key_env": "GROQ_API_KEY"},
    "gemini": {
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
        "key_env": "GEMINI_API_KEY",
    },
}
