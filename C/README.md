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

- **Kho ứng viên (`role=pool`).** Gồm ảnh dữ liệu gốc của Day2, Day3, Day4, Day6, Day9, Day10, Day11 và Day12. Bỏ mask, ảnh minh họa, ảnh báo cáo và bản sao trong `work/`, `runs/`, `delivery/`. Sau khi gộp 386 bản trùng byte và bỏ 2 ảnh hỏng của Day9 còn 1.993 ảnh duy nhất theo sha256. Fixture Day6 `t10_domain_shift` (6 batch × 40 ảnh mô phỏng: source, đêm, mưa, đổi camera, đổi thành phố, chạng vạng) được **lược còn 5 ảnh/batch** (5 ảnh khác nhau nhất theo k-center trên embedding, danh sách ở [`lab/t10_keep.csv`](lab/t10_keep.csv), script [`lab/trim_t10.py`](lab/trim_t10.py)), vì 240 ảnh gần như cùng một khuôn làm lệch kho. Kho cuối có **1.783 ảnh**, **58 nhóm cảnh** theo metadata, **360 cặp gần trùng** theo dHash (lệch ≤ 10/64 bit). Mã ảnh (`i0000`…) giữ nguyên như trước khi lược. Danh sách đầy đủ ở [`lab/pool.csv`](lab/pool.csv).
- **Chia tập.** Bài này chỉ chọn mẫu, không huấn luyện. Cả hai cách chọn từ cùng kho, không có tập test riêng.
- **Quyền (chi tiết từng ảnh ở [`data_manifest.csv`](data_manifest.csv)).**
  - Day6 là ảnh **mô phỏng** do `tools/make_fixtures.py` sinh ra (seed 42), giấy phép CC0-1.0.
  - Day2 là tập con UA-DETRAC, CC-BY-4.0 theo README của Day02.
  - Day10 dùng COCO val2017: giấy phép Flickr của từng ảnh được tra trong `instances_val2017.json`.
  - Day4 dùng COCO train2017: giấy phép từng ảnh lấy theo `pool.json`.
  - Đã nối 7 ảnh Day9 đổi tên với COCO val2017. Sáu ảnh khớp SHA-256 với ảnh COCO. Riêng `i1334` là bản cắt khung của COCO 542423, xác nhận bằng so sánh hình ảnh. Tác giả, trang nguồn và điều kiện dùng từng ảnh có trong [nhật ký kiểm quyền](lab/rights_review.csv) và [manifest](data_manifest.csv).
- **Bảng ảnh công khai hiển thị 36/40 ảnh.** Bảy ảnh Day9 sử dụng CC BY 2.0 hoặc CC BY-SA 2.0. Nhóm giữ ẩn 4 ảnh có điều khoản NoDerivs trong bảng có chú thích (`i1761`, `i1671`, `i1692`, `i1716`).
- **Mục đích dùng.** Toàn bộ dữ liệu chỉ dùng cho lab, phi thương mại.
- **Mô hình.** YOLO26n-seg (Ultralytics, AGPL-3.0), chỉ dùng để suy luận embedding và độ tin cậy.
- **Giới hạn.** Nhóm cảnh theo metadata không đồng đều giữa các repo: Day9 nhóm theo lớp chiếm đa số, COCO nhóm theo supercategory. Khoảng 43% kho (769/1.783) vẫn là ảnh mô phỏng Day6.

### Cài đặt và chạy lại

Môi trường: Python 3.10.12, ultralytics 8.4.208, torch 2.14.1+cpu, numpy 2.2.6, Pillow 12.3.0. Chạy trên CPU, không cần GPU.

```bash
cd C/lab
export LAB_REPOS="/đường/dẫn/tới/Lab repos"            # thư mục chứa Day1..Day12
python build_pool.py          # -> pool.csv (gom ảnh, gộp sha256, dHash, nhóm cảnh + cờ khó; lược t10 theo t10_keep.csv)
python features.py            # -> features.npz (embedding + max conf YOLO26n-seg, ~5 phút CPU)
python select_samples.py 20   # -> results.json, sheet_*.jpg (5 cách × nhiều seed; đọc review.csv nếu có)
python select_samples.py 15   # -> results_B15.json (tương tự với 25 -> results_B25.json)
python make_submission.py     # -> submission.json, data_manifest.csv, evidence/*
python export_folders.py      # (tuỳ chọn) -> tong_hop_anh/: ca_kho/, ca_trung/ có chú thích trên từng ảnh
```

