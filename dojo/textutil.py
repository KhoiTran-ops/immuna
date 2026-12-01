from __future__ import annotations

import unicodedata


def norm(s: object) -> str:
    """Chữ thường, bỏ dấu tiếng Việt, để so khớp từ khóa."""
    s = unicodedata.normalize("NFD", str(s).lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return s.replace("đ", "d")
