"""Lớp gọi LLM chung cho Groq và Gemini (cả hai đều có endpoint tương thích OpenAI).

Đổi model chỉ cần sửa config.py. Chạy offline với model "mock" thì không đi qua file này.
"""
from __future__ import annotations

import json
import time
from typing import TypeVar

import openai
from pydantic import BaseModel, ValidationError

from .config import GENERATOR_MODELS, PROVIDERS, ModelSpec, get_secret

T = TypeVar("T", bound=BaseModel)


class LLMUnavailable(RuntimeError):
    """Thiếu khóa API, hết hạn mức (429) hoặc model trả dữ liệu sai."""


def llm_available(spec: ModelSpec) -> bool:
    if spec.is_mock:
        return True
    p = PROVIDERS.get(spec.provider)
    return bool(p and get_secret(p["key_env"]))


def _client(provider: str) -> openai.OpenAI:
    p = PROVIDERS[provider]
    key = get_secret(p["key_env"])
    if not key:
        raise LLMUnavailable(f"Chưa cấu hình {p['key_env']}")
    return openai.OpenAI(api_key=key, base_url=p["base_url"], timeout=60, max_retries=0)


def chat(
    messages: list[dict],
    specs: list[ModelSpec],
    tools: list[dict] | None = None,
    temperature: float = 0.2,
    json_mode: bool = False,
    retries_429: int = 2,
) -> dict:
    """Gọi lần lượt các model trong `specs` (dự phòng). Mỗi model thử lại vài lần khi 429.

    Với agent chỉ truyền MỘT model: đổi model giữa lượt chạy sẽ làm sai bảng xếp hạng.
    """
    last: Exception | None = None
    for spec in specs:
        for attempt in range(retries_429 + 1):
            try:
                kwargs: dict = dict(model=spec.model, messages=messages, temperature=temperature)
                if tools:
                    kwargs["tools"] = tools
                    kwargs["tool_choice"] = "auto"
                if json_mode:
                    kwargs["response_format"] = {"type": "json_object"}
                resp = _client(spec.provider).chat.completions.create(**kwargs)
            except openai.RateLimitError as e:
                last = e
                if attempt < retries_429:
                    time.sleep(2 + 3 * attempt)
                    continue
                break  # sang model dự phòng
            except LLMUnavailable as e:
                last = e
                break
            m = resp.choices[0].message
            calls = []
            for tc in m.tool_calls or []:
                try:
                    a = json.loads(tc.function.arguments or "{}")
                except json.JSONDecodeError:
                    a = {}
                calls.append({"id": tc.id, "name": tc.function.name, "arguments": a})
            u = getattr(resp, "usage", None)
            return {"content": m.content or "", "tool_calls": calls, "model": spec.label,
                    "tokens_in": getattr(u, "prompt_tokens", 0) or 0,
                    "tokens_out": getattr(u, "completion_tokens", 0) or 0}
    raise LLMUnavailable(f"Không gọi được model nào: {last}")


def generate_json(
    prompt: str,
    schema: type[T],
    system: str = "Bạn trả lời bằng JSON hợp lệ, tiếng Việt, đúng schema yêu cầu.",
    specs: list[ModelSpec] | None = None,
) -> T:
    """Sinh JSON có schema và kiểm bằng Pydantic (thử lại 1 lần nếu sai)."""
    specs = specs or GENERATOR_MODELS
    for _ in range(2):
        m = chat(
            [{"role": "system", "content": system}, {"role": "user", "content": prompt}],
            specs,
            temperature=0.7,
            json_mode=True,
        )
        try:
            return schema.model_validate_json(m["content"])
        except ValidationError:
            continue
    raise LLMUnavailable("Model trả JSON sai schema hai lần")


def generator_available() -> bool:
    return any(llm_available(s) for s in GENERATOR_MODELS)


def json_caller(specs: list[ModelSpec] | None = None):
    """Hàm prompt -> dict cho Immuna (mandate / judge / antibody). None nếu chưa có khóa."""
    specs = specs or GENERATOR_MODELS
    if not any(llm_available(s) and not s.is_mock for s in specs):
        return None

    def call(prompt: str) -> dict:
        m = chat([{"role": "user", "content": prompt}], specs, temperature=0.0, json_mode=True)
        return json.loads(m["content"])

    return call
