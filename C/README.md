# Day 16 · Đề C · Chọn mẫu đa dạng trong ngân sách gán nhãn

So sánh hai cách chọn cùng số ảnh. Đo mức đa dạng và xem mỗi cách còn giữ được bao nhiêu mẫu khó. Đây là bài làm theo nhóm.

## Nộp bài theo 4 bước

1. Sao chép cả thư mục mẫu của đề C. Giữ nguyên tên tệp và tiêu đề cột CSV.
2. Mở `submission.json`. Điền mã nhóm vào `group_id` và cấu hình thử nghiệm vào mục `protocol`. Giữ nguyên `schema` và `track`. Đổi `status` thành `completed` nếu đã hoàn thành, hoặc `partial` nếu nộp phần đã làm. Với bài chạy lỗi, ghi bước lỗi, log và hướng sửa trong báo cáo.
3. Điền `data_manifest.csv` và các bảng trong `evidence/` rồi lưu CSV dạng UTF-8. Hoàn thành phần **Khung báo cáo nộp bài** bên dưới.
4. Chuẩn bị một link repo hoặc notebook mà người chấm có quyền xem. Đặt README, JSON và CSV cùng bài nộp. Nếu dùng notebook, đính kèm hoặc liên kết tới các tệp minh chứng từ notebook. Xem thông báo của Lab Coach về kênh nộp, thời hạn và ai cần gửi link.

## Cách làm và ghi kết quả

- Chốt `K` trong khoảng **15–25 ảnh** và dùng cùng kho cho cả hai cách. Đối chứng có thể chọn ngẫu nhiên hoặc chỉ chọn theo điểm tin cậy thấp.
- Điền `evidence/selected.csv`. Ghi `method=baseline` hoặc `method=proposed`, đánh `rank` từ 1 đến `K` cho mỗi cách. `verified=true` khi đã xác minh ảnh là mẫu khó, `false` khi đã kiểm và ảnh không khó. Dùng `scene_id=unknown` nếu chưa xác định được cảnh.
- Trong `evidence/pairs.csv`, cả `left_id` và `right_id` phải có trong `selected.csv` với cùng `method`. Ghi mỗi cặp một lần. Cùng cách lấy và kiểm cặp cho hai phương pháp. Nếu chỉ kiểm một phần, ghi số cặp đã kiểm của mỗi cách.
- Báo số nhóm cảnh, số cặp gần trùng trên số cặp đã kiểm và tỷ lệ mẫu khó. Hiển thị các ảnh đã chọn bằng tư liệu được phép chia sẻ. Dùng nhãn hoặc nhận xét độc lập để kiểm chứng độ đa dạng.

## Các cột dễ nhầm

| Trường | Cách điền |
| --- | --- |
| `group_id` | Trong `submission.json` là mã **nhóm học viên**. Trong `data_manifest.csv` là mã **cảnh, chuyến, phiên thu hoặc người tham gia** dùng để gom mẫu liên quan. Dùng `unknown` khi chưa xác định. |
| `sample_id`, `source_item_id` | `sample_id` là mã nhóm đặt để nối manifest với các bảng minh chứng. `source_item_id` là mã mẫu tại nguồn. |
| `role` | `train` = huấn luyện, `dev` = phát triển, `pool` = kho ứng viên hoặc nguồn đang phân tích, `test` = kiểm tra độc lập, `excluded` = loại khỏi thử nghiệm. Mẫu trong danh sách đã chọn phải thuộc `pool`. Tách các nhóm mẫu liên quan khi chúng thuộc những tập cần độc lập. |
| Quyền sử dụng | Ghi nguồn, URL, giấy phép hoặc điều khoản dùng, mục đích dùng, ngày và người kiểm quyền. `rights_status` dùng `allowed`, `review` hoặc `blocked`. `share_allowed` dùng `yes`, `no` hoặc `review`. Đưa mẫu chưa rõ quyền dùng vào `excluded`. Chỉ chia sẻ tư liệu gốc khi có quyền chia sẻ. |
| `seed`, `reference` | `seed` là số nguyên để có thể lặp lại lựa chọn ngẫu nhiên. Dùng `null` cho cách chạy tất định. `reference` ghi vị trí bằng chứng đã kiểm trong báo cáo hoặc tệp được phép chia sẻ. Các cờ trong CSV dùng `true` hoặc `false`. |

