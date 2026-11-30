# Lab C (Day 16): Spending the labeling budget on a diverse sample

**Research question:** which way of choosing 15–25 images gives the most distinct scenes while still keeping the hard cases?

## 1. Image pool: aggregated from every lab repo

`build_pool.py` collects the **original dataset images** from each repo and leaves out derived files: masks, viz, report/docs images, copies under `work/`, `runs/` and `delivery/`. Duplicates by sha256 are merged.

| Repo | Unique images | Source | Scene group (metadata) | "Hard" flag (metadata) |
|---|---|---|---|---|
| Day2 | 60 | `dataset/images/{train,eval}` dashcam | `Day2/dashcam` | — |
| Day3 | 8 | `data/tiers/*` | tier | `hard_panoptic` |
| Day4 | 230 | `src/lab/images` (COCO person/face) | group/kind in `pool.json` | occluded, back, small, crowd, nghieng, kinh_ram, toc |
| Day6 | 979 | synthetic `fixtures/t02…t14` | fixture + light/camera/batch | light ≠ day, t10 batch ≠ b0_source |
| Day9 | 384 | `data/{raw,test,gold_val,calib}` traffic | majority class from YOLO labels | — |
| Day10 | 278 | COCO val2017 (`coco250` + calib; the panoptic copy is merged by sha) | majority COCO supercategory | — |
| Day11 | 28 | `Day11/data` road | prefix A/B | — |
| Day12 | 26 | `G09/oms`, `G09/driver` | oms-rgb / oms-ir / driver | IR images |

**Totals:** 1,993 unique images, 386 duplicates merged by sha, 2 corrupt images dropped (Day9 `img_0010`, `img_0136`). There are **58 scene groups** by metadata, and 18.2% of images are flagged hard by metadata. Day1 and Day5 have only report screenshots and charts, so they contribute nothing. Day7 has no images.

The pool really does have many similar images. With dHash, **366 pairs are near-duplicates** (≤10 of 64 bits differ), mostly the synthetic Day6 t02, t03 and t05 images and the Day12 IR/RGB pairs. **1,781 representatives** remain after collapsing near-duplicates.

## 2. Experimental design

- **Same pool, same budget:** B = 20 (also run at 15 and 25).
- **Selection features:** the embedding and confidence from **one shared model**, YOLO26n-seg (`features.py`, CPU). Uncertainty is `U = 1 − max confidence`; an image with no detections gets U = 1.
- **Methods compared:**

| Method | Description |
|---|---|
| `random` | Uniform random sample (baseline), 50 seeds |
| `lowconf` | Only the B images with the lowest confidence (baseline), 10 seeds to break ties |
| `kmeans` | k-means (k = B) on the embeddings, taking the image nearest each centroid |
| `kcenter` | Farthest-point greedy (k-center) |
| `combo` (proposed) | Collapse near-duplicates by dHash → k-means (k = B) on the representatives → in each cluster, take the image with **the lowest confidence** |

**Evidence is not the algorithm's own score.** The `lowconf` column is only a reference value. The real evidence comes from three sources that are independent of the embedding:

1. Scene groups and hard flags from **each repo's own metadata**.
2. **Near-duplicate pairs** by dHash plus the parent→transformed relation in t03. The dHash threshold was checked: random pairs fall under it only 0.05% of the time, and 66% of t03 parent–child pairs are caught.
3. A **by-eye review** of the 96 distinct images that the 5 methods chose at seed 0 (`review.csv`): visual scene label, whether the image is actually hard, and whether it is junk that can't be labeled.

## 3. Results (B = 20, mean ± std over seeds)

| Method | Scene groups (metadata) ↑ | Repos ↑ | Near-duplicate pairs ↓ | Hard rate (metadata) | Model low-conf rate (reference only) |
|---|---|---|---|---|---|
| random | 14.6 ± 1.6 | 4.9 | 0.06 | **0.18 ± 0.10** | 0.26 |
| lowconf | 8.4 ± 0.9 | **1.0** | 0.50 | 0.08 | 1.00 |
| kmeans | 14.0 ± 0.8 | **5.9** | 0 | 0.12 | 0.23 |
| kcenter | 12.6 ± 0.9 | 4.7 | 0 | 0.08 | 0.15 |
| **combo** | **16.4 ± 0.9** | 5.4 | **0** | 0.10 | 0.65 |

Same picture at the other budgets (scene groups for random / lowconf / combo):

- **B = 15:** 11.5 / 7.3 / **13.6**
- **B = 25:** 17.2 / 9.3 / **19.4**

**By-eye review (seed 0, n = 20 per method):**

| Method | Visual scene types | Truly hard | Junk (pure noise) |
|---|---|---|---|
| random | 11 | 10/20 | 0 |
| lowconf | 9 (all synthetic roads) | 10/20 | **2** |
| kmeans | **14** | 8/20 | 0 |
| kcenter | 12 | 9/20 | 0 |
| combo | **14** | 8/20 | 0 |

**Chosen images:** see `sheet_<method>.jpg`. Each tile shows the id, metadata group, confidence and, in red, `HARD` if the image is flagged hard.

## 4. Conclusions

1. **Diversity:** `combo` gives the most scene groups at every budget, about 1.8 to 2.2 more groups than random. On top of that, the std is lower, there are 0 near-duplicate pairs, and the by-eye review agrees: 14 scene types versus 11 for random. Plain `kmeans` is also good, covers the most repos, and is cheap.
2. **Choosing only low-confidence images is a trap.** In every seed, all 20 images came from **Day6 (synthetic)**. YOLO gets confidence near 0 on synthetic images because of the domain gap, not because they are hard. On top of that, 2 of the 20 were pure noise images that can't be labeled at all. The near-duplicate pair rate was also the highest (0.5).
3. **Hard cases are not kept better than random:**
   - **Metadata:** combo flags 10% of its picks as hard, versus 18% for random.
   - **By eye:** 8 hard images out of 20 for combo, versus 10 out of 20 for random.

   The reason is that YOLO's uncertainty signal doesn't match what is actually hard. The real hard cases in metadata (occluded, night, IR) often have *high* confidence. One example is Day4 `person-occluded`, at conf ≈ 0.85.
4. **Recommendation:** use `combo` for coverage (more scenes, no duplicates). To keep hard cases, reserve a separate quota, for example 5 of the 20 images, for hard cases taken from the **condition tags that are already in metadata** (night, rain, IR, occluded). Don't rely on the confidence of an off-domain model.

## 5. Limitations

- The embedding comes from a small detection model (YOLO26n), not CLIP. It separates "synthetic vs real" well, but it is weak at telling scenes apart *within* the COCO images.
- Metadata groups don't have the same granularity in every repo. For example, Day9 is grouped by majority class, and COCO by supercategory.
- The by-eye review covers only seed 0 (n = 20 per method), was done by one reviewer, and judging "hard" is subjective.

## Reproducing

```bash
PY=/home/phu/Documents/AI20K/cvat-autolabel/.venv/bin/python  # has ultralytics/torch
$PY build_pool.py          # -> pool.csv
$PY features.py            # -> features.npz (~5 min CPU)
$PY select_samples.py 20   # -> results.json, sheet_*.jpg (reads review.csv if present)
```