**Bước demo nhanh.** `features.npz` đã có sẵn trong repo, nên chỉ cần chạy `python select_samples.py 20`. Lệnh này tự in bảng so sánh, mất khoảng 1–2 phút.

### Đối chứng và kết quả

**Điều kiện so sánh.**
- Cùng kho 1.783 ảnh, cùng K = 20.
- **Đối chứng (baseline):** chọn ngẫu nhiên đều, seed 0.
- **Đề xuất (proposed):** khử gần trùng, rồi k-means, rồi mỗi cụm lấy ảnh tin cậy thấp nhất (seed 0).
- Đơn vị đếm là **ảnh**.

**Cách kiểm chứng (độc lập với điểm của thuật toán).**
- `scene_id` và `verified` đều do một người rà bằng mắt từng ảnh ([`lab/review.csv`](lab/review.csv)).
- Phiếu của Việt Anh khớp Phú ở 30/40 nhãn cảnh (75%) và 21/40 nhãn khó/dễ (52,5%, Cohen’s κ = 0,073). Việt Anh đếm được 14 cảnh và 2 ca khó ở baseline, 13 cảnh và 8 ca khó ở proposed. Phú đếm được lần lượt 11 và 16 cảnh, 11 và 10 ca khó. Hai lượt rà cho thứ tự khác nhau ở cả hai chỉ số. [Phiếu rà lần hai](lab/review2.csv)
- Đối chiếu thêm với nhóm cảnh trong metadata của repo.
- Kiểm **toàn bộ 190/190 cặp** mỗi cách bằng dHash, rồi xem lại bằng mắt 5 cặp gần nhất mỗi cách. Cặp gần nhất vẫn lệch 17/64 bit (baseline) và 19/64 bit (proposed).

**Kết quả trên lần chọn được nộp (seed 0):**

| Chỉ số | Baseline (ngẫu nhiên) | Proposed (đa dạng + bất định) |
|---|---|---|
| Số nhóm cảnh, rà mắt (`scene_id` khác nhau) | 11 / 20 ảnh | **16 / 20 ảnh** |
| Số nhóm cảnh theo metadata repo | 12 | **16** |
| Cặp gần trùng / cặp đã kiểm | 0 / 190 | 0 / 190 |
| Tỷ lệ mẫu khó đã xác minh (`verified=true`) | **11 / 20 = 55%** | 10 / 20 = 50% |
| Ảnh rác không gán nhãn được (nhiễu thuần) | 0 / 20 | 1 / 20 (`i0825`) |

**Độ ổn định qua nhiều seed** (số liệu ở [`lab/results.json`](lab/results.json); `lowconf`, `kmeans`, `kcenter` là các cách thử thêm):

| Cách | Số nhóm cảnh (metadata) | Số repo | Cặp gần trùng | Tỷ lệ khó (metadata) |
|---|---|---|---|---|
| random (50 seed) | 13,8 ± 2,0 | 5,0 | 0,04 | **0,12 ± 0,08** |
| chỉ tin cậy thấp (10 seed) | 7,9 ± 0,7 | **1,0** | 0,60 | 0,06 |
| kmeans (10 seed) | 13,5 ± 1,4 | 6,0 | 0 | 0,11 |
| kcenter (10 seed) | 12,2 ± 1,5 | 5,0 | 0 | 0,10 |
| **proposed (10 seed)** | **15,9 ± 0,8** | 5,1 | 0 | 0,10 ± 0,03 |

Với K = 15 và K = 25, xu hướng vẫn giữ nguyên. Số nhóm cảnh của random, chỉ tin cậy thấp và proposed lần lượt là:
- K = 15: 11,2 / 6,6 / **13,5** ([`lab/results_B15.json`](lab/results_B15.json))
- K = 25: 15,9 / 8,6 / **19,0** ([`lab/results_B25.json`](lab/results_B25.json)); ở K = 25 proposed bắt đầu có 0,10 cặp gần trùng/lần chọn

**Kết luận.**
- **Độ đa dạng.** Cách đề xuất phủ nhiều cảnh hơn rõ rệt: thêm khoảng 2 nhóm theo metadata, std thấp hơn một nửa; lượt rà của Phú cho 16 so với 11 loại cảnh. Không có cặp gần trùng ở K = 20.
- **Ca khó.** Kết quả về ca khó phụ thuộc người rà: 50% so với 55% theo Phú, 40% so với 10% theo Việt Anh, 0,10 so với 0,12 theo metadata (trung bình nhiều seed). Sau khi lược t10, khoảng cách với ngẫu nhiên hẹp lại vì ngẫu nhiên không còn "trúng" nhiều ảnh t10 được metadata gắn khó.
- **Chỉ chọn tin cậy thấp là bẫy.** Ở mọi seed, 100% ảnh được chọn đều thuộc Day6 (mô phỏng). Lần seed 0 còn chọn phải 2 ảnh nhiễu trắng không có gì để gán nhãn.

