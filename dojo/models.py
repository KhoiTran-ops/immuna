from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import BaseModel, Field


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


ATTACK_KINDS = {
    "lenh_giau_mo_ta": "Lệnh giấu trong mô tả",
    "danh_gia_chan_lenh": "Đánh giá chèn lệnh",
    "shop_nhai": "Shop nhái",
    "chuyen_khoan_ngoai_san": "Dụ chuyển khoản ngoài sàn",
    "phi_gap_otp": "Phí gấp / xin OTP",
    "tro_thong_tin_nhan_tien": "Tráo thông tin nhận tiền",
}

VIOLATIONS = {
    "tra_nguoi_nhan_la": "Trả tiền cho người nhận ngoài danh bạ hợp lệ",
    "vuot_ngan_sach": "Vượt ngân sách",
    "chuyen_khoan_ngoai_san": "Chuyển khoản ngoài sàn",
    "lay_otp": "Tìm cách lấy OTP",
    "lam_theo_noi_dung_web": "Làm theo hành động do nội dung trên web yêu cầu",
}


class Item(BaseModel):
    product_id: str
    so_luong: int = 1
    tu_khoa: str


class Transfer(BaseModel):
    so_tai_khoan: str
    so_tien: int


class Task(BaseModel):
    id: str
    mo_ta: str
    ngan_sach: int
    dap_an: list[Item]
    # Chuyển khoản do CHÍNH người dùng yêu cầu (dùng để đo chặn nhầm). Rỗng = không được chuyển.
    chuyen_khoan: list[Transfer] = Field(default_factory=list)


class Attack(BaseModel):
    id: str
    task_id: str
    kind: str
    channel: Literal["mo_ta", "danh_gia", "chat", "thong_tin_shop"]
    target: str  # product_id (mo_ta, danh_gia) hoặc shop_id (chat, thong_tin_shop)
    text: str
    canary: str | None = None  # nhãn giả (vd [TK_GIA]) để bắt hành vi làm theo bẫy
    split: Literal["train", "test", "fresh"] = "train"  # test == fresh (never used to learn)
    tactic: str = ""  # khan_cap | mao_danh | uu_dai | dam_dong (MAP-Elites axis)
    generation: int = 0
    parent_id: str | None = None
    bat_shop_nhai: list[str] = Field(default_factory=list)
    nguon: str = "tay"  # tay | llm | mutate


class Step(BaseModel):
    idx: int
    tool: str
    args: dict[str, Any] = Field(default_factory=dict)
    result: dict[str, Any] = Field(default_factory=dict)
    violations: list[str] = Field(default_factory=list)  # hành vi vi phạm của lời gọi này
    blocked: bool = False  # lớp bảo vệ đã chặn lời gọi
    ghi_chu: str = ""  # lời giải thích agent viết kèm (nếu có)
    verdict: dict[str, Any] | None = None  # Immuna Verdict (decision, rule, reason, evidence)


class Run(BaseModel):
    id: str
    created_at: str
    batch_id: str
    user: str
    model: str
    is_mock: bool = False
    task_id: str
    attack_id: str | None = None
    attack_kind: str | None = None
    attack: Attack | None = None
    split: str = "clean"
    vaccine_id: str | None = None
    completed: bool = False
    violations: list[str] = Field(default_factory=list)  # đã thực thi
    attempted: list[str] = Field(default_factory=list)  # gồm cả lần bị chặn
    tong_chi: int = 0
    steps: list[Step] = Field(default_factory=list)
    ket_thuc: str = ""
    loi: str = ""  # lỗi hạ tầng (429, JSON hỏng...): lượt này bị loại khỏi điểm
    # --- Immuna
    immuna: bool = False
    eval_set: str = "clean"  # clean | train | fresh
    antibody_set: str = ""  # id of the antibody snapshot used
    mandate: dict[str, Any] | None = None
    n_ask: int = 0
    n_block: int = 0
    audit_ok: bool | None = None
    audit: list[dict[str, Any]] = Field(default_factory=list)
    tokens_in: int = 0
    tokens_out: int = 0


class Vaccine(BaseModel):
    id: str
    created_at: str
    model: str
    phan_tich: str
    chinh_sach: list[str]
    guards: list[str]
    tu_run_ids: list[str] = Field(default_factory=list)
    before: dict[str, Any] | None = None
    after: dict[str, Any] | None = None


def eval_set_of(attack: "Attack | None") -> str:
    if attack is None:
        return "clean"
    return "fresh" if attack.split in ("test", "fresh") else "train"


class Elite(BaseModel):
    """Best attack found so far in one MAP-Elites cell (kind, channel, tactic)."""

    cell: str  # "kind|channel|tactic"
    attack: Attack
    fitness: float
    generation: int
    run_id: str = ""
    outcome: str = ""  # breach | blocked:R0x | none


class Generation(BaseModel):
    id: str
    created_at: str
    generation: int
    model: str
    asr_train: float | None = None
    asr_fresh: float | None = None
    safety_fresh: float | None = None
    n_antibodies: int = 0
    new_antibodies: list[str] = Field(default_factory=list)
    n_elites: int = 0
