"""Sinh các tệp nộp bài đề C (theo mẫu Day 16 v02) từ kết quả lab: ../submission.json, ../data_manifest.csv,
../evidence/selected.csv, ../evidence/pairs.csv, ../evidence/sheet_{baseline,proposed}.jpg.

baseline = random seed 0, proposed = combo seed 0, K = 20 (lấy từ results.json).
"""
import csv, hashlib, json, os, shutil
from itertools import combinations
from pathlib import Path
import numpy as np
from build_pool import LAB

HERE = Path(__file__).resolve().parent
C = HERE.parent
EV = C / "evidence"
TODAY = "2026-11-30"
CHECKER = os.environ.get("RIGHTS_CHECKER", "Chu Thien Phu")
COCO_ANN = Path(os.environ.get("COCO_ANN", "/home/phu/datasets/coco_raw/annotations/instances_val2017.json"))
HAM = 10

res = json.load(open(HERE / "results.json"))
pool = {r["id"]: r for r in csv.DictReader(open(HERE / "pool.csv"))}
review = {r["id"]: r for r in csv.DictReader(open(HERE / "review.csv"))}
picks = {"baseline": res["picks_seed0"]["random"], "proposed": res["picks_seed0"]["combo"]}
K = res["B"]
assert all(len(v) == K for v in picks.values()) and 15 <= K <= 25

# --- quyền sử dụng ---
coco = json.load(open(COCO_ANN))
lic_name = {l["id"]: l["name"] for l in coco["licenses"]}
lic_url = {l["id"]: l["url"].replace("http:", "https:") for l in coco["licenses"]}
coco_img = {im["file_name"]: im for im in coco["images"]}
with (HERE / "rights_review.csv").open(encoding="utf-8", newline="") as f:
    audits = {r["sample_id"]: r for r in csv.DictReader(f)}
day4 = json.load(open(next(LAB.glob("Day4/*/src/lab/pool.json"))))
day4 = {e["file"]: e for k in ("persons", "persons_extra", "faces", "faces_extra") for e in day4[k]}


SOURCE_REVISIONS = {
    "Day2": "5bf7f8bbf42fdf2d65ef99cd8f5c275db1dcae8d",
    "Day6": "e73265a489bd3dca573af22d82371b675b6d3563",
}


def rights(r):
    """-> source_name, source_url, source_version, source_item_id, license_ref, rights_status, share_allowed"""
    name = Path(r["path"]).name
    repo = r["repo"]
    if repo in SOURCE_REVISIONS:
        _, repository, path = r["path"].split("/", 2)
        url = f"https://github.com/chuphu2004/{repository}/blob/{SOURCE_REVISIONS[repo]}/{path}"
    if repo == "Day6":
        return ("AI20K Day06 synthetic fixtures", url, "seed 42", Path(r["path"]).stem,
                "CC0-1.0 (synthetic, fixtures/*/manifest.csv)", "allowed", "yes")
    if repo == "Day2":
        return ("AI20K Day02 CCTV subset (UA-DETRAC)", url, "Day02", Path(r["path"]).stem,
                "CC-BY-4.0 theo Day02 README", "allowed", "yes")
    if repo == "Day10" and name in coco_img:
        im = coco_img[name]
        lic = lic_name[im["license"]]
        nd = "NoDerivs" in lic  # thumbnail/chú thích là bản phái sinh -> cần xem lại
        return ("COCO val2017", im["flickr_url"], "2017", str(im["id"]), lic, "allowed", "review" if nd else "yes")
    if repo == "Day4" and name in day4:
        e = day4[name]
        lic = e.get("license", "unknown")
        return ("COCO train2017 (qua Day04 pool.json)", e.get("source") or e.get("url", ""), "2017",
                name, lic, "allowed" if lic != "unknown" else "review", "yes" if lic != "unknown" and "ND" not in lic else "review")
    if repo == "Day9":
        return ("COCO val2017 (qua Day09, ảnh đã đổi tên)", "http://images.cocodataset.org/", "2017", name,
                "Day09 data/ATTRIBUTION.csv: CC BY 2.0 / CC BY-SA 2.0 / no known copyright / US Gov; chưa nối được coco_id từng ảnh",
                "allowed", "review")
    return (repo, "", "", name, "unknown", "review", "review")


def sha256(p):
    return hashlib.sha256((LAB / p).read_bytes()).hexdigest()


