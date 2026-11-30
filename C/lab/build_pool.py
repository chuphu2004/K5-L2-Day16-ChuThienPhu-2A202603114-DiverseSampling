"""Gom ảnh gốc từ mọi repo lab thành một kho chung: pool.csv (1 dòng / ảnh duy nhất theo sha256).

Nhãn `group` và `hard` lấy từ METADATA có sẵn của từng repo (tên batch, tier, pool.json, nhãn YOLO...),
độc lập với embedding dùng để chọn mẫu -> dùng làm bằng chứng kiểm tra độ đa dạng.
"""
import csv, hashlib, json, os
from collections import Counter
from pathlib import Path
from PIL import Image

# thư mục chứa các repo lab Day1..Day12; đổi bằng biến môi trường LAB_REPOS
LAB = Path(os.environ.get("LAB_REPOS", "/home/phu/Documents/AI20K/Lab repos"))
OUT = Path(__file__).resolve().parent
IMG = {".jpg", ".jpeg", ".png"}

# supercategory COCO theo chỉ số lớp YOLO 0..79
SUPER = (["person"] + ["vehicle"] * 8 + ["outdoor"] * 5 + ["animal"] * 10 + ["accessory"] * 5
         + ["sports"] * 10 + ["kitchen"] * 7 + ["food"] * 10 + ["furniture"] * 6 + ["electronic"] * 6
         + ["appliance"] * 5 + ["indoor"] * 7)
assert len(SUPER) == 80
SUPER = dict(enumerate(SUPER))
D9 = {0: "car", 1: "person", 2: "truck", 3: "bus"}


def imgs(d):
    return sorted(p for p in Path(d).iterdir() if p.suffix.lower() in IMG) if Path(d).is_dir() else []


def one(pattern):
    hits = sorted(LAB.glob(pattern))
    return hits[0] if hits else None


def dominant(label_file, names):
    if not label_file or not label_file.exists():
        return "empty"
    c = Counter(names.get(int(float(l.split()[0])), "badlabel") for l in label_file.read_text().splitlines() if l.strip())
    return c.most_common(1)[0][0] if c else "empty"


def rows():
    # Day2 — dashcam
    for split in ("train", "eval"):
        for p in imgs(one(f"Day2/*/dataset/images/{split}") or ""):
            yield p, "Day2", "Day2/dashcam", 0, ""
    # Day3 — 3 tier segmentation
    for tier in ("easy_semantic", "medium_instance", "hard_panoptic"):
        for p in imgs(one(f"Day3/*/data/tiers/{tier}/images") or ""):
            yield p, "Day3", f"Day3/{tier}", int(tier == "hard_panoptic"), "tier hard_panoptic" if tier == "hard_panoptic" else ""
    # Day4 — COCO person/face, nhóm khó ghi trong pool.json
    root = one("Day4/*/src/lab")
    pool = json.loads((root / "pool.json").read_text())
    meta = {e["file"]: ("person", e.get("group", "extra")) for e in pool["persons"] + pool["persons_extra"]}
    meta |= {e["file"]: ("face", e.get("kind", "extra")) for e in pool["faces"] + pool["faces_extra"]}
    hard4 = {"occluded", "back", "small", "crowd", "nghieng", "kinh_ram", "toc"}
    for d in (root / "images", root.parent.parent / "data/persons", root.parent.parent / "data/faces"):
        for p in imgs(d):
            kind, g = meta.get(p.name, ("face" if p.name.startswith("face") else "person", "extra"))
            yield p, "Day4", f"Day4/{kind}-{g}", int(g in hard4), f"pool.json group={g}" if g in hard4 else ""
    # Day6 — fixture tổng hợp
    fx = one("Day6/*/fixtures")
    for r in csv.DictReader(open(fx / "t02_raw_qc/images.csv")):
        yield fx / "t02_raw_qc" / r["path"], "Day6", f"Day6/t02-{r['light']}", int(r["light"] != "day"), f"light={r['light']}" if r["light"] != "day" else ""
    for p in imgs(fx / "t03_synthetic/originals"):
        yield p, "Day6", "Day6/t03-orig", 0, ""
    parent = {r["image_id"]: r["parent_image"] for r in csv.DictReader(open(fx / "t03_synthetic/holdout_transformed.csv"))}
    for p in imgs(fx / "t03_synthetic/holdout_transformed"):
        yield p, "Day6", "Day6/t03-orig", 0, f"parent={parent.get(p.stem, '')}"  # biến thể của ảnh gốc -> cùng cảnh
    for r in csv.DictReader(open(fx / "t05_near_duplicate/images.csv")):
        yield fx / "t05_near_duplicate" / r["path"], "Day6", f"Day6/t05-{r['camera_id']}", 0, ""
    for name in ("t06_release_gate", "t07_redaction", "t11_label_errors", "t13_rare_mining", "t14_auto_annotation"):
        for p in imgs(fx / name / "images"):
            yield p, "Day6", f"Day6/{name.split('_')[0]}", 0, ""
    for r in csv.DictReader(open(fx / "t10_domain_shift/images.csv")):
        b = r["batch_id"]
        yield fx / "t10_domain_shift" / r["path"], "Day6", f"Day6/t10-{b}", int(b != "b0_source"), f"domain shift {b}" if b != "b0_source" else ""
    # Day9 — traffic YOLO, nhóm = lớp chiếm đa số theo nhãn
    for split in ("raw", "test", "gold_val", "calib"):
        d = one(f"Day9/*/data/{split}")
        for p in imgs(d / "images"):
            dom = dominant(d / "labels" / f"{p.stem}.txt", D9)
            yield p, "Day9", f"Day9/traffic-{dom}", 0, ""
    # Day10 — COCO val2017, nhóm = supercategory chiếm đa số
    for sub in ("coco250", "coco250_calib"):
        d = one(f"Day10/*/data_source/{sub}")
        for p in imgs(d / "images/train2017"):
            yield p, "Day10", f"COCO/{dominant(d / 'labels/train2017' / f'{p.stem}.txt', SUPER)}", 0, ""
    for sub in ("coco_panoptic250", "coco_panoptic250_calib"):  # thường trùng sha với coco250 -> bị gộp
        for p in imgs(one(f"Day10/*/data_source/{sub}/images") or ""):
            yield p, "Day10", "COCO/panoptic", 0, ""
    # Day11 — road elements, tiền tố A/B
    for p in imgs(LAB / "Day11/data"):
        yield p, "Day11", f"Day11/road-{p.name[0]}", 0, ""
    # Day12 — DMS/OMS, ảnh IR coi là khó
    g = one("Day12/*/G09")
    for p in imgs(g / "oms"):
        ir = "_ir" in p.stem
        yield p, "Day12", f"Day12/oms-{'ir' if ir else 'rgb'}", int(ir), "infrared" if ir else ""
    for p in imgs(g / "driver"):
        yield p, "Day12", "Day12/driver", 0, ""


