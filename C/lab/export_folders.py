"""Xuất ảnh ra tong_hop_anh/: ca_kho/ và ca_trung/ (giữ mọi bản gốc trong từng nhóm trùng),
mỗi ảnh được ghép thêm dải chú thích bên dưới (lấy từ danh_sach.csv)."""
import csv, hashlib, shutil
from collections import defaultdict
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from build_pool import LAB, rows

HERE = Path(__file__).resolve().parent
OUT = HERE / "tong_hop_anh"
HAM = 10
shutil.rmtree(OUT, ignore_errors=True)
pool = list(csv.DictReader(open(HERE / "pool.csv")))
review = {r["id"]: r for r in csv.DictReader(open(HERE / "review.csv"))}
by_sha = {r["sha"]: r for r in pool}


def flat(rel):  # Day9/K5-.../data/raw/images/x.jpg -> Day9__data__raw__images__x.jpg (bỏ tên repo dài)
    parts = Path(rel).parts
    return "__".join(parts[:1] + parts[2:]) if len(parts) > 2 else "__".join(parts)


FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def wrap(dr, text, font, width):
    out, line = [], ""
    for word in text.split(" "):
        while dr.textlength(word, font=font) > width:  # từ quá dài (đường dẫn) -> cắt theo ký tự
            n = max(n for n in range(1, len(word) + 1) if dr.textlength(word[:n], font=font) <= width)
            out += [line] if line else []
            out.append(word[:n])
            line, word = "", word[n:]
        if line and dr.textlength(f"{line} {word}", font=font) > width:
            out.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    return out + [line]


def caption(img, lines, color):
    """Ghép dải chú thích dưới ảnh; ảnh gốc giữ nguyên phía trên."""
    img = img.convert("RGB")
    w, h = img.size
    font = ImageFont.truetype(FONT, max(12, w // 45))
    dr = ImageDraw.Draw(img)
    wrapped = [l for t in lines for l in wrap(dr, t, font, w - 16)]
    lh = int(font.size * 1.35)
    out = Image.new("RGB", (w, h + lh * len(wrapped) + 12), "white")
    out.paste(img, (0, 0))
    d = ImageDraw.Draw(out)
    d.rectangle([0, h, w, h + 4], fill=color)
    for k, t in enumerate(wrapped):
        d.text((8, h + 8 + k * lh), t, font=font, fill=color if k == 0 else "black")
    return out


def put(src_rel, dst_dir, prefix, lines, color):
    dst_dir.mkdir(parents=True, exist_ok=True)
    dst = dst_dir / (prefix + flat(src_rel))
    caption(Image.open(LAB / src_rel), lines + [f"Nguồn: {src_rel}"], color).save(dst, quality=92)
    return dst


log = []
# 1) ca khó: cờ khó từ metadata repo hoặc rà mắt
for r in pool:
    rv = review.get(r["id"], {})
    reasons = [x for x in (f"metadata: {r['note']}" if r["hard_meta"] == "1" else "",
                           f"rà mắt: {rv['comment']}" if rv.get("hard_visual") == "1" else "") if x]
    if reasons:
        sub = r["group"].replace("/", "_")
        d = put(r["path"], OUT / "ca_kho" / sub, r["id"] + "_",
                [f"CA KHÓ | {r['id']} | nhóm cảnh {r['group']}", "Lý do: " + "; ".join(reasons)], (200, 30, 30))
        log.append(("ca_kho", r["id"], r["group"], "; ".join(reasons), r["path"], d.relative_to(OUT)))

# 2a) trùng y hệt (sha256): mọi bản gốc đã bị gộp khi dựng pool
copies = defaultdict(list)
for p, *_ in rows():
    copies[hashlib.sha256(p.read_bytes()).hexdigest()[:16]].append(str(p.relative_to(LAB)))
for sha, paths in copies.items():
    if len(paths) > 1 and sha in by_sha:
        r = by_sha[sha]
        for rel in paths:
            d = put(rel, OUT / "ca_trung" / "trung_y_het_sha" / r["id"], "",
                    [f"CA TRÙNG Y HỆT (sha256) | nhóm {r['id']} | {r['group']}",
                     f"{len(paths)} file giống hệt từng byte ở các vị trí khác nhau trong repo"], (30, 90, 200))
            log.append(("trung_sha", r["id"], r["group"], f"{len(paths)} bản giống hệt byte", rel, d.relative_to(OUT)))

# 2b) gần trùng (dHash <= HAM), gom cụm union-find, giữ đủ thành viên
H = np.array([int(r["dhash"], 16) for r in pool], dtype=np.uint64)
par = list(range(len(pool)))


def root(i):
    while par[i] != i:
        par[i] = par[par[i]]
        i = par[i]
    return i


bits = np.bitwise_count(H[:, None] ^ H[None, :])
for a, b in zip(*np.nonzero(np.triu(bits <= HAM, 1))):
    par[root(a)] = root(b)
clusters = defaultdict(list)
for i in range(len(pool)):
    clusters[root(i)].append(i)
k = 0
for members in sorted((m for m in clusters.values() if len(m) > 1), key=len, reverse=True):
    k += 1
    name = f"cum_{k:03d}_{len(members)}anh"
    for i in members:
        r = pool[i]
        near = min((int(bits[i, j]), pool[j]["id"]) for j in members if j != i)
        d = put(r["path"], OUT / "ca_trung" / "gan_trung_dhash" / name, r["id"] + "_",
                [f"CA GẦN TRÙNG | {name} | {r['id']} | {r['group']}",
                 f"Gần nhất trong cụm: {near[1]}, dHash lệch {near[0]}/64 bit (ngưỡng ≤ {HAM})"], (200, 120, 0))
        log.append(("gan_trung", r["id"], r["group"], name, r["path"], d.relative_to(OUT)))

with open(OUT / "danh_sach.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["loai", "id", "group", "ly_do_hoac_cum", "nguon", "file_trong_folder"])
    w.writerows(log)
c = defaultdict(int)
for x in log:
    c[x[0]] += 1
print(dict(c), "| cụm gần trùng:", k)