## Ví dụ điền mẫu

Các ID, số liệu và nguồn dưới đây là dữ liệu giả lập. Khi nộp, thay bằng dữ liệu của nhóm.

`submission.json`

```json
{
  "schema": "day16-codex-v1",
  "group_id": "NHOM-DEMO",
  "track": "C",
  "status": "completed",
  "protocol": {
    "pool": "kho-demo-v1",
    "evaluation_unit": "image",
    "baseline": {
      "name": "Chọn ngẫu nhiên",
      "seed": 16
    },
    "proposed": {
      "name": "Chọn từ nhiều cụm ảnh",
      "seed": 16
    },
    "split_rule": "Cả hai cách chọn từ cùng kho ứng viên.",
    "verification_rule": "Dùng nhãn xem lại bằng mắt để xác nhận cảnh và các mẫu khó.",
    "k": 15,
    "pair_review_rule": "Lấy cùng số cặp theo một quy tắc cho mỗi cách rồi kiểm bằng mắt.",
    "hard_sample_rule": "Mẫu khó có đối tượng mục tiêu bị che khuất một phần."
  }
}
```

`data_manifest.csv` minh họa một dòng. Thêm một dòng cho mỗi mẫu dùng trong các bảng minh chứng.

```csv
sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id
img-01,DuLieuDemo,https://example.org/day16-demo,v1,goc-01,2026-11-29,Giay-phep-demo,allowed,lab,2026-11-29,Nguoi-kiem-demo,no,none,,pool,scene-01
```

Bảng `selected.csv` trích hai dòng đầu của mỗi cách. Với `K=15`, tiếp tục điền hạng 3 đến 15 cho mỗi cách, rồi thêm các cặp thực sự đã kiểm.

`evidence/selected.csv`

```csv
method,rank,sample_id,verified,reference,scene_id
baseline,1,img-01,true,README.md,scene-01
baseline,2,img-02,false,README.md,scene-01
proposed,1,img-16,true,README.md,scene-08
proposed,2,img-17,false,README.md,scene-09
```

`evidence/pairs.csv`

```csv
method,left_id,right_id,near_duplicate,reference
baseline,img-01,img-02,true,README.md
proposed,img-16,img-17,false,README.md
```

Trong các dòng minh họa, cặp đối chứng gần trùng còn cặp đề xuất không gần trùng. Tính tỷ lệ mẫu khó và số nhóm cảnh sau khi điền đủ danh sách của hai cách.

## Khung báo cáo nộp bài

> Bảng điều khiển: [`submission.json`](submission.json) · [`data_manifest.csv`](data_manifest.csv) · [`evidence/selected.csv`](evidence/selected.csv) · [`evidence/pairs.csv`](evidence/pairs.csv) · ảnh đã chọn: [`evidence/sheet_baseline.jpg`](evidence/sheet_baseline.jpg), [`evidence/sheet_proposed.jpg`](evidence/sheet_proposed.jpg) · mã nguồn và số liệu đầy đủ: [`lab/`](lab/)

### Vấn đề và nghiên cứu

**Phạm vi.** Kho ảnh gom từ các repo lab Day1–Day12 có nhiều ảnh giống nhau (ảnh tổng hợp cùng nền, bản sao giữa các repo). Nhóm chỉ có ngân sách gán nhãn **K = 20 ảnh**. Câu hỏi: chọn thế nào để có nhiều cảnh khác nhau mà vẫn giữ được ca khó?

**Giả thuyết.** Gom cụm embedding rồi lấy một ảnh mỗi cụm sẽ phủ nhiều cảnh hơn chọn ngẫu nhiên. Nếu trong mỗi cụm lấy ảnh có độ tin cậy thấp nhất thì sẽ giữ được ca khó. Ngược lại, chỉ chọn ảnh tin cậy thấp sẽ dồn vào một miền và dễ trùng lặp.

**Tài liệu đã đọc.**
- Sener & Savarese, *Active Learning for Convolutional Neural Networks: A Core-Set Approach*, ICLR 2018. Bài này đưa ra cách chọn điểm xa nhau (k-center), và nhóm dùng nó làm một cách chọn phụ (`kcenter`).
- Ash và cộng sự, *Deep Batch Active Learning by Diverse, Uncertain Gradient Lower Bounds (BADGE)*, ICLR 2020. Bài này kết hợp độ đa dạng (k-means++) với độ không chắc chắn, và là cơ sở cho cách đề xuất.

