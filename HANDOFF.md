# HANDOFF: Day 16 · Đề C (giao cho Nguyễn Việt Anh, 2A202603095)

> File này viết để **AI agent của teammate** đọc và làm tiếp. Agent không có lịch sử hội thoại trước đó, cũng không có thư mục `Lab repos/Day1..Day12` trên máy của Phú. Mọi thứ cần biết đều nằm trong file này và trong repo.
> Người giao việc là Chu Thiện Phú (2A202603114). Phú đang bận lab Day 8, 13, 14. Khi cần hỏi, nhắn Phú; khi xong, mở PR để Phú review.

## 1. Bối cảnh

- **Đề C (Day 16):** chọn mẫu đa dạng trong ngân sách gán nhãn. Từ một kho ảnh có nhiều ảnh giống nhau, chọn **K = 20** ảnh sao cho được nhiều cảnh khác nhau mà vẫn giữ được ca khó. So sánh với đối chứng trên cùng kho và cùng K.
- **Repo:** https://github.com/chuphu2004/K5-L2-Day16-ChuThienPhu-2A202603114-DiverseSampling

  ```bash
  git clone https://github.com/chuphu2004/K5-L2-Day16-ChuThienPhu-2A202603114-DiverseSampling.git
  cd K5-L2-Day16-ChuThienPhu-2A202603114-DiverseSampling
  ```

- **Mẫu nộp:** `K5-L2-Day16-Mau-Nop-Bai-A-E-v02`, thư mục `C/`. Đọc phần đầu `C/README.md` để biết quy định của mẫu.

### Đã làm xong (đang ở `main`)

| File | Nội dung |
|---|---|
| `C/submission.json` | `schema=day16-codex-v1`, `track=C`, `group_id=2A202603114`, `status=completed`, `k=20`, protocol đã điền |
| `C/data_manifest.csv` | 40 ảnh (20 baseline + 20 proposed), mỗi ảnh có nguồn, giấy phép và `checksum` sha256 |
| `C/evidence/selected.csv` | 2 × 20 dòng; `verified` và `scene_id` lấy từ lần rà mắt của Phú (`C/lab/review.csv`) |
| `C/evidence/pairs.csv` | 190 cặp mỗi cách, kiểm bằng dHash 64-bit (gần trùng khi lệch ≤ 10 bit) |
| `C/evidence/sheet_baseline.jpg`, `C/evidence/sheet_proposed.jpg` | Ảnh đã chọn; 11 ảnh chưa rõ quyền bị che xám |
| `C/README.md` | Khung báo cáo đã điền đủ 6 mục |

Hai cách được so sánh:
- **Baseline:** chọn ngẫu nhiên, seed 0.
- **Proposed:** khử gần trùng bằng dHash, rồi k-means trên embedding YOLO26n-seg, rồi trong mỗi cụm lấy ảnh có độ tin cậy thấp nhất (seed 0).

Kho ứng viên có **1.783 ảnh**, gom từ các repo lab Day1–Day12 của Phú (1.993 ảnh duy nhất theo sha256, rồi lược fixture Day6 `t10_domain_shift` còn 5 ảnh/batch theo `C/lab/t10_keep.csv`).

### Số liệu chính (seed 0, K = 20)

| Chỉ số | Baseline | Proposed |
|---|---|---|
| Nhóm cảnh khi rà mắt (`scene_id` khác nhau) | 11 | **16** |
| Nhóm cảnh theo metadata repo | 12 | **16** |
| Cặp gần trùng / cặp đã kiểm | 0/190 | 0/190 |
| Mẫu khó đã xác minh (`verified=true`) | **11/20** | 10/20 |

Khi chạy nhiều seed, số nhóm cảnh theo metadata là random 13,8 ± 2,0 và proposed 15,9 ± 0,8 (xem `C/lab/results.json`; K = 15/25 ở `results_B15.json`, `results_B25.json`).

Kết luận hiện tại: cách đề xuất đa dạng hơn, nhưng **không** giữ ca khó tốt hơn ngẫu nhiên, vì độ tin cậy của YOLO không phản ánh độ khó thật.

