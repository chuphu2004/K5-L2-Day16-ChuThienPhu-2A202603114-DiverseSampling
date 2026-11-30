"""Embedding + độ tin cậy cho mọi ảnh trong pool.csv, bằng một model chung (YOLO26n-seg, CPU) -> features.npz."""
import csv, sys
from pathlib import Path
import numpy as np
from ultralytics import YOLO

HERE = Path(__file__).resolve().parent
from build_pool import LAB
WEIGHTS = sys.argv[1] if len(sys.argv) > 1 else "/home/phu/models/yolo26n-seg.pt"

pool = list(csv.DictReader(open(HERE / "pool.csv")))
paths = [str(LAB / r["path"]) for r in pool]
model = YOLO(WEIGHTS)
emb, maxconf, ndet = [], [], []
for i in range(0, len(paths), 32):
    chunk = paths[i:i + 32]
    emb += [e.numpy() for e in model.embed(chunk, imgsz=320, verbose=False)]
    for r in model.predict(chunk, conf=0.05, imgsz=640, verbose=False):
        c = r.boxes.conf.numpy()
        maxconf.append(float(c.max()) if len(c) else 0.0)
        ndet.append(int((c >= 0.25).sum()))
    print(f"{i + len(chunk)}/{len(paths)}", flush=True)
np.savez(HERE / "features.npz", ids=[r["id"] for r in pool], emb=np.stack(emb).astype(np.float32),
         maxconf=np.array(maxconf), ndet=np.array(ndet))
