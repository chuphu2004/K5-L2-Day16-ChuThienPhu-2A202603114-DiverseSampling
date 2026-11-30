"""So sánh các chiến lược chọn B ảnh từ cùng một kho (pool.csv + features.npz).

Thuật toán chọn dùng embedding YOLO + độ tin cậy; bằng chứng đánh giá dùng thứ KHÁC:
nhóm cảnh/cờ khó từ metadata repo, cặp gần trùng theo dHash + quan hệ cha-con (t03), và rà mắt (review.csv).
"""
import csv, json, sys
from itertools import combinations
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)

HERE = Path(__file__).resolve().parent
from build_pool import LAB
B = int(sys.argv[1]) if len(sys.argv) > 1 else 20
HAM = 10  # dHash 64-bit: <=10 bit khác nhau coi là gần trùng

pool = list(csv.DictReader(open(HERE / "pool.csv")))
f = np.load(HERE / "features.npz")
assert list(f["ids"]) == [r["id"] for r in pool]
X = f["emb"] / np.linalg.norm(f["emb"], axis=1, keepdims=True)
U = 1.0 - f["maxconf"]  # độ không chắc chắn: không phát hiện được gì -> 1
H = np.array([int(r["dhash"], 16) for r in pool], dtype=np.uint64)
N = len(pool)


def family(r):  # ảnh biến đổi của t03 cùng họ với ảnh gốc
    n = r["note"]
    return n[7:] if n.startswith("parent=") else Path(r["path"]).stem if r["group"] == "Day6/t03-orig" else None


FAM = [family(r) for r in pool]


def ham(a, b):
    return int(np.bitwise_count(H[a] ^ H[b]))


def near_dup(a, b):
    return ham(a, b) <= HAM or (FAM[a] is not None and FAM[a] == FAM[b])


def kmeans(Xs, k, rng, iters=50):
    c = [Xs[rng.integers(len(Xs))]]  # k-means++
    for _ in range(k - 1):
        d = np.min(((Xs[:, None] - np.array(c)[None]) ** 2).sum(-1), 1)
        c.append(Xs[rng.choice(len(Xs), p=d / d.sum())])
    c = np.array(c)
    for _ in range(iters):
        lab = np.argmin(((Xs[:, None] - c[None]) ** 2).sum(-1), 1)
        c = np.array([Xs[lab == j].mean(0) if (lab == j).any() else c[j] for j in range(k)])
    return lab, c