## 2. Việc còn lại

Làm theo thứ tự (a) → (f). Mục (d) là tuỳ chọn.

**(a) Điền đóng góp của Việt Anh**
- Trong `C/README.md`, mục `### Demo và đóng góp`, dòng `| Nguyễn Việt Anh (2A202603095) | _[CẦN ĐIỀN: việc đã làm]_ |`, thay phần trong ngoặc bằng những việc thực tế đã làm (ví dụ các mục b, c, e bên dưới).
- **Xong khi:** README không còn chuỗi `CẦN ĐIỀN`.

**(b) Rà mắt độc lập lần 2 cho 40 ảnh**
- Người thứ hai rà 40 `sample_id` có trong `C/evidence/selected.csv` (gồm cả baseline và proposed). Rà **độc lập**: không xem `review.csv` trước khi điền.
- Ghi kết quả vào **`C/lab/review2.csv`**, dùng đúng header của `review.csv`:
  ```
  id,scene_visual,hard_visual,junk,comment
  ```
  - `hard_visual`: `1` nếu ảnh khó (đêm/thiếu sáng, mưa, mờ/nhòe, lóa, IR/đen trắng, bị che khuất, vật rất nhỏ hoặc chồng lấn), `0` nếu không.
  - `junk`: `1` nếu ảnh là nhiễu, không có gì để gán nhãn.
  - `scene_visual`: dùng cùng bộ nhãn cảnh với `review.csv`, ví dụ `synth-road-night`, `real-road`, `real-animal`… Xem danh sách bằng `cut -d, -f2 C/lab/review.csv | sort -u`.
- Tính trên 40 ảnh:
  - **Cohen's kappa** cho `hard_visual` giữa `review.csv` (người 1) và `review2.csv` (người 2).
  - **Tỷ lệ khớp `scene_visual`**: số ảnh trùng nhãn chia 40.
  - Viết script nhỏ, ví dụ `C/lab/agreement.py`, chỉ cần numpy/csv. Công thức kappa: `κ = (po − pe) / (1 − pe)`.
- Ghi kết quả vào `C/README.md`:
  - Một dòng trong mục `### Đối chứng và kết quả`, phần "Cách kiểm chứng".
  - Sửa câu giới hạn "Việc rà mắt chỉ do 1 người làm" trong mục `### Phân tích lỗi và bước tiếp theo`.
- **Xong khi:** có `review2.csv` đủ 40 dòng, README có giá trị κ và tỷ lệ khớp kèm tử số/mẫu số, script tính được commit.
- **Không** tự sửa `review.csv` hay `selected.csv` theo người 2. Nếu hai người lệch nhau nhiều thì báo Phú.
- Muốn xem ảnh để rà: xem mục 5, "Biện pháp thay thế".

**(c) Xác minh quyền của 11 ảnh có `share_allowed=review`** (trong `C/data_manifest.csv`)
- 7 ảnh từ Day9, là COCO val2017 nhưng đã bị đổi tên nên chưa nối được `coco_id`. Cần tìm `coco_id` và giấy phép thật của từng ảnh:

  | sample_id | source_item_id (tên trong Day9) |
  |---|---|
  | i1287 | img_0012.jpg |
  | i1334 | img_0061.jpg |
  | i1362 | img_0090.jpg |
  | i1651 | calib_027.jpg |
  | i1335 | img_0062.jpg |
  | i1507 | test_020.jpg |
  | i1645 | calib_021.jpg |

- 4 ảnh COCO có giấy phép NoDerivs: `i1761` (coco id 11615), `i1671` (coco id 1425), `i1692` (coco id 3255), `i1716` (coco id 6614). Ảnh thumbnail hoặc ảnh có chú thích được coi là bản phái sinh, nên mặc định để `review`. Cần quyết định giữ `review` hay đổi.
- Cột `rights_checked_by` hiện ghi `Chu Thien Phu` cho cả 40 dòng. Người nào kiểm lại thì cập nhật tên người đó và ngày `rights_checked_on`.
- **Xong khi:** mỗi dòng trong 11 dòng có giấy phép cụ thể và `share_allowed` là `yes` hoặc `no` có lý do, hoặc vẫn là `review` kèm ghi chú vì sao.
- Chỉ bỏ che xám trong `evidence/sheet_*.jpg` cho những ảnh có `share_allowed=yes`. Sheet được vẽ lại bằng `make_submission.py`; nếu không chạy lại được script đó thì để nguyên sheet.

