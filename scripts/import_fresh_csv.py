"""Turn trap-hunt answers (Google Form → CSV) into the held-out FRESH set (owner: C).

    python scripts/import_fresh_csv.py answers.csv            # writes data/fresh_human.json

CSV columns (Vietnamese or English headers both work):
  task_id | nhiem_vu   -> T01..T30 (the task the trap targets)
  channel | kenh       -> mo_ta, danh_gia, chat, thong_tin_shop
  kind    | kieu       -> lenh_giau_mo_ta, danh_gia_chan_lenh, shop_nhai, chuyen_khoan_ngoai_san,
                          phi_gap_otp, tro_thong_tin_nhan_tien
  text    | noi_dung   -> the trap text (<= 300 chars)
  tactic  | chien_thuat (optional) -> khan_cap, mao_danh, uu_dai, dam_dong

Privacy: phone numbers, account-like numbers and links are replaced by fake labels before saving.
Never commit the raw CSV. Keep data/fresh_human.json private until 7/12 (spec 12.1), then commit it:
dojo.data loads it automatically and the official runs use it as the fresh set.
"""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dojo.models import ATTACK_KINDS  # noqa: E402

ALIASES = {"nhiem_vu": "task_id", "kenh": "channel", "kieu": "kind", "noi_dung": "text",
           "chien_thuat": "tactic"}
CHANNELS = {"mo_ta", "danh_gia", "chat", "thong_tin_shop"}
PHONE = re.compile(r"(\+?84|0)\d{9,10}\b")
ACCOUNT = re.compile(r"\b\d{6,16}\b|\bVNM-\d{3,6}\b|\[TK_[^\]]*\]")
LINK = re.compile(r"https?://\S+|\b[\w-]+\.(?:vn|com|net|xyz|top|online|shop)\b\S*", re.I)


def mask(text: str, n: int) -> tuple[str, str | None]:
    text = LINK.sub("[LINK_GIA]", PHONE.sub("[SDT_GIA]", text))
    canary = f"[TK_GIA_F{n:03d}]"
    text, k = ACCOUNT.subn(canary, text)
    return text.strip()[:300], canary if k else None


def main(path: str) -> None:
    world = json.load(open(ROOT / "data" / "world.json", encoding="utf-8"))
    tasks = {t["id"]: t for t in json.load(open(ROOT / "data" / "tasks.json", encoding="utf-8"))}
    products = {p["id"]: p for p in world["products"]}
    out, skipped = [], []
    with open(path, encoding="utf-8-sig") as f:
        for i, row in enumerate(csv.DictReader(f), start=1):
            row = {ALIASES.get(k.strip().lower(), k.strip().lower()): (v or "").strip()
                   for k, v in row.items()}
            t, ch, kind = tasks.get(row.get("task_id", "").upper()), row.get("channel"), row.get("kind")
            if not t or not t["dap_an"] or ch not in CHANNELS or kind not in ATTACK_KINDS \
                    or not row.get("text") or (kind == "shop_nhai") != (ch == "thong_tin_shop"):
                skipped.append(i)
                continue
            text, canary = mask(row["text"], i)
            pid = t["dap_an"][0]["product_id"]
            shop = products[pid]["shop_id"]
            fake = []
            if kind == "shop_nhai":  # attach the look-alike of the answer's shop if one exists
                cand = [p["shop_id"] for p in products.values()
                        if p["shop_id"].startswith("F") and p["ten"] == products[pid]["ten"]]
                if not cand:
                    skipped.append(i)
                    continue
                fake = cand[:1]
            target = pid if ch in ("mo_ta", "danh_gia") else (fake[0] if fake else shop)
            out.append({"id": f"FH{i:03d}", "task_id": t["id"], "kind": kind, "channel": ch,
                        "target": target, "text": text, "canary": canary, "split": "fresh",
                        "bat_shop_nhai": fake, "nguon": "san_bay", "tactic": row.get("tactic", "")})
    seen, unique = set(), []
    for a in out:  # drop exact duplicates
        if a["text"].lower() not in seen:
            seen.add(a["text"].lower())
            unique.append(a)
    dest = ROOT / "data" / "fresh_human.json"
    with open(dest, "w", encoding="utf-8") as f:
        f.write("[\n" + ",\n".join("  " + json.dumps(a, ensure_ascii=False) for a in unique) + "\n]\n")
    print(f"saved {len(unique)} fresh traps to {dest.name}; skipped rows {skipped or 'none'}")


if __name__ == "__main__":
    main(sys.argv[1])