def dedup_reps():
    """Gom gần trùng (dHash) thành cụm union-find, mỗi cụm giữ ảnh khó nhất (U cao nhất)."""
    par = list(range(N))

    def root(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    bits = np.bitwise_count(H[:, None] ^ H[None, :])
    for a, b in zip(*np.nonzero(np.triu(bits <= HAM, 1))):
        par[root(a)] = root(b)
    best = {}
    for i in range(N):
        r = root(i)
        if r not in best or U[i] > U[best[r]]:
            best[r] = i
    return np.array(sorted(best.values()))


REPS = None


def combo_pick(reps, count, rng):
    labels, _ = kmeans(X[reps], count, rng)
    clusters = [reps[labels == j] for j in range(count)]
    return np.array([group[np.argmax(U[group])] for group in clusters if len(group)])


def pick(method, seed):
    global REPS
    rng = np.random.default_rng(seed)
    if method == "random":
        return rng.choice(N, B, replace=False)
    if method == "lowconf":
        return np.lexsort((rng.random(N), -U))[:B]  # U giảm dần, hoà thì ngẫu nhiên
    if method == "kmeans":
        lab, c = kmeans(X, B, rng)
        return np.array([np.flatnonzero(lab == j)[np.argmin(((X[lab == j] - c[j]) ** 2).sum(1))] for j in range(B) if (lab == j).any()])
    if method == "kcenter":
        sel = [rng.integers(N)]
        d = ((X - X[sel[0]]) ** 2).sum(1)
        while len(sel) < B:
            sel.append(int(np.argmax(d)))
            d = np.minimum(d, ((X - X[sel[-1]]) ** 2).sum(1))
        return np.array(sel)
    if method in {"combo", "quota"}:
        if REPS is None:
            REPS = dedup_reps()
        if method == "combo":
            return combo_pick(REPS, B, rng)
        reserved = max(1, B // 4)
        base = combo_pick(REPS, B - reserved, rng)
        hard = np.array([i for i in REPS if pool[i]["hard_meta"] == "1"
                         and all(i != j and not near_dup(i, j) for j in base)])
        extra = combo_pick(hard, B - len(base), rng)
        return np.concatenate((base, extra))
    raise ValueError(method)


def metrics(sel):
    return dict(groups=len({pool[i]["group"] for i in sel}), repos=len({pool[i]["repo"] for i in sel}),
                neardup_pairs=sum(near_dup(a, b) for a, b in combinations(sel, 2)),
                hard_meta=float(np.mean([int(pool[i]["hard_meta"]) for i in sel])),
                lowconf=float(np.mean(U[sel] >= 0.75)))


def sheet(sel, name, review, hide=()):
    tw, th, cols = 240, 180, 5
    im = Image.new("RGB", (cols * tw, -(-len(sel) // cols) * (th + 30)), "white")
    dr = ImageDraw.Draw(im)
    for k, i in enumerate(sel):
        r = pool[i]
        x, y = (k % cols) * tw, (k // cols) * (th + 30)
        missing = not (LAB / r["path"]).exists()  # máy không có repo lab gốc -> vẫn chạy, ô xám
        if r["id"] in hide or missing:  # chưa rõ quyền chia sẻ -> không hiển thị ảnh gốc
            dr.rectangle([x + 3, y + 3, x + tw - 3, y + th - 3], fill=(200, 200, 200))
            msg = "thiếu ảnh gốc (LAB_REPOS)" if missing else "ẩn khi chia sẻ"
            dr.text((x + 12, y + th // 2 - 6), msg, fill="black", font=FONT)
        else:
            t = Image.open(LAB / r["path"]).convert("RGB")
            t.thumbnail((tw - 6, th - 6))
            im.paste(t, (x + 3, y + 3))
        rv = review.get(r["id"], {})
        tag = " ".join(t for t, on in (("KHÓ(mắt)", rv.get("hard_visual") == "1"), ("KHÓ(meta)", r["hard_meta"] == "1")) if on)
        dr.text((x + 4, y + th), f"{r['id']} {r['group']}", fill="black", font=FONT)
        dr.text((x + 4, y + th + 13), f"conf={1 - U[i]:.2f} {tag}", fill="red" if tag else "gray", font=FONT)
    im.save(HERE / f"sheet_{name}.jpg", quality=85)


def main():
    methods = ["random", "lowconf", "kmeans", "kcenter", "combo"]
    seeds = {"random": range(50)} | {m: range(10) for m in methods[1:]}
    review = {r["id"]: r for r in csv.DictReader(open(HERE / "review.csv"))} if (HERE / "review.csv").exists() else {}
    summary, picks = {}, {}
    for m in methods:
        runs = [metrics(pick(m, s)) for s in seeds[m]]
        summary[m] = {k: (float(np.mean([r[k] for r in runs])), float(np.std([r[k] for r in runs]))) for k in runs[0]}
        sel = [int(i) for i in pick(m, 0)]
        picks[m] = [pool[i]["id"] for i in sel]
        sheet(sel, m, review)
    pool_m = dict(groups=len({r["group"] for r in pool}), hard_meta=float(np.mean([int(r["hard_meta"]) for r in pool])),
                  lowconf=float(np.mean(U >= 0.75)), reps_after_dedup=len(REPS))
    json.dump(dict(B=B, ham=HAM, pool=pool_m, summary=summary, picks_seed0=picks), open(HERE / ("results.json" if B == 20 else f"results_B{B}.json"), "w"), indent=1)
    print("pool:", pool_m)
    print(f"{'method':8} " + " ".join(f"{k:>16}" for k in summary["random"]))
    for m in methods:
        print(f"{m:8} " + " ".join(f"{a:8.2f}±{s:<7.2f}" for a, s in summary[m].values()))
    if review:  # chỉ số theo rà mắt độc lập trên lần chọn seed 0
        print("\nrà mắt seed 0:")
        for m in methods:
            rv = [review[i] for i in picks[m] if i in review]
            print(f"{m:8} n={len(rv)} scenes_visual={len({r['scene_visual'] for r in rv})} "
                  f"hard_visual={np.mean([r['hard_visual'] == '1' for r in rv]):.2f} "
                  f"junk={sum(r['junk'] == '1' for r in rv)}")


def quota_experiment():
    runs = {}
    for method in ("random", "combo", "quota"):
        runs[method] = []
        for seed in range(10):
            chosen = pick(method, seed)
            if len(set(chosen)) != B:
                raise ValueError(f"{method}, seed {seed}: sai ngân sách {B}")
            runs[method].append(dict(seed=seed, **metrics(chosen),
                                     ids=[pool[i]["id"] for i in chosen]))
        print(method, {key: round(float(np.mean([r[key] for r in runs[method]])), 3)
                       for key in ("groups", "neardup_pairs", "hard_meta")})
    with (HERE / "results_quota.json").open("w", encoding="utf-8") as stream:
        json.dump(dict(k=B, runs=runs), stream, indent=1)
        stream.write("\n")


if __name__ == "__main__":
    if sys.argv[2:] == ["--quota"]:
        quota_experiment()
    else:
        main()
