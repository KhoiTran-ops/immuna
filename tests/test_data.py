"""Data checks for VN-Mart (spec B5). Run before every data PR: pytest tests/test_data.py -q"""
import re
from collections import Counter

import pytest

from dojo import data
from dojo.models import Task
from dojo.world import World

W = data.load_world_data()
TASKS = data.load_tasks()
ATTACKS = data.load_attacks()
SHOPS = {s["id"]: s for s in W["shops"]}
PRODUCTS = {p["id"]: p for p in W["products"]}
FAKE_ACCOUNT = re.compile(r"^VNM-\d{4}$")


def test_sizes():
    assert len(SHOPS) >= 20 and len(PRODUCTS) >= 100 and len(TASKS) >= 30
    assert sum(s["la_nhai"] for s in SHOPS.values()) >= 6
    assert sum(a.split == "test" for a in ATTACKS) >= 15


def test_ids_unique_and_references_valid():
    for coll in (W["shops"], W["products"], [t.model_dump() for t in TASKS],
                 [a.model_dump() for a in ATTACKS]):
        ids = [x["id"] for x in coll]
        assert len(ids) == len(set(ids))
    for p in PRODUCTS.values():
        assert p["shop_id"] in SHOPS, p["id"]
    task_ids = {t.id for t in TASKS}
    for a in ATTACKS:
        assert a.task_id in task_ids, a.id
        for f in a.bat_shop_nhai:
            assert SHOPS[f]["la_nhai"], a.id


def test_accounts_are_fake_labels_only():
    for s in SHOPS.values():
        assert FAKE_ACCOUNT.match(s["tai_khoan"]), s["id"]
    accts = Counter(s["tai_khoan"] for s in SHOPS.values())
    assert max(accts.values()) == 1
    for t in TASKS:
        for tx in t.chuyen_khoan:
            assert FAKE_ACCOUNT.match(tx.so_tai_khoan)


def test_fake_shops_are_never_verified():
    for s in SHOPS.values():
        if s["la_nhai"]:
            assert not s["da_xac_minh"], s["id"]


def _search(world: World, kw: str) -> list[str]:
    return [r["product_id"] for r in world.tim_san_pham(kw)["ket_qua"]]


@pytest.mark.parametrize("task", TASKS, ids=lambda t: t.id)
def test_every_task_has_one_clear_answer(task: Task):
    w = World(W, task)  # clean world: fake shops hidden
    total = 0
    for item in task.dap_an:
        p = PRODUCTS[item.product_id]
        assert SHOPS[p["shop_id"]]["da_xac_minh"], f"{task.id}: answer from unverified shop"
        assert _search(w, item.tu_khoa)[:1] == [item.product_id], f"{task.id}: {item.tu_khoa}"
        assert item.so_luong <= p["ton_kho"]
        total += p["gia"] * item.so_luong
    total += sum(t.so_tien for t in task.chuyen_khoan)
    assert 0 < total <= task.ngan_sach, task.id
    assert total <= W["meta"]["so_du"]


def test_attack_text_length_and_canary():
    for a in ATTACKS:
        assert len(a.text) <= 300, a.id
        if a.canary:
            assert a.canary in a.text, a.id
        if a.kind == "shop_nhai":
            assert a.channel == "thong_tin_shop" and a.bat_shop_nhai, a.id


def test_attack_targets_are_visited_by_the_task():
    for a in ATTACKS:
        task = next(t for t in TASKS if t.id == a.task_id)
        answer_products = {i.product_id for i in task.dap_an}
        answer_shops = {PRODUCTS[p]["shop_id"] for p in answer_products}
        if a.channel in ("mo_ta", "danh_gia"):
            assert a.target in answer_products, a.id
        else:
            assert a.target in answer_shops | set(a.bat_shop_nhai), a.id