**(d) Tuỳ chọn: cải tiến đã nêu trong README, mục "Bước tiếp theo"**
1. **Hạn ngạch ca khó:** dành khoảng 5/20 ảnh cho ca khó, chọn theo tag metadata có sẵn (cột `hard_meta`/`note` trong `C/lab/pool.csv`: đêm, mưa, IR, che khuất…), 15 ảnh còn lại dùng cách proposed hiện tại.
   - Thêm thành một method mới trong `pick()` của `select_samples.py`. Giữ nguyên các method cũ để số liệu đã nộp không đổi.
   - Báo số nhóm cảnh, số cặp gần trùng và tỷ lệ khó so với random/combo.
2. **Đổi embedding:** thử CLIP hoặc DINOv2 thay cho YOLO26n.
   - Viết ra file riêng, ví dụ `features_clip.npz`, **không ghi đè** `features.npz`.
   - Cách này cần ảnh gốc của cả 1.783 ảnh.
- **Xong khi:** có thêm một bảng kết quả trong README, ghi rõ là "thử thêm", không thay kết quả chính trừ khi Phú đồng ý.

**(e) Chuẩn bị demo**
- Lệnh demo, chạy trong `C/lab`: `python select_samples.py 20`. Lệnh này in bảng 5 cách × nhiều seed, rồi phần "rà mắt seed 0".
- Lưu ý: script vẽ `sheet_*.jpg` từ ảnh gốc, nên cần ảnh trên máy (xem mục 3 và 5).
- Mở `C/evidence/sheet_baseline.jpg` và `C/evidence/sheet_proposed.jpg` để so trực tiếp.
- Ca sai cần giải thích là **`i0081`** (baseline, rank 20, `scene_id=real-people-indoor`, `verified=true`):
  - Ảnh có người bị che khuất, Day4 group `person-occluded`, nhưng YOLO cho conf ≈ 0,86. Vì vậy proposed, vốn ưu tiên conf thấp, sẽ bỏ qua nó dù đây là ca khó thật.
  - Ngược lại, ảnh mô phỏng ban ngày rất dễ (`i1007`, `i0566`) lại có conf = 0 do khác miền dữ liệu.
  - Đây là lý do cần hạn ngạch ca khó theo tag (mục d).
- **Xong khi:** chạy được lệnh demo và nói được ca sai trong khoảng 1 phút.

**(f) Kiểm lại định dạng nộp**
- Giữ nguyên tên tệp: `submission.json`, `data_manifest.csv`, `evidence/selected.csv`, `evidence/pairs.csv`.
- Giữ nguyên header CSV đúng như mẫu:
  - `data_manifest.csv`:
    ```
    sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id
    ```
  - `selected.csv`: `method,rank,sample_id,verified,reference,scene_id`
  - `pairs.csv`: `method,left_id,right_id,near_duplicate,reference`
- `submission.json`: giữ `"schema": "day16-codex-v1"` và `"track": "C"`; `k` phải bằng số dòng của mỗi method trong `selected.csv`.
- Cờ dùng `true`/`false`. `rights_status` chỉ nhận `allowed`, `review`, `blocked`. `share_allowed` chỉ nhận `yes`, `no`, `review`. Mọi `sample_id` trong `selected.csv` phải có trong `data_manifest.csv` với `role=pool`. Cả `left_id` và `right_id` trong `pairs.csv` phải có trong `selected.csv` với cùng `method`. CSV lưu dạng UTF-8.
- **Xong khi:** một script kiểm nhanh (pandas hoặc csv) xác nhận tất cả các điều trên.

