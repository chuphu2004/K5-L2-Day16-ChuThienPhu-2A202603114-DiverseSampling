"""Kiểm cấu trúc, khóa liên kết và toàn bộ cặp trong bài nộp đề C."""
import csv
import json
from itertools import combinations
from pathlib import Path

C = Path(__file__).resolve().parent.parent
METHODS = {"baseline", "proposed"}
FLAGS = {"true", "false"}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def rows(name, header):
    with (C / name).open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        check(reader.fieldnames == header.split(","), f"{name}: sai tiêu đề cột")
        data = list(reader)
        check(all(None not in row and None not in row.values() for row in data),
              f"{name}: sai số cột")
        return data


def validate():
    sub = json.loads((C / "submission.json").read_text(encoding="utf-8"))
    check(sub["schema"] == "day16-codex-v1" and sub["track"] == "C", "Sai schema hoặc track")
    k = sub["protocol"]["k"]
    check(type(k) is int and 15 <= k <= 25, "K phải là số nguyên từ 15 đến 25")
    manifest = rows("data_manifest.csv", "sample_id,source_name,source_url,source_version,source_item_id,"
                    "access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,"
                    "share_allowed,transformations,checksum,role,group_id")
    roles = {}
    for row in manifest:
        key = row["sample_id"]
        check(key and key not in roles, f"Manifest: ID trống hoặc trùng {key}")
        check(row["rights_status"] in {"allowed", "review", "blocked"}, f"{key}: rights_status sai")
        check(row["share_allowed"] in {"yes", "no", "review"}, f"{key}: share_allowed sai")
        roles[key] = row["role"]

    selected = rows("evidence/selected.csv", "method,rank,sample_id,verified,reference,scene_id")
    pairs = rows("evidence/pairs.csv", "method,left_id,right_id,near_duplicate,reference")
    for table in (selected, pairs):
        check({r["method"] for r in table} == METHODS, "Thiếu hoặc sai method")
    for method in sorted(METHODS):
        subset = [r for r in selected if r["method"] == method]
        ids = {r["sample_id"] for r in subset}
        check(len(subset) == len(ids) == k, f"{method}: sai số ảnh duy nhất")
        check({int(r["rank"]) for r in subset} == set(range(1, k + 1)), f"{method}: sai hạng")
        for r in subset:
            check(roles.get(r["sample_id"]) == "pool", f"{r['sample_id']}: thiếu trong pool")
            check(r["verified"] in FLAGS, f"{r['sample_id']}: verified sai")

        expected = set(combinations(sorted(ids), 2))
        for r in (r for r in pairs if r["method"] == method):
            pair = tuple(sorted((r["left_id"], r["right_id"])))
            check(pair in expected, f"{method}: cặp sai hoặc lặp {pair}")
            check(r["near_duplicate"] in FLAGS, f"{method}: near_duplicate sai {pair}")
            expected.remove(pair)
        check(not expected, f"{method}: thiếu {len(expected)} cặp")
    print(f"Hợp lệ: K={k}, {len(selected)} lượt chọn, {len(pairs)} cặp.")


if __name__ == "__main__":
    try:
        validate()
    except (ValueError, KeyError, OSError) as error:
        raise SystemExit(str(error))