def dhash(p):
    g = Image.open(p).convert("L").resize((9, 8))
    px = list(g.tobytes())
    return sum(1 << i for i in range(64) if px[(i // 8) * 9 + i % 8] < px[(i // 8) * 9 + i % 8 + 1])


def main():
    # t10_domain_shift: mỗi batch chỉ giữ 5 ảnh khác nhau nhất (t10_keep.csv, sinh bởi trim_t10.py)
    keep = {(r["group"], r["file"]) for r in csv.DictReader(open(OUT / "t10_keep.csv"))} if (OUT / "t10_keep.csv").exists() else None
    seen, out, dup, bad, n, trimmed = {}, [], 0, [], 0, 0
    for p, repo, group, hard, note in rows():
        sha = hashlib.sha256(p.read_bytes()).hexdigest()
        if sha in seen:
            dup += 1
            continue
        seen[sha] = 1
        try:
            w, h = Image.open(p).size
            hsh = dhash(p)
        except Exception:  # ảnh hỏng (Day9 raw cố ý có) -> không đưa vào kho
            bad.append(str(p.relative_to(LAB)))
            continue
        n += 1  # id đánh theo mọi ảnh duy nhất -> id không đổi khi lược t10 (review.csv vẫn khớp)
        if keep is not None and group.startswith("Day6/t10-") and (group, p.name) not in keep:
            trimmed += 1
            continue
        out.append(dict(id=f"i{n - 1:04d}", repo=repo, group=group, hard_meta=hard, note=note,
                        w=w, h=h, dhash=f"{hsh:016x}", sha=sha[:16], path=str(p.relative_to(LAB))))
    with open(OUT / "pool.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(out[0]))
        wr.writeheader()
        wr.writerows(out)
    print(f"{len(out)} ảnh trong kho, {dup} bản trùng sha bị gộp, {len(bad)} ảnh hỏng bỏ qua: {bad}, "
          f"{trimmed} ảnh t10 bị lược")
    print(Counter(r["repo"] for r in out))
    print(f"{len({r['group'] for r in out})} nhóm cảnh (metadata), {sum(r['hard_meta'] for r in out)} ảnh khó theo metadata")


if __name__ == "__main__":
    main()