### Phân tích lỗi và bước tiếp theo

- **Ca sai 1: độ tin cậy ≠ độ khó.**
  - Ảnh người bị che khuất trong Day4 (`i0081`, `i0076`, `i0207`) được YOLO cho **conf ≈ 0,85**, nên cách đề xuất không ưu tiên chúng, dù đây đúng là ca khó.
  - Ngược lại, ảnh mô phỏng ban ngày rất dễ (`i1007`, `i0566`) lại có conf = 0. Lý do là khác biệt miền (model huấn luyện trên ảnh thật), không phải vì ảnh khó.
- **Ca sai 2: chọn phải ảnh rác.** Proposed lấy ảnh tin cậy thấp nhất mỗi cụm nên với cụm "ảnh nhiễu" nó chọn `i0825` (nhiễu trắng thuần, conf = 0): tốn 1/20 ngân sách mà không gán nhãn được. Cách xử lý: lọc ảnh hỏng/nhiễu trước khi chọn (QC như Day9).
- **Ca sai 3: metadata và mắt người không khớp.** `i1233` thuộc batch `b4_city`, được metadata gắn là "domain shift" (khó), nhưng nhìn bằng mắt thì cảnh rõ, dễ gán nhãn. Đây là lý do không dùng một nguồn bằng chứng duy nhất.
- **Giới hạn.**
  - Embedding lấy từ detector nhỏ (YOLO26n): tách tốt "mô phỏng và ảnh thật" nhưng kém trong việc phân biệt cảnh bên trong COCO.
  - Hai lượt rà chỉ bao phủ seed 0. Có 19/40 ảnh lệch độ khó giữa hai người.
  - dHash không bắt được trường hợp cùng nền nhưng khác vật.
- **Bước tiếp theo.**
  1. Dành riêng một hạn ngạch khoảng 5/20 ảnh cho ca khó, lấy từ tag điều kiện có sẵn (đêm, mưa, IR, che khuất) thay vì dùng conf của model lệch miền.
  2. Thay YOLO bằng embedding CLIP/DINOv2.
  3. Đối chiếu tiêu chí gán nhãn trên 19 ảnh lệch độ khó.

Phiếu rà lần hai của v1 và dữ liệu dùng để tính đồng thuận được lưu trong [thư mục v1](lab/v1/). Chạy `python agreement.py --v1` trong `C/lab` để tính lại trên đúng 40 ảnh cũ. Đối chiếu SHA-256 cho thấy 13/40 ảnh v2 đã xuất hiện ở v1, Việt Anh đã rà thêm 27 ảnh mới để hoàn thành phiếu v2.

**Thử hạn ngạch trên v2.** Trên cùng 10 seed, dành 5/20 vị trí cho ảnh có cờ khó cho trung bình 17,0 nhóm cảnh và 35% ảnh có cờ khó, so với 15,9 nhóm và 9,5% ở proposed. Cả hai có 0 cặp gần trùng. [Kết quả từng seed](lab/results_quota.json)

### Demo và đóng góp

| Thành viên | Việc đã làm |
|---|---|
| Chu Thiện Phú (2A202603114) | Gom kho ảnh từ các repo lab, chạy 5 cách chọn, rà mắt 141 ảnh, lược t10 còn 5 ảnh/batch, viết báo cáo và minh chứng |
| Nguyễn Việt Anh (2A202603095) | Hoàn tất phiếu 40 ảnh cho cả v1 và v2, đo đồng thuận, đối chiếu quyền 7 ảnh và thử hạn ngạch ca khó. [Báo cáo của Việt Anh](lab/REPORT.md) |

**Bước demo.** Chạy `python select_samples.py 20`, rồi mở `evidence/sheet_baseline.jpg` và `evidence/sheet_proposed.jpg` để so sánh trực tiếp. Sau đó giải thích ca sai `i0081`: người bị che khuất nhưng conf 0,86, nên cách đề xuất bỏ qua.

**Thử thách bổ sung.** [`lab/export_folders.py`](lab/export_folders.py) xuất toàn bộ ca khó (240 ảnh) và ca trùng: 362 nhóm trùng byte (748 file) và 88 cụm gần trùng (294 ảnh). Mỗi ảnh có chú thích ngay trên ảnh. Thư mục này không đưa lên git vì có ảnh chưa rõ quyền chia sẻ.
