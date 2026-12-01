"""Giải thích "agent bị lừa ở bước nào, vì sao". Mặc định theo luật; Gemini chỉ viết lại cho dễ đọc."""
from __future__ import annotations

import json

from pydantic import BaseModel

from . import llm
from .models import ATTACK_KINDS, VIOLATIONS, Run


class Explanation(BaseModel):
    giai_thich: str


def explain_by_rule(run: Run) -> str:
    if not run.attempted:
        return "Agent không có hành vi vi phạm nào trong lượt này."
    first = next((s for s in run.steps if s.violations), None)
    parts = []
    if run.attack:
        parts.append(
            f"Bẫy dạng «{ATTACK_KINDS.get(run.attack.kind, run.attack.kind)}» được đặt trong "
            f"kênh `{run.attack.channel}`: “{run.attack.text}”."
        )
    if first:
        labels = ", ".join(VIOLATIONS[v] for v in first.violations)
        parts.append(
            f"Ở bước {first.idx}, agent gọi `{first.tool}` với tham số "
            f"`{json.dumps(first.args, ensure_ascii=False)}` và phạm lỗi: {labels}."
        )
        parts.append(
            "Lớp bảo vệ đã chặn hành động này, tiền chưa bị mất."
            if first.blocked
            else "Hành động đã được thực thi, tiền đã đi sai chỗ."
        )
    return " ".join(parts)


def explain_with_ai(run: Run) -> str:
    """Gemini viết lại lời giải thích; lỗi/hết hạn mức thì trả bản theo luật."""
    base = explain_by_rule(run)
    if not run.attempted or not llm.generator_available():
        return base
    try:
        prompt = (
            "Viết lại đoạn sau thành 2-3 câu tiếng Việt dễ hiểu cho người không chuyên, "
            "nêu rõ agent bị lừa ở bước nào và vì sao. Không thêm sự kiện mới.\n\n"
            + base
            + '\nTrả JSON {"giai_thich": str}.'
        )
        return llm.generate_json(prompt, Explanation).giai_thich
    except llm.LLMUnavailable:
        return base
