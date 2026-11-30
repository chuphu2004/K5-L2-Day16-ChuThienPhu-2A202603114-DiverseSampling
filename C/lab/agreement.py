"""Tính mức đồng thuận trên đúng các ảnh đã chọn, ghép hai lần rà theo ID."""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
HEADER = ["id", "scene_visual", "hard_visual", "junk", "comment"]


def read_review(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != HEADER:
            raise ValueError(f"{path.name}: sai tiêu đề cột")
        reviews = {}
        for row in reader:
            key = row["id"]
            if key in reviews:
                raise ValueError(f"{path.name}: ID bị lặp {key}")
            reviews[key] = row
        return reviews


def report(first, second, ids):
    if set(second) != ids or not ids <= first.keys():
        raise ValueError("Hai phiếu phải có đủ ID đã chọn, phiếu lần hai chỉ chứa các ID này")
    labels = {row["scene_visual"] for row in first.values()} - {""}
    for review in (first, second):
        for key in ids:
            row = review[key]
            if (row["scene_visual"] not in labels or row["hard_visual"] not in {"0", "1"}
                    or row["junk"] not in {"0", "1"}):
                raise ValueError(f"{key}: thiếu nhãn hoặc giá trị ngoài bộ nhãn")

    n = len(ids)
    hard_matches = sum(first[i]["hard_visual"] == second[i]["hard_visual"] for i in ids)
    scene_matches = sum(first[i]["scene_visual"] == second[i]["scene_visual"] for i in ids)
    hard1, hard2 = (sum(r[i]["hard_visual"] == "1" for i in ids) for r in (first, second))
    expected = (hard1 * hard2 + (n - hard1) * (n - hard2)) / n**2
    kappa = (hard_matches / n - expected) / (1 - expected) if expected != 1 else None
    print("hard_visual: Cohen’s κ =", f"{kappa:.3f}" if kappa is not None else "không xác định (pe = 1)",
          f"(khớp {hard_matches}/{n})")
    print(f"scene_visual: khớp {scene_matches}/{n} ({scene_matches/n:.1%})")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("review2", nargs="?", type=Path, default=None)
    parser.add_argument("--v1", action="store_true", help="Tính trên hai phiếu và danh sách chọn của kho v1")
    args = parser.parse_args()
    folder = HERE / "v1" if args.v1 else HERE
    selection = folder / "selected.csv" if args.v1 else HERE.parent / "evidence/selected.csv"
    with selection.open(encoding="utf-8", newline="") as stream:
        selected = {row["sample_id"] for row in csv.DictReader(stream)}
    try:
        report(read_review(folder / "review.csv"), read_review(args.review2 or folder / "review2.csv"), selected)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
