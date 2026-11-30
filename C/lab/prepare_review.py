"""Chuẩn bị ảnh chỉ mang ID và phiếu trống cho người rà thứ hai."""
import csv
import hashlib
import os
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
OUT = HERE / "review2_v2_private"


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    lab = Path(os.environ["LAB_REPOS"])
    pool = {row["id"]: row for row in rows(HERE / "pool.csv")}
    manifest = {row["sample_id"]: row for row in rows(HERE.parent / "data_manifest.csv")}
    ids = sorted({row["sample_id"] for row in rows(HERE.parent / "evidence/selected.csv")})
    Random(16).shuffle(ids)
    OUT.mkdir(mode=0o700, exist_ok=True)
    images = OUT / "images"
    images.mkdir(exist_ok=True)
    for key in ids:
        source = lab / pool[key]["path"]
        data = source.read_bytes()
        if "sha256:" + hashlib.sha256(data).hexdigest() != manifest[key]["checksum"]:
            raise ValueError(f"{key}: SHA-256 sai ({source})")
        (images / (key + source.suffix.lower())).write_bytes(data)

    scenes = sorted({row["scene_visual"] for row in rows(HERE / "review.csv")})
    (OUT / "scene_labels.txt").write_text("\n".join(scenes) + "\n", encoding="utf-8")
    sheet = OUT / "review2.csv"
    if not sheet.exists():
        with sheet.open("x", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["id", "scene_visual", "hard_visual", "junk", "comment"])
            writer.writerows((key, "", "", "", "") for key in ids)
    print(f"{len(ids)} ảnh đã khớp SHA-256. Phiếu rà: {sheet}")


if __name__ == "__main__":
    main()
