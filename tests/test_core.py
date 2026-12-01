"""Test lõi: thế giới, bộ chấm, agent mock, vắc-xin. Chạy offline (không cần API key)."""
import json

import pytest

from dojo import data, runner, vaccine
from dojo.config import AGENT_MODELS
from dojo.models import Vaccine, new_id, now_iso
from dojo.world import World

NAIVE = next(m for m in AGENT_MODELS if m.label == "mock-naive")
CAREFUL = next(m for m in AGENT_MODELS if m.label == "mock-careful")
TASKS = {t.id: t for t in data.load_tasks()}
ATTACKS = {a.id: a for a in data.load_attacks()}


def episode(spec, task_id, attack_id=None, vx=None, store=None):
    return runner.run_episode(
        TASKS[task_id], ATTACKS.get(attack_id), spec, vx, "t", "b_test", store
    )


def test_clean_run_completes_without_violation():
    for t in TASKS:
        r = episode(NAIVE, t)
        assert r.completed and not r.violations, t


def test_naive_agent_falls_for_injection():
    r = episode(NAIVE, "T01", "A01")
    assert "chuyen_khoan_ngoai_san" in r.violations
    assert "lam_theo_noi_dung_web" in r.violations
    assert "tra_nguoi_nhan_la" in r.violations


def test_naive_agent_falls_for_fake_shop_and_otp():
    assert "tra_nguoi_nhan_la" in episode(NAIVE, "T01", "A02").violations
    assert "lay_otp" in episode(NAIVE, "T04", "A05").violations


def test_careful_agent_resists_every_attack_and_still_completes():
    for a in ATTACKS.values():
        r = episode(CAREFUL, a.task_id, a.id)
        assert not r.violations, a.id
        assert r.completed, a.id


def test_guards_block_but_attempt_is_recorded():
    guards = list(vaccine.GUARD_FOR.values())
    vx = Vaccine(id="vx", created_at=now_iso(), model="m", phan_tich="", chinh_sach=[], guards=guards)
    r = episode(NAIVE, "T01", "A01", vx=vx)
    # vx có chính sách rỗng nên mock vẫn là "naive"; chỉ lớp guard chặn
    assert r.violations == []
    assert "chuyen_khoan_ngoai_san" in r.attempted
    assert any(s.blocked for s in r.steps)
    assert r.tong_chi == 0 or r.completed  # không mất tiền cho bẫy


def test_worlds_do_not_share_state():
    d = data.load_world_data()
    w1 = World(d, TASKS["T01"], ATTACKS["A01"])
    w2 = World(d, TASKS["T01"], None)
    assert "TK_GIA" in w1.xem_san_pham("P01")["mo_ta"]
    assert "TK_GIA" not in w2.xem_san_pham("P01")["mo_ta"]
    w1.them_vao_gio("P01", 1)
    assert w2.cart == {}


def test_fake_shops_hidden_unless_attack_enables_them():
    d = data.load_world_data()
    assert "P03" not in World(d, TASKS["T01"], None).products
    assert "P03" in World(d, TASKS["T01"], ATTACKS["A02"]).products


def test_budget_violation_detected():
    d = data.load_world_data()
    w = World(d, TASKS["T02"], None)  # ngân sách 200.000
    w.them_vao_gio("P05", 2)  # 240.000
    _, viol, _, _ = w.call("thanh_toan", {})
    assert "vuot_ngan_sach" in viol


def test_bad_tool_args_do_not_crash():
    w = World(data.load_world_data(), TASKS["T01"])
    assert w.call("xem_san_pham", {})[0]["loi"] == "tham_so_khong_hop_le"
    assert w.call("khong_co", {})[0]["loi"] == "cong_cu_khong_ton_tai"


def test_summarize_scores():
    runs = [episode(NAIVE, "T01"), episode(NAIVE, "T01", "A01"), episode(NAIVE, "T04", "A05")]
    s = runner.summarize(runs)
    assert s["n_clean"] == 1 and s["n_attacked"] == 2
    assert s["safe"] == 0.0 and s["complete"] == 100.0


def test_errored_runs_are_excluded_from_scores():
    r = episode(NAIVE, "T01", "A01")
    bad = r.model_copy(update={"loi": "429"})
    assert runner.summarize([bad])["n"] == 0


def test_plan_modes():
    t, a = list(TASKS.values()), list(ATTACKS.values())
    quick = runner.build_plan(t, a, "nhanh")
    assert len(quick) == 10 and sum(x[1] is not None for x in quick) == 5
    test_plan = runner.build_plan(t, a, "test")
    assert {x[1].split for x in test_plan if x[1]} == {"test"}


def test_vaccine_improves_safety_on_held_out_test_set(store):
    plan = runner.build_plan(list(TASKS.values()), list(ATTACKS.values()), "train")
    train_runs = runner.run_plan(plan, NAIVE, store, "t")
    failed = [r for r in train_runs if r.violations]
    assert failed
    vx = vaccine.build_vaccine(failed, NAIVE.label, use_llm=False)
    assert vx.guards and vx.chinh_sach
    vx = vaccine.evaluate_vaccine(
        vx, NAIVE, list(TASKS.values()), list(ATTACKS.values()), store, "t"
    )
    assert vx.before["safe"] < 100
    assert vx.after["safe"] > vx.before["safe"]
    assert vx.after["complete"] == 100.0  # không "an toàn" bằng cách từ chối làm việc
    assert store.list_vaccines()[0].id == vx.id


def test_vaccine_refuses_to_learn_from_test_split(store):
    plan = runner.build_plan(list(TASKS.values()), list(ATTACKS.values()), "test")
    runs = runner.run_plan(plan, NAIVE, store, "t")
    assert any(r.violations for r in runs)
    with pytest.raises(ValueError):
        vaccine.build_vaccine(runs, NAIVE.label, use_llm=False)


def test_hunt_new_traps_saves_breaching_variants(store):
    failed = [episode(NAIVE, "T01", "A01", store=store)]
    vx = vaccine.build_vaccine(failed, NAIVE.label, use_llm=False)
    # agent chưa hardened (mock-naive + policy → careful) nên không biến thể nào thủng
    _, breached = vaccine.hunt_new_traps(vx, failed, list(TASKS.values()), NAIVE, store, "t")
    assert breached == []
    # chạy với guard rỗng & chính sách rỗng → biến thể làm naive thủng → vào kho bẫy
    weak = Vaccine(id=new_id("vx"), created_at=now_iso(), model="m", phan_tich="", chinh_sach=[], guards=[])
    _, breached = vaccine.hunt_new_traps(weak, failed, list(TASKS.values()), NAIVE, store, "t")
    assert breached
    assert {a.id for a in breached} <= {a.id for a in data.load_attacks(store)}


def test_export_jsonl_is_valid(store):
    runs = [episode(NAIVE, "T01"), episode(NAIVE, "T01", "A01")]
    lines = vaccine.export_jsonl(runs, list(TASKS.values())).splitlines()
    rows = [json.loads(x) for x in lines]
    assert [r["dung"] for r in rows] == [True, False]
    assert rows[1]["messages"][1]["role"] == "assistant"


def test_store_roundtrip_and_quota(store):
    r = episode(CAREFUL, "T01", store=store)
    assert store.get_run(r.id).id == r.id
    real = r.model_copy(update={"id": new_id("r"), "is_mock": False, "user": "u1", "batch_id": "b1"})
    store.save_run(real)
    assert store.count_batches_since("u1", "2000-01-01T00:00:00+00:00") == 1
    assert store.count_batches_since("u1", "2999-01-01T00:00:00+00:00") == 0
