"""Chạy một lần: chọn 5 ảnh khác nhau nhất mỗi batch Day6 t10_domain_shift (k-center trên embedding YOLO)
-> t10_keep.csv; build_pool.py chỉ giữ các ảnh này. Ưu tiên ảnh đã rà mắt làm điểm xuất phát."""
import csv
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
KEEP = 5
pool = list(csv.DictReader(open(HERE / "pool.csv")))
f = np.load(HERE / "features.npz")
assert list(f["ids"]) == [r["id"] for r in pool]
X = f["emb"] / np.linalg.norm(f["emb"], axis=1, keepdims=True)
reviewed = {r["id"] for r in csv.DictReader(open(HERE / "review.csv"))}

rows = []
for g in sorted({r["group"] for r in pool if r["group"].startswith("Day6/t10-")}):
    idx = [i for i, r in enumerate(pool) if r["group"] == g]
    E = X[idx]
    rv = [k for k, i in enumerate(idx) if pool[i]["id"] in reviewed]
    start = rv[0] if rv else int(np.argmin(((E - E.mean(0)) ** 2).sum(1)))  # không có ảnh rà mắt -> ảnh gần tâm batch
    sel = [start]
    d = ((E - E[start]) ** 2).sum(1)
    for k in rv[1:]:  # giữ mọi ảnh đã rà mắt (nếu còn chỗ)
        if len(sel) < KEEP:
            sel.append(k)
            d = np.minimum(d, ((E - E[k]) ** 2).sum(1))
    while len(sel) < KEEP:
        sel.append(int(np.argmax(d)))
        d = np.minimum(d, ((E - E[sel[-1]]) ** 2).sum(1))
    assert len(set(sel)) == KEEP
    rows += [(pool[idx[k]]["id"], g, Path(pool[idx[k]]["path"]).name) for k in sel]

with open(HERE / "t10_keep.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["id", "group", "file"])
    w.writerows(rows)
print(len(rows), "ảnh giữ lại:", [r[0] for r in rows])