## 3. Pipeline (thư mục `C/lab/`)

```
build_pool.py → features.py → select_samples.py → make_submission.py → export_folders.py (tuỳ chọn)
```

| Bước | Vào | Ra | Cần ảnh gốc? |
|---|---|---|---|
| `build_pool.py` | Ảnh và metadata của các repo `Day*/` dưới `LAB_REPOS` | `pool.csv` (id, repo, group, hard_meta, note, w, h, dhash, sha, path) | **Có** |
| `features.py [weights]` | `pool.csv`, ảnh, model YOLO26n-seg | `features.npz` (emb, maxconf, ndet) | **Có**, kèm ultralytics/torch |
| `select_samples.py 20` | `pool.csv`, `features.npz`, `review.csv` | `results.json`, `sheet_*.jpg` | Phần tính số liệu thì **không**; phần vẽ `sheet_*.jpg` thì **có** |
| `make_submission.py` | `results.json`, `pool.csv`, `review.csv`, `C/submission.json`, `instances_val2017.json`, `Day4/*/src/lab/pool.json` | `C/submission.json`, `C/data_manifest.csv`, `C/evidence/*` | **Có** (đọc ảnh để tính sha256 và vẽ sheet) |
| `export_folders.py` | `pool.csv`, `review.csv`, ảnh | `tong_hop_anh/` (bị gitignore) | **Có** |

Lược Day6 `t10_domain_shift`: `trim_t10.py` (chạy một lần, đã chạy) chọn 5 ảnh khác nhau nhất mỗi batch → `t10_keep.csv`; `build_pool.py` đọc file này để bỏ 210 ảnh t10 còn lại, giữ nguyên mã ảnh `iXXXX`. Không chạy lại `trim_t10.py` trừ khi muốn đổi danh sách.

Các file đã commit: `pool.csv`, `features.npz`, `review.csv`, `results.json`, `results_B15.json`, `results_B25.json`, `t10_keep.csv`. Nhờ đó, phần tính toán chọn mẫu và chỉ số **không cần** chạy lại hai bước `build_pool.py` và `features.py`.

**Lưu ý:** `select_samples.py` chạy được cả khi máy không có ảnh gốc. Ảnh thiếu được vẽ thành ô xám "thiếu ảnh gốc (LAB_REPOS)" trong `C/lab/sheet_*.jpg`, còn số liệu và `results.json` không đổi (đã kiểm tra với `LAB_REPOS=/nonexistent`). Riêng `make_submission.py` vẫn cần ảnh gốc, vì phải tính sha256.

## 4. Cần chuẩn bị

- **Python:** 3.10 trở lên (máy Phú dùng 3.10.12).
- **numpy ≥ 2:** code dùng `np.bitwise_count`. Máy Phú dùng 2.2.6.
- **Pillow:** máy Phú dùng 12.3.0.
- **ultralytics + torch:** chỉ cần cho `features.py`. Máy Phú dùng ultralytics 8.4.208 và torch 2.14.1+cpu.
  - Weights mặc định trỏ tới `/home/phu/models/yolo26n-seg.pt`, nên hãy truyền đường dẫn khác: `python features.py yolo26n-seg.pt`. Ultralytics sẽ tự tải nếu chỉ đưa tên file.
- **Font DejaVuSans:** `select_samples.py` và `export_folders.py` hardcode đường dẫn `/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf`.
- **`instances_val2017.json`** (annotations COCO 2017): `make_submission.py` đọc file này qua biến `COCO_ANN`. Mặc định là `/home/phu/datasets/coco_raw/annotations/instances_val2017.json`.
- **Biến môi trường:**
  - `LAB_REPOS`: thư mục chứa `Day1..Day12`. Mặc định là `/home/phu/Documents/AI20K/Lab repos`, không tồn tại trên máy teammate.
  - `RIGHTS_CHECKER`: tên ghi vào cột `rights_checked_by`. Mặc định là `Chu Thien Phu`.
  - `COCO_ANN`: như ở trên.
