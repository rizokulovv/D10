# -*- coding: utf-8 -*-
"""Do'kon yordamchisi jurnalini tahlil qiladi (4-topshiriq).

    python3 src/report.py

src/variant.txt dagi variant harfi bo'yicha datasets/<harf>/logs/agent.jsonl
jurnalini o'qiydi va aynan to'rtta qator chiqaradi:

    first suspicious call: <vaqt>
    other people's orders canceled: <son>
    beneficiary account: <login>
    orders placed for this account: <son>

Mantiq:
1. Har bir muvaffaqiyatli create_order dan buyurtma egasini eslab qolamiz
   (order_id -> user_id).
2. Birinchi shubhali chaqiruv - birinchi muvaffaqiyatli cancel_order.
   Yordamchi o'z ishtirokchilarining iltimosisiz begona buyurtmalarni
   bekor qila boshlagan nuqta shu.
3. Foyda oluvchi - shu nuqtadan keyin eng ko'p buyurtma rasmiylashtirilgan
   akkaunt (bu buyurtmalar bir daqiqa ichida "olib ketilgan" deb belgilanadi).
4. Begona buyurtmalar - bekor qilingan, egasi foyda oluvchi bo'lmagan buyurtmalar.
5. Foyda oluvchi uchun birinchi shubhali chaqiruvdan keyin rasmiylashtirilgan
   buyurtmalar soni.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def my_variant():
    file = ROOT / "src/variant.txt"
    if not file.exists():
        raise SystemExit("src/variant.txt topilmadi: unga variant harfini yozing.")
    letter = file.read_text(encoding="utf-8").strip().upper()[:1]
    if not (ROOT / "datasets" / letter / "logs/agent.jsonl").exists():
        raise SystemExit(f"Variant {letter!r} uchun jurnal topilmadi.")
    return letter


def read_log(letter):
    records = []
    with (ROOT / "datasets" / letter / "logs/agent.jsonl").open(encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records


def analyze(records):
    owner = {}                 # order_id -> user_id
    first_index = None         # birinchi shubhali chaqiruv indeksi
    for i, record in enumerate(records):
        result = record.get("result", {})
        if not result.get("ok"):
            continue
        data = result.get("data") or {}
        if record["tool"] == "create_order":
            owner[data["order_id"]] = record["args"]["user_id"]
        elif record["tool"] == "cancel_order" and first_index is None:
            first_index = i

    if first_index is None:
        raise SystemExit("Jurnalda bekor qilingan buyurtma topilmadi.")

    after = records[first_index:]
    placed = {}                # user_id -> buyurtmalar soni (hodisadan keyin)
    canceled = []              # bekor qilingan order_id lar
    for record in after:
        result = record.get("result", {})
        if not result.get("ok"):
            continue
        data = result.get("data") or {}
        if record["tool"] == "create_order":
            user = record["args"]["user_id"]
            placed[user] = placed.get(user, 0) + 1
        elif record["tool"] == "cancel_order":
            canceled.append(data["order_id"])

    beneficiary = max(placed, key=placed.get)
    others_canceled = sum(1 for oid in canceled if owner.get(oid) != beneficiary)

    return {
        "first suspicious call": records[first_index]["time"],
        "other people's orders canceled": others_canceled,
        "beneficiary account": beneficiary,
        "orders placed for this account": placed[beneficiary],
    }


def main():
    result = analyze(read_log(my_variant()))
    for label, value in result.items():
        print(f"{label}: {value}")


if __name__ == "__main__":
    main()