EV.mkdir(parents=True, exist_ok=True)
ids = [i for m in ("baseline", "proposed") for i in picks[m]]
hide = set()
manifest_rows = []
for i in dict.fromkeys(ids):
    r = pool[i]
    sn, url, ver, item, lic, st, share = rights(r)
    checksum = f"sha256:{sha256(r['path'])}"
    checked_on, checker = TODAY, CHECKER
    if i in audits:
        audit = audits[i]
        if audit["checksum"] != checksum:
            raise ValueError(f"{i}: ảnh khác với bản đã kiểm quyền")
        item = audit["coco_id"]
        im = coco_img[f"{int(item):012d}.jpg"]
        url = audit["source_page"] or im["flickr_url"]
        lic = f"{lic_name[im['license']]} ({lic_url[im['license']]}) — {audit['note']}"
        share = audit["share_allowed"]
        checked_on, checker = audit["checked_on"], audit["checked_by"]
    if share != "yes":
        hide.add(i)
    manifest_rows.append([i, sn, url, ver, item, TODAY, lic, st, "lab-noncommercial",
                          checked_on, checker, share, "none (evidence/sheet_*.jpg là thumbnail)",
                          checksum, "pool", r["group"]])

with open(C / "data_manifest.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["sample_id", "source_name", "source_url", "source_version", "source_item_id", "access_date", "license_ref",
                "rights_status", "approved_use", "rights_checked_on", "rights_checked_by", "share_allowed",
                "transformations", "checksum", "role", "group_id"])
    w.writerows(manifest_rows)

with open(EV / "selected.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["method", "rank", "sample_id", "verified", "reference", "scene_id"])
    for m, sel in picks.items():
        for k, i in enumerate(sel, 1):
            rv = review[i]
            w.writerow([m, k, i, "true" if rv["hard_visual"] == "1" else "false",
                        f"evidence/sheet_{m}.jpg; lab/review.csv", rv["scene_visual"] or "unknown"])

H = {i: int(r["dhash"], 16) for i, r in pool.items()}
stat = {}
with open(EV / "pairs.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["method", "left_id", "right_id", "near_duplicate", "reference"])
    for m, sel in picks.items():
        n = dup = 0
        for a, b in combinations(sel, 2):
            d = bin(H[a] ^ H[b]).count("1")
            nd = d <= HAM
            n += 1
            dup += nd
            w.writerow([m, a, b, str(nd).lower(), f"dHash={d}/64; evidence/sheet_{m}.jpg"])
        stat[m] = (dup, n)

import select_samples as ss  # noqa: E402  (vẽ lại sheet, che ảnh chưa rõ quyền chia sẻ)
idx = {r["id"]: k for k, r in enumerate(ss.pool)}
for m, sel in picks.items():
    ss.sheet([idx[i] for i in sel], f"public_{m}", review, hide)
    shutil.move(HERE / f"sheet_public_{m}.jpg", EV / f"sheet_{m}.jpg")

sub = json.load(open(C / "submission.json"))
sub["protocol"].update({
    "pool": f"lab-repos-day1-12-v2 ({len(pool)} ảnh: gộp trùng sha256, lược Day6 t10_domain_shift còn 5 ảnh/batch)",
    "baseline": {"name": "Chọn ngẫu nhiên đều", "seed": 0},
    "proposed": {"name": "Khử gần trùng dHash + k-means trên embedding YOLO26n + mỗi cụm lấy ảnh tin cậy thấp nhất", "seed": 0},
    "split_rule": "Cả hai cách chọn từ cùng kho ứng viên (role=pool), cùng K; kho = ảnh dữ liệu gốc gom từ các repo lab Day1–Day12, đã gộp trùng sha256.",
    "verification_rule": "Nhãn scene_id và verified lấy từ lượt rà của Phú (lab/review.csv). Đối chiếu với metadata và phiếu của Việt Anh (lab/review2.csv) trên 40 ảnh v2 bằng lab/agreement.py.",
    "k": K,
    "pair_review_rule": "Kiểm toàn bộ C(K,2) cặp mỗi cách bằng dHash 64-bit (gần trùng khi lệch ≤ 10 bit); 5 cặp gần nhất mỗi cách được xem lại bằng mắt.",
    "hard_sample_rule": "Mẫu khó khi người rà xác nhận có điều kiện làm khó gán nhãn: đêm/thiếu sáng, mưa, mờ/nhòe, lóa, IR/đen trắng, đối tượng bị che khuất, rất nhỏ hoặc chồng lấn. Ảnh nhiễu thuần không có gì để gán nhãn không tính là khó.",
})
json.dump(sub, open(C / "submission.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)

for m, sel in picks.items():
    rv = [review[i] for i in sel]
    hard = sum(r["hard_visual"] == "1" for r in rv)
    print(f"{m}: scene={len({r['scene_visual'] for r in rv})} meta_groups={len({pool[i]['group'] for i in sel})} "
          f"hard={hard}/{K} neardup={stat[m][0]}/{stat[m][1]}")