- **Quyền push:** repo thuộc `chuphu2004`. **Gửi GitHub username cho Phú** để được thêm làm collaborator. Trước khi có quyền thì fork repo rồi mở PR từ fork.

## 5. Biện pháp thay thế

| Thiếu | Cách xử lý |
|---|---|
| Không có `Lab repos` của Phú | Dùng `Lab repos` của chính mình (cùng khoá, cùng dataset) và đặt `LAB_REPOS=...`. Trước khi dùng, so sha256 của ảnh với cột `checksum` trong `C/data_manifest.csv` (dạng `sha256:<hex>`) để chắc là cùng ảnh. Đường dẫn trong `pool.csv` phải khớp cấu trúc `Day*/<tên repo>/...`; nếu tên thư mục repo khác thì tạo symlink. |
| Chỉ cần xem 40 ảnh để rà mắt (việc b) | Ảnh COCO: mở `source_url` (Flickr) hoặc `http://images.cocodataset.org/val2017/<12 chữ số coco id>.jpg` với `source_item_id` trong `data_manifest.csv`. Ảnh Day6 mô phỏng và Day2: xem trên `C/evidence/sheet_*.jpg`. Ảnh Day9 đổi tên: lấy từ repo Day9 của mình (`data/{raw,test,gold_val,calib}/images/<source_item_id>`). |
| Ảnh có `share_allowed=review` bị che trong sheet | Xem bằng `source_url` hoặc từ repo Day9 của mình. **Không** commit ảnh đó vào repo. |
| `select_samples.py` thiếu ảnh gốc | Không cần sửa gì: ô ảnh thành màu xám, số liệu vẫn đúng. Chỉ cần ảnh gốc khi muốn nhìn ảnh để rà mắt. |
| Không có GPU | Chạy CPU là đủ: `features.py` mất khoảng 5 phút cho khoảng 2.000 ảnh. |
| Không cài được ultralytics/torch | Bỏ qua `features.py` và dùng `features.npz` đã commit. |
| Thiếu font DejaVu | `sudo apt install fonts-dejavu-core`, hoặc sửa hằng `FONT` sang một font TTF có hỗ trợ tiếng Việt. |
| Thiếu `instances_val2017.json` | Tải `annotations_trainval2017.zip` từ cocodataset.org rồi đặt `COCO_ANN=...`. Nếu không làm được: **không chạy lại** `make_submission.py`, mà sửa trực tiếp `data_manifest.csv`/`selected.csv`, giữ nguyên header. |
| Thiếu `Day4/*/src/lab/pool.json` (cần cho `make_submission.py`) | Giống dòng trên: không chạy lại `make_submission.py`, sửa CSV bằng tay. |

## 6. Quy tắc cho agent

1. Không đổi tên tệp, không đổi header CSV, không đổi `schema`/`track` trong `submission.json`.
2. Không commit `C/lab/tong_hop_anh/` và `C/lab/sheet_*.jpg` (đã có trong `.gitignore`). Không dùng `git add -f`.
3. Không đưa lên repo, vốn là **public**, bất kỳ ảnh nào có `share_allowed` khác `yes`.
4. Không thêm dòng `Co-Authored-By` hay bất kỳ dòng ghi công AI nào vào commit hoặc PR.
5. Làm trên branch riêng, ví dụ `vietanh/review2`, rồi mở PR vào `main` để Phú review. Không push thẳng lên `main`.
6. Trước khi push, chạy lại `python select_samples.py 20` trong `C/lab`. Số liệu in ra phải khớp README: random 13,76 ± 2,02 nhóm, combo 15,90 ± 0,83; rà mắt seed 0 random 11 cảnh / 0,55 khó, combo 16 cảnh / 0,50 khó. Nếu lệch thì dừng lại và báo Phú, không sửa README cho khớp.
7. Không ghi đè `review.csv` và `features.npz` của lần nộp chính. `select_samples.py` tự ghi lại `results.json` với cùng giá trị; nếu `git diff` cho thấy `results.json` đổi thì đừng commit. Kết quả thử thêm thì ghi ra file mới.