**Lý do chọn phương pháp.** Cách đề xuất gồm ba bước: (1) khử gần trùng bằng dHash, (2) k-means (k = K) trên embedding, (3) trong mỗi cụm lấy ảnh có độ tin cậy thấp nhất. Bước khử trùng và gom cụm đảm bảo độ phủ, còn tiêu chí độ tin cậy giữ ca khó trong từng cụm. Cách này rẻ, chạy được trên CPU và tất định khi cố định seed.

### Dữ liệu và quyền sử dụng

- **Kho ứng viên (`role=pool`).** Gồm ảnh dữ liệu gốc của Day2, Day3, Day4, Day6, Day9, Day10, Day11 và Day12. Bỏ mask, ảnh minh họa, ảnh báo cáo và bản sao trong `work/`, `runs/`, `delivery/`. Kho có **1.993 ảnh duy nhất theo sha256**: đã gộp 386 bản trùng byte và bỏ 2 ảnh hỏng của Day9. Theo metadata của repo có **58 nhóm cảnh**, và **366 cặp gần trùng** theo dHash (lệch ≤ 10/64 bit). Danh sách đầy đủ ở [`lab/pool.csv`](lab/pool.csv).
- **Chia tập.** Bài này chỉ chọn mẫu, không huấn luyện. Cả hai cách chọn từ cùng kho, không có tập test riêng.
- **Quyền (chi tiết từng ảnh ở [`data_manifest.csv`](data_manifest.csv)).**
  - Day6 là ảnh **mô phỏng** do `tools/make_fixtures.py` sinh ra (seed 42), giấy phép CC0-1.0.
  - Day2 là tập con UA-DETRAC, CC-BY-4.0 theo README của Day02.
  - Day10 dùng COCO val2017: giấy phép Flickr của từng ảnh được tra trong `instances_val2017.json`.
  - Day4 dùng COCO train2017: giấy phép từng ảnh lấy theo `pool.json`.
  - Cả 5 ảnh Day9 đã đổi tên đều khớp SHA-256 với ảnh COCO val2017. ID và giấy phép trong manifest đã được đối chiếu với `instances_val2017.json` và [bảng nguồn Day9](https://github.com/chuphu2004/K5-DAY9-L2-ChuThienPhu-2A202603114-AutoQC-Pipeline-Lab/blob/HEAD/data/ATTRIBUTION.csv).
- **Quyết định chia sẻ.** Sheet hiển thị **35/40** ảnh. Hai ảnh Day9 vừa mở được thu nhỏ theo [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/):
  - `i1612` (COCO 2153), *Philadelphia Phillies vs. Colorado Rockies May 28, 2008*, của [RiverRatt3](https://www.flickr.com/photos/44458147@N00/2535221304).
  - `i1429` (COCO 332318), *Cows Grazing up South Fork*, của [wickenden](https://www.flickr.com/photos/wickenden/541175475).
- **5 ảnh tiếp tục bị che.** `i1288` (363840) và `i1559` (872) có giấy phép CC BY 2.0 trong COCO nhưng chưa xác nhận được tác giả trên Flickr. Với `i1450` (110721), COCO ghi CC BY 2.0 còn trang Flickr của angeloangelo ghi “All rights reserved”. Ba ảnh này ở trạng thái `review`. Nhóm đặt `no` cho sheet có chú thích đối với `i1692` (3255) và `i1761` (11615), cùng giấy phép CC BY-NC-ND 2.0. [Nhật ký đối chiếu](lab/rights_review.csv)
- **Mục đích dùng.** Toàn bộ dữ liệu chỉ dùng cho lab, phi thương mại.
- **Mô hình.** YOLO26n-seg (Ultralytics, AGPL-3.0), chỉ dùng để suy luận embedding và độ tin cậy.
- **Giới hạn.** Nhóm cảnh theo metadata không đồng đều giữa các repo: Day9 nhóm theo lớp chiếm đa số, COCO nhóm theo supercategory. Hơn một nửa kho là ảnh mô phỏng Day6.

### Cài đặt và chạy lại

Môi trường: Python 3.10.12, ultralytics 8.4.208, torch 2.14.1+cpu, numpy 2.2.6, Pillow 12.3.0. Chạy trên CPU, không cần GPU.

```bash
cd C/lab
export LAB_REPOS="/đường/dẫn/tới/Lab repos"            # thư mục chứa Day1..Day12
export COCO_ANN="/đường/dẫn/tới/annotations/instances_val2017.json"  # cho make_submission.py
python build_pool.py          # -> pool.csv (gom ảnh, gộp sha256, dHash, nhóm cảnh + cờ khó từ metadata)
python features.py yolo26n-seg.pt  # -> features.npz (embedding + max conf YOLO26n-seg, ~5 phút CPU)
python select_samples.py 20   # -> results.json, sheet_*.jpg (5 cách × nhiều seed; đọc review.csv nếu có)
python make_submission.py     # -> submission.json, data_manifest.csv, evidence/*
python export_folders.py      # (tuỳ chọn) -> tong_hop_anh/: ca_kho/, ca_trung/ có chú thích trên từng ảnh
```

**Bước demo nhanh.** Từ `C/lab`, chạy `python select_samples.py 20` với NumPy ≥ 2, Pillow và font DejaVu Sans. Lệnh đọc `pool.csv`, `features.npz` và `review.csv` đã có trong repo. Khi thiếu ảnh gốc, bảng số liệu vẫn tính được và các ô thiếu ảnh trên sheet demo hiện màu xám. Hai sheet dùng để trình bày nằm trong `C/evidence/`.

Để tạo lại bộ minh chứng bằng `make_submission.py`, cần ảnh gốc của các mẫu đã chọn, tệp COCO ở `COCO_ANN` và `Day4/*/src/lab/pool.json` trong `LAB_REPOS`. Khi kiểm quyền cho dữ liệu mới, đặt `RIGHTS_CHECKER` thành tên người kiểm.

### Đối chứng và kết quả

**Điều kiện so sánh.**
- Cùng kho 1.993 ảnh, cùng K = 20.
- **Đối chứng (baseline):** chọn ngẫu nhiên đều, seed 0.
- **Đề xuất (proposed):** khử gần trùng, rồi k-means, rồi mỗi cụm lấy ảnh tin cậy thấp nhất (seed 0).
- Đơn vị đếm là **ảnh**.

**Cách kiểm chứng (độc lập với điểm của thuật toán).**
- `scene_id` và `verified` đều do một người rà bằng mắt từng ảnh ([`lab/review.csv`](lab/review.csv)).
- Việt Anh rà lại đủ 40 ảnh seed 0. Hai người khớp nhãn cảnh ở **34/40 ảnh (85%)** và khớp nhãn khó/dễ ở **26/40 ảnh (65%), Cohen’s κ = 0,278**. Trong 14 ảnh lệch độ khó, 9 ảnh chỉ Phú đánh khó và 5 ảnh chỉ Việt Anh đánh khó. [Phiếu lần hai](lab/review2.csv) · [Mã tính đồng thuận](lab/agreement.py)
- Đối chiếu thêm với nhóm cảnh trong metadata của repo.
- Kiểm **toàn bộ 190/190 cặp** mỗi cách bằng dHash, rồi xem lại bằng mắt 5 cặp gần nhất mỗi cách. Cặp gần nhất vẫn lệch 19/64 bit.

**Kết quả trên lần chọn được nộp (seed 0):**

| Chỉ số | Baseline (ngẫu nhiên) | Proposed (đa dạng + bất định) |
|---|---|---|
| Số nhóm cảnh, rà mắt (`scene_id` khác nhau) | 11 / 20 ảnh | **14 / 20 ảnh** |
| Số nhóm cảnh theo metadata repo | 15 | **18** |
| Cặp gần trùng / cặp đã kiểm | 0 / 190 | 0 / 190 |
| Tỷ lệ mẫu khó đã xác minh (`verified=true`) | **10 / 20 = 50%** | 8 / 20 = 40% |

Bảng rà seed 0 của Phú cho cả năm phương pháp nằm trong [báo cáo thí nghiệm ban đầu](lab/REPORT.md).

Ở lượt rà của Việt Anh, baseline phủ 12 cảnh và có 4/20 ca khó, proposed phủ 13 cảnh và có 10/20 ca khó. Cả hai người đều thấy proposed phủ nhiều cảnh hơn.

**Độ ổn định qua nhiều seed** (số liệu ở [`lab/results.json`](lab/results.json); `lowconf`, `kmeans`, `kcenter` là các cách thử thêm):

| Cách | Số nhóm cảnh (metadata) | Số repo | Cặp gần trùng | Tỷ lệ khó (metadata) |
|---|---|---|---|---|
| random (50 seed) | 14,6 ± 1,6 | 4,9 | 0,06 | **0,18 ± 0,10** |
| chỉ tin cậy thấp (10 seed) | 8,4 ± 0,9 | **1,0** | 0,50 | 0,08 |
| kmeans (10 seed) | 14,0 ± 0,8 | 5,9 | 0 | 0,12 |
| kcenter (10 seed) | 12,6 ± 0,9 | 4,7 | 0 | 0,08 |
| **proposed (10 seed)** | **16,4 ± 0,9** | 5,4 | 0 | 0,10 ± 0,03 |

Với K = 15 và K = 25, xu hướng vẫn giữ nguyên. Số nhóm cảnh của random, chỉ tin cậy thấp và proposed lần lượt là:
- K = 15: 11,5 / 7,3 / **13,6**
- K = 25: 17,2 / 9,3 / **19,4**

**Kết luận.**
- **Độ đa dạng.** Cách đề xuất phủ nhiều cảnh hơn rõ rệt: thêm khoảng 2 nhóm và std thấp hơn. Không có cặp gần trùng, và kết quả rà mắt độc lập khớp với metadata.
- **Ca khó.** Kết luận phụ thuộc người rà. Phú đánh khó 8/20 ảnh proposed và 10/20 ảnh baseline, còn Việt Anh đánh khó lần lượt 10/20 và 4/20. Hai lượt rà chưa cho thấy phương pháp nào giữ ca khó tốt hơn một cách nhất quán.
- **Chỉ chọn tin cậy thấp là bẫy.** Ở mọi seed, 100% ảnh được chọn đều thuộc Day6 (mô phỏng). Lần seed 0 còn chọn phải 2 ảnh nhiễu trắng không có gì để gán nhãn.

### Phân tích lỗi và bước tiếp theo

- **Ca sai 1: độ tin cậy ≠ độ khó.**
  - Ảnh người bị che khuất trong Day4 (`i0081`, `i0076`, `i0207`) được YOLO cho **conf ≈ 0,85**, nên cách đề xuất không ưu tiên chúng, dù Phú đánh dấu chúng là ca khó. Việt Anh đánh dấu `i0081` là dễ.
  - Hai ảnh mô phỏng `i1007` và `i0566` có conf = 0. Phú đánh dấu cả hai là dễ, còn Việt Anh đánh dấu `i0566` là khó. Lý do là khác biệt miền (model huấn luyện trên ảnh thật), không phải vì ảnh khó.
- **Ca sai 2: metadata và mắt người không khớp.** `i1233` thuộc batch `b4_city`, được metadata gắn là "domain shift" (khó), Phú thấy cảnh rõ và đánh dấu dễ, còn Việt Anh đánh dấu khó vì vật bị che khuất. Đây là lý do không dùng một nguồn bằng chứng duy nhất.
- **Giới hạn.**
  - Embedding lấy từ detector nhỏ (YOLO26n): tách tốt "mô phỏng và ảnh thật" nhưng kém trong việc phân biệt cảnh bên trong COCO.
  - Cả hai lượt chỉ rà seed 0. Giao diện lần hai chỉ hiện ảnh và ID. Việt Anh đã xem một sheet có chú thích và tham khảo gợi ý phân loại cho một số ảnh trong lúc chấm, nên mức đồng thuận trên đây chưa đo được sự đồng thuận trong điều kiện làm mù hoàn toàn.
  - dHash không bắt được trường hợp cùng nền nhưng khác vật.
- **Bước tiếp theo.**
  1. Rà bằng mắt các ảnh do hạn ngạch ca khó chọn để đánh giá kết quả thử thêm dưới đây.
  2. Thay YOLO bằng embedding CLIP/DINOv2.
  3. Thống nhất đối tượng cần gán nhãn và xem lại 14 ảnh lệch độ khó trước lần đánh giá tiếp theo.

**Thử thêm với hạn ngạch 5/20 ảnh khó.** Sau bước khử gần trùng, `quota` chọn 15 ảnh theo cách proposed. Năm vị trí còn lại lấy từ các ảnh có `hard_meta=1`, loại các ứng viên gần trùng với 15 ảnh đầu, rồi gom thành 5 cụm và lấy ảnh có conf thấp nhất mỗi cụm. Chạy `python select_samples.py 20 --quota` trong `C/lab`. Bảng dùng cùng 10 seed (0–9) cho cả ba cách. [Kết quả từng seed và ID ảnh](lab/results_quota.json)

| Cách chọn | Số nhóm cảnh theo metadata (TB ± độ lệch chuẩn) | Cặp gần trùng trên 190 cặp mỗi seed (TB) | Ảnh có tag khó (TB) |
|---|---:|---:|---:|
| Random | 15,1 ± 1,45 | 0 | 22% |
| Proposed | 16,4 ± 0,92 | 0 | 10% |
| Proposed với hạn ngạch | 17,8 ± 0,87 | 0 | 33% |

Hạn ngạch tăng cả số nhóm cảnh và tỷ lệ ảnh mang tag khó. Vì `hard_meta` cũng dùng để chọn 5 ảnh, con số 33% chỉ đo mức phủ tag. Tỷ lệ ca khó theo mắt người của phương pháp này còn chờ rà.

### Demo và đóng góp

| Thành viên | Việc đã làm |
|---|---|
| Chu Thiện Phú (2A202603114) | Gom kho ảnh từ các repo lab, chạy 5 cách chọn, rà mắt 96 ảnh, viết báo cáo và minh chứng |
| Nguyễn Việt Anh (2A202603095) | Đối chiếu nguồn và quyền của 7 ảnh bằng script, rà lần hai 40 ảnh và đo đồng thuận, thử hạn ngạch ca khó, chạy lại demo và kiểm định dạng nộp |

**Demo một phút.** Trong `C/lab`, chạy `python select_samples.py 20` và so hai sheet trong `../evidence/`. Theo lượt rà của Phú ở seed 0, proposed phủ 14 cảnh so với 11 của random và có 8 ca khó so với 10. Nhìn ô cuối của baseline, `i0081`: người bị che khuất, YOLO vẫn cho conf 0,86. Trong khi đó, hai cảnh mô phỏng `i1007` và `i0566` đều có conf 0. Dùng conf thấp để chọn trong từng cụm vì vậy có thể bỏ sót người bị che và ưu tiên cảnh mô phỏng dễ.

**Phiếu rà độc lập.** Trong `C/lab`, đặt `LAB_REPOS` trỏ đến thư mục ảnh gốc và chạy `python prepare_review.py`. Script kiểm SHA-256 và tạo thư mục riêng `review2_private/`. Xem ảnh trong `images/` theo ID trên phiếu, chọn `scene_visual` từ `scene_labels.txt`. Điền `hard_visual=1` nếu khó vì tối, mưa, nhòe, lóa, IR/đen trắng, che khuất, vật rất nhỏ hoặc chồng lấn. Ghi 0 nếu dễ. Với nhiễu thuần, ghi `junk=1, hard_visual=0`; các ảnh có thể gán nhãn ghi `junk=0`. Chỉ mở minh chứng của lần một sau khi hoàn tất phiếu. Lưu phiếu đã điền thành `C/lab/review2.csv` rồi chạy `python agreement.py` từ `C/lab`. Kiểm định dạng nộp bằng `python validate_submission.py`.

Để chấm từng ảnh trong trình duyệt, chạy `python3 review_web.py` từ `C/lab` rồi mở [trang rà trên máy](http://127.0.0.1:8016/). Chọn cảnh và một trong ba mức Dễ, Khó hoặc Nhiễu thuần. Trang tự lưu vào `review2_private/review2.csv` và mở ảnh đầu tiên còn thiếu nhãn khi quay lại. Khi đủ phiếu, có thể chạy trực tiếp `python3 agreement.py review2_private/review2.csv`.

**Thử thách bổ sung.** [`lab/export_folders.py`](lab/export_folders.py) xuất toàn bộ ca khó (393 ảnh) và ca trùng: 362 nhóm trùng byte và 94 cụm gần trùng. Mỗi ảnh có chú thích ngay trên ảnh. Thư mục này không đưa lên git vì có ảnh chưa rõ quyền chia sẻ.
