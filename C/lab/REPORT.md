# Day 16 · Đề C — Chọn mẫu đa dạng trong ngân sách gán nhãn

**Phạm vi:** Báo cáo ghi lại thí nghiệm v1 (1.993 ảnh). Bài nộp hiện tại dùng kho v2 (1.783 ảnh), xem [kết quả v2](../README.md). Các lệnh ở mục 6 áp dụng cho phiên bản mã nguồn tại [commit v1](https://github.com/chuphu2004/K5-L2-Day16-ChuThienPhu-2A202603114-DiverseSampling/tree/ec4f66f0fd573a93f8707fef0dd469e9a5d9b7bd).

Với ngân sách 20 ảnh, liệu chọn một ảnh từ mỗi cụm cảnh có giúp nhóm quan sát được nhiều cảnh hơn mà vẫn giữ được các ca khó gán nhãn?

Trên kho 1.993 ảnh, phương pháp đề xuất đạt trung bình **16,4 nhóm cảnh** theo siêu dữ liệu, so với **14,6 nhóm** khi chọn ngẫu nhiên. Cả hai người rà đều thấy phương pháp đề xuất phủ nhiều cảnh hơn ở lần chọn đem nộp. Riêng số ca khó có thứ tự đảo ngược giữa hai người, nên nhóm chưa thể kết luận cách nào giữ ca khó tốt hơn.

## 1. Kho ảnh và cách xác định nhóm cảnh

Nhóm thu thập ảnh gốc từ các bài lab Day1–Day12, loại mặt nạ phân đoạn, hình minh họa báo cáo và các bản sao trong `work/`, `runs/`, `delivery/`. Sau khi gộp 386 bản trùng theo SHA-256 và loại hai ảnh hỏng của Day9 (`img_0010`, `img_0136`), còn 1.993 ảnh thuộc 58 nhóm cảnh. Trong đó, 18,2% ảnh mang cờ khó trong siêu dữ liệu (`hard_meta=1`). [Danh mục ảnh](https://github.com/chuphu2004/K5-L2-Day16-ChuThienPhu-2A202603114-DiverseSampling/blob/ec4f66f0fd573a93f8707fef0dd469e9a5d9b7bd/C/lab/pool.csv) · [Mã gom dữ liệu](https://github.com/chuphu2004/K5-L2-Day16-ChuThienPhu-2A202603114-DiverseSampling/blob/ec4f66f0fd573a93f8707fef0dd469e9a5d9b7bd/C/lab/build_pool.py)

| Nguồn | Số ảnh | Căn cứ gom nhóm cảnh | Điều kiện được gắn cờ khó tại nguồn |
|---|---:|---|---|
| Day2 | 60 | Camera hành trình, `dataset/images/{train,eval}` | — |
| Day3 | 8 | Cấp độ bài phân đoạn trong `data/tiers/` | Nhóm `hard_panoptic` |
| Day4 | 230 | Ảnh người và khuôn mặt COCO, theo trường `group` hoặc `kind` trong `pool.json` | Che khuất, quay lưng, vật nhỏ, đám đông, mặt nghiêng, kính râm, tóc |
| Day6 | 979 | Bộ ảnh mô phỏng `t02`–`t14`, điều kiện sáng, camera hoặc lô ảnh | Ánh sáng khác ban ngày ở `t02`, lô khác `b0_source` ở `t10` |
| Day9 | 384 | Lớp xuất hiện nhiều nhất trong nhãn YOLO của ảnh giao thông | — |
| Day10 | 278 | Nhóm lớp COCO xuất hiện nhiều nhất trong `coco250` và bộ hiệu chuẩn | — |
| Day11 | 28 | Tiền tố A/B của ảnh đường bộ trong `Day11/data` | — |
| Day12 | 26 | Ảnh khoang xe RGB, hồng ngoại hoặc ảnh người lái | Ảnh hồng ngoại |
| **Tổng** | **1.993** | **58 nhóm** | **18,2% ảnh** |

Dấu “—” nghĩa là nguồn này không gắn cờ khó cho ảnh. Day1 và Day5 chỉ có hình báo cáo hoặc biểu đồ, còn Day7 không có ảnh. Các bản sao giữa bộ phân đoạn toàn cảnh và `coco250` của Day10 đã được gộp theo SHA-256.

Hai ảnh khác nhau về byte vẫn có thể giống nhau về hình ảnh. Với ngưỡng dHash lệch tối đa 10/64 bit, nhóm tìm được **366 cặp gần trùng** trong kho và còn **1.781 ảnh đại diện** sau khi gom cụm. Các cặp này tập trung ở ảnh mô phỏng Day6 và ảnh RGB/hồng ngoại Day12. Trong lần thử ngưỡng ban đầu, khoảng 0,05% các cặp lấy ngẫu nhiên nằm dưới hoặc bằng ngưỡng. Trong 38 cặp ảnh gốc và ảnh biến đổi ghép được của bộ `t03`, dHash nhận ra 25 cặp (66%).

## 2. Thiết kế thí nghiệm

Năm phương pháp chọn từ cùng kho, mỗi lần lấy **K = 20** ảnh. Nhóm cũng thử K = 15 và K = 25. YOLO26n-seg chạy trên CPU để trích vectơ đặc trưng và độ tin cậy cao nhất của mỗi ảnh. Điểm bất định bằng 1 trừ đi độ tin cậy cao nhất. Ảnh không có phát hiện nhận điểm bất định bằng 1. [Mã trích đặc trưng](https://github.com/chuphu2004/K5-L2-Day16-ChuThienPhu-2A202603114-DiverseSampling/blob/ec4f66f0fd573a93f8707fef0dd469e9a5d9b7bd/C/lab/features.py) · [Mã chọn mẫu](https://github.com/chuphu2004/K5-L2-Day16-ChuThienPhu-2A202603114-DiverseSampling/blob/ec4f66f0fd573a93f8707fef0dd469e9a5d9b7bd/C/lab/select_samples.py)

| Phương pháp | Cách chọn | Số lần chạy với các hạt giống ngẫu nhiên (seed) |
|---|---|---:|
| Ngẫu nhiên (`random`, đối chứng) | Lấy đều K ảnh, mỗi ảnh xuất hiện tối đa một lần | 50 |
| Tin cậy thấp (`lowconf`) | Lấy K ảnh có độ tin cậy thấp nhất, dùng seed để xử lý trường hợp bằng điểm | 10 |
| Gom cụm (`kmeans`) | Chia vectơ đặc trưng thành K cụm, lấy ảnh gần tâm mỗi cụm nhất | 10 |
| Chọn điểm xa nhất (`kcenter`) | Mỗi bước thêm ảnh nằm xa tập ảnh đã chọn nhất trong không gian đặc trưng | 10 |
| Phương pháp đề xuất (`combo`) | Gom ảnh gần trùng bằng dHash, chia các ảnh đại diện thành K cụm, lấy ảnh có độ tin cậy thấp nhất mỗi cụm | 10 |

Nhóm đo độ đa dạng bằng số nhóm cảnh khác nhau, đo độ lặp bằng số cặp gần trùng, và đo độ khó theo cả cờ tại nguồn lẫn nhận xét bằng mắt. Khi so sánh nhiều seed, phép đếm cặp gần trùng còn tính các ảnh cùng gốc ở `t03`. Riêng bảng minh chứng của lần nộp dùng dHash cho toàn bộ 190 cặp của mỗi phương pháp. Phú xem lại 5 cặp gần nhất mỗi bên. [Danh sách ảnh đã chọn](v1/selected.csv) · [Bảng kiểm cặp](https://github.com/chuphu2004/K5-L2-Day16-ChuThienPhu-2A202603114-DiverseSampling/blob/ec4f66f0fd573a93f8707fef0dd469e9a5d9b7bd/C/evidence/pairs.csv)

## 3. Kết quả của năm phương pháp

### Độ ổn định qua nhiều lần chọn

Các số dưới đây là trung bình qua các seed ở mục 2. Cột số nhóm cảnh ghi thêm độ lệch chuẩn. Cột cuối cho biết tỷ lệ ảnh mà YOLO có độ tin cậy cao nhất ≤ 0,25. [Số liệu đầy đủ](https://github.com/chuphu2004/K5-L2-Day16-ChuThienPhu-2A202603114-DiverseSampling/blob/ec4f66f0fd573a93f8707fef0dd469e9a5d9b7bd/C/lab/results.json)

| Phương pháp | Nhóm cảnh theo siêu dữ liệu | Số nguồn dữ liệu | Cặp gần trùng mỗi lần chọn | Ảnh có cờ khó | Ảnh YOLO có độ tin cậy thấp |
|---|---:|---:|---:|---:|---:|
| `random` | 14,62 ± 1,60 | 4,86 | 0,06 | 17,8% | 26,2% |
| `lowconf` | 8,40 ± 0,92 | 1,00 | 0,50 | 8,5% | 100% |
| `kmeans` | 14,00 ± 0,77 | 5,90 | 0 | 12,0% | 23,0% |
| `kcenter` | 12,60 ± 0,92 | 4,70 | 0 | 8,5% | 15,0% |
| **`combo`** | **16,40 ± 0,92** | 5,40 | 0 | 10,0% | 64,5% |

Ở K = 20, `combo` phủ thêm trung bình 1,78 nhóm cảnh so với `random`, còn `kmeans` lấy ảnh từ nhiều nguồn nhất. Với K = 15, số nhóm cảnh của `random`, `lowconf` và `combo` lần lượt là 11,5 / 7,3 / 13,6. Với K = 25, ba giá trị tương ứng là 17,2 / 9,3 / 19,4.

### Lượt rà thứ nhất của Chu Thiện Phú

Ở seed 0, năm phương pháp tạo ra 100 lượt chọn, gồm 96 ảnh khác nhau. Phú rà mỗi ảnh một lần, ghi nhãn cảnh, độ khó và tình trạng nhiễu thuần. Các cột `scene_id` và `verified` trong minh chứng nộp bài lấy từ lượt rà này. [Phiếu của Phú](v1/review.csv)

| Phương pháp | Số cảnh nhận ra bằng mắt | Số ảnh khó trên 20 | Số ảnh nhiễu thuần |
|---|---:|---:|---:|
| `random` | 11 | 10 | 0 |
| `lowconf` | 9 | 10 | 2 |
| `kmeans` | 14 | 8 | 0 |
| `kcenter` | 12 | 9 | 0 |
| `combo` | 14 | 8 | 0 |

Trong cả 10 lần chạy, `lowconf` chỉ chọn ảnh mô phỏng Day6. Ở seed 0, hai ảnh nhiễu thuần chiếm hai vị trí trong ngân sách gán nhãn. Cùng seed đó, `random` và `combo` lần lượt phủ 15 và 18 nhóm theo siêu dữ liệu. Cả hai đều có 0/190 cặp gần trùng theo dHash. Các bảng ảnh công khai ghi ID, nhóm cảnh, độ tin cậy và dấu hiệu khó của từng ảnh được phép hiển thị. [Ảnh đối chứng](https://github.com/chuphu2004/K5-L2-Day16-ChuThienPhu-2A202603114-DiverseSampling/blob/ec4f66f0fd573a93f8707fef0dd469e9a5d9b7bd/C/evidence/sheet_baseline.jpg) · [Ảnh phương pháp đề xuất](https://github.com/chuphu2004/K5-L2-Day16-ChuThienPhu-2A202603114-DiverseSampling/blob/ec4f66f0fd573a93f8707fef0dd469e9a5d9b7bd/C/evidence/sheet_proposed.jpg)

## 4. Phần thực hiện của Nguyễn Việt Anh (2A202603095)

### Rà lần hai và đo mức đồng thuận

Việt Anh rà 40 ảnh thuộc hai phương pháp nộp bài ở seed 0. Giao diện hiển thị ảnh gốc theo ID và lưu nhãn cảnh (`scene_visual`), độ khó (`hard_visual`), nhiễu thuần (`junk`) cùng ghi chú. Hai phiếu được ghép theo ID để so sánh đúng từng ảnh. [Giao diện rà](https://github.com/chuphu2004/K5-L2-Day16-ChuThienPhu-2A202603114-DiverseSampling/blob/ec4f66f0fd573a93f8707fef0dd469e9a5d9b7bd/C/lab/review.html) · [Phiếu của Việt Anh](v1/review2.csv) · [Mã tính đồng thuận](https://github.com/chuphu2004/K5-L2-Day16-ChuThienPhu-2A202603114-DiverseSampling/blob/ec4f66f0fd573a93f8707fef0dd469e9a5d9b7bd/C/lab/agreement.py)

| Người rà | Số cảnh · ngẫu nhiên | Số cảnh · đề xuất | Ảnh khó · ngẫu nhiên | Ảnh khó · đề xuất |
|---|---:|---:|---:|---:|
| Chu Thiện Phú | 11 | 14 | 10/20 | 8/20 |
| Nguyễn Việt Anh | 12 | 13 | 4/20 | 10/20 |

Hai người trùng nhãn cảnh ở **34/40 ảnh (85%)** và trùng nhãn khó/dễ ở **26/40 ảnh (65%)**. Trong đó, cả hai cùng đánh dấu 9 ảnh khó và 17 ảnh dễ. Trong 14 ảnh còn lại, 9 ảnh chỉ Phú đánh khó và 5 ảnh chỉ Việt Anh đánh khó. Sau khi tính đến phần đồng thuận kỳ vọng do ngẫu nhiên, **hệ số Cohen κ cho độ khó là 0,278**.

Cả hai lượt đều ghi nhận nhiều cảnh hơn ở nhóm đề xuất. Số ca khó lại phụ thuộc người rà. Chẳng hạn, ở `i1233`, Phú đánh dễ vì cảnh nhìn rõ, còn Việt Anh ghi khó vì vật bị che khuất. Với `i1429`, hai người cùng nhận ra cảnh núi và cùng đánh khó vì đối tượng cần khoanh rất nhỏ. Những trường hợp này cho thấy cần thống nhất đối tượng cần gán nhãn trước khi đánh giá độ khó.

### Thử dành 5/20 vị trí cho ảnh có cờ khó

Việt Anh thử phương pháp `quota` trên cùng 10 seed từ 0 đến 9 cho cả ba cách. Sau bước khử gần trùng, `quota` chọn 15 ảnh theo `combo`. Với 5 vị trí còn lại, thuật toán lọc các ảnh có `hard_meta=1`, loại ứng viên gần trùng với 15 ảnh đầu, rồi chia thành 5 cụm và lấy ảnh có độ tin cậy thấp nhất mỗi cụm. [Kết quả và ID ảnh theo từng seed](v1/results_quota.json)

| Phương pháp | Số nhóm cảnh trung bình ± độ lệch chuẩn | Cặp gần trùng trung bình trên 190 cặp | Tỷ lệ ảnh có cờ khó |
|---|---:|---:|---:|
| `random` | 15,10 ± 1,45 | 0 | 22% |
| `combo` | 16,40 ± 0,92 | 0 | 10% |
| `quota` | **17,80 ± 0,87** | 0 | **33%** |

So với `combo`, hạn ngạch giúp phủ thêm trung bình 1,4 nhóm cảnh và tăng tỷ lệ ảnh mang cờ khó từ 10% lên 33%. Cờ này cũng là điều kiện chọn 5 ảnh, vì vậy cần một lượt rà bằng mắt riêng để xác định tỷ lệ ca thực sự khó gán nhãn trong tập `quota`.

### Kiểm nguồn ảnh, quyền chia sẻ và định dạng nộp

Việt Anh đối chiếu 5 ảnh Day9 đã đổi tên với ảnh COCO val2017 bằng SHA-256 và kiểm lại 2 ảnh có điều khoản NoDerivs. Trong 7 ảnh được kiểm, 2 ảnh (`i1612`, `i1429`) được hiển thị theo CC BY-SA 2.0. Ba ảnh chờ xác minh thêm thông tin ghi công hoặc giấy phép trên Flickr. Hai ảnh NoDerivs được nhóm giữ ẩn trong bảng ảnh có chú thích. Như vậy, bảng công khai hiển thị **35/40 ảnh**. Cả 40 ảnh gốc đều có mặt trong lượt rà. [Nhật ký kiểm quyền](v1/rights_review.csv) · [Danh mục nguồn và giấy phép](https://github.com/chuphu2004/K5-L2-Day16-ChuThienPhu-2A202603114-DiverseSampling/blob/ec4f66f0fd573a93f8707fef0dd469e9a5d9b7bd/C/data_manifest.csv)

Việt Anh cũng chạy lại phần trình diễn và kiểm tra định dạng bài nộp. Hai phương pháp có đúng 20 ảnh mỗi bên, đủ 190 cặp mỗi phương pháp (380 cặp tất cả), và mọi ID trong bảng cặp đều thuộc đúng phương pháp. [Mã kiểm tra bài nộp](https://github.com/chuphu2004/K5-L2-Day16-ChuThienPhu-2A202603114-DiverseSampling/blob/ec4f66f0fd573a93f8707fef0dd469e9a5d9b7bd/C/lab/validate_submission.py)

## 5. Kết luận và giới hạn

Với ngân sách 15–25 ảnh, kết quả theo siêu dữ liệu nghiêng về cách khử gần trùng rồi lấy đại diện từng cụm. Ở K = 20, cả hai lượt rà đều xác nhận chiều hướng này. Độ tin cậy của YOLO lại có thể gây nhầm khi chọn ca khó. Ví dụ, mô hình cho điểm 0,86 với ảnh người bị che khuất `i0081`, và cho điểm 0 với cảnh mô phỏng `i1007` mà cả hai người đều đánh dễ. Sự khác biệt giữa ảnh mô phỏng và ảnh thật là một cách giải thích cho hiện tượng này.

Kết quả cần được đọc trong phạm vi của dữ liệu và quy trình rà.

- Nhóm cảnh tại mỗi nguồn có độ chi tiết khác nhau. Day9 gom theo lớp vật thể chiếm đa số, còn Day10 gom theo nhóm lớp COCO. Vectơ đặc trưng của YOLO26n phân tách khá rõ ảnh thật và ảnh mô phỏng, nhưng khó phân biệt các cảnh bên trong COCO.
- dHash có thể bỏ sót ảnh cùng nền nhưng khác vật thể. Quan hệ giữa ảnh gốc và ảnh biến đổi ở bộ `t03` giúp nhận ra thêm các cặp cùng nguồn.
- Hai lượt rà bằng mắt chỉ bao phủ seed 0. Trong lúc chấm, Việt Anh đã xem một bảng ảnh có chú thích và tham khảo gợi ý cho một số ảnh. Cần tính đến điều kiện này khi diễn giải mức đồng thuận giữa hai người.

Bước tiếp theo là thống nhất tiêu chí trên 14 ảnh lệch độ khó, rồi áp dụng tiêu chí đó khi rà tập `quota`. Một thử nghiệm riêng có thể so sánh đặc trưng YOLO với CLIP hoặc DINOv2 trên cùng kho ảnh.

## 6. Chạy lại kết quả

Từ thư mục gốc của repo, dùng Python với NumPy ≥ 2, Pillow và font DejaVu Sans. Kho đã có sẵn đặc trưng và hai phiếu rà.

```bash
cd C/lab
python select_samples.py 20          # So sánh năm phương pháp
python select_samples.py 20 --quota  # So sánh hạn ngạch trên cùng 10 seed
python agreement.py                  # Tính mức đồng thuận trên 40 ảnh
python validate_submission.py        # Kiểm định dạng và liên kết giữa các bảng
```

Để dựng lại kho và trích lại đặc trưng, đặt `LAB_REPOS` trỏ tới các thư mục ảnh gốc Day1–Day12, cài Ultralytics và PyTorch, rồi chạy `python build_pool.py` và `python features.py yolo26n-seg.pt` trong `C/lab`. Hướng dẫn tạo lại bảng ảnh công khai và mở giao diện rà trên máy nằm trong [README của bài nộp](https://github.com/chuphu2004/K5-L2-Day16-ChuThienPhu-2A202603114-DiverseSampling/blob/ec4f66f0fd573a93f8707fef0dd469e9a5d9b7bd/C/README.md).

## Cập nhật lượt rà trên kho v2

Việt Anh giữ 13 nhãn của các ảnh trùng SHA-256 và chấm thêm 27 ảnh mới. So với Phú, hai phiếu khớp 30/40 nhãn cảnh (75%) và 21/40 nhãn khó/dễ (52,5%, Cohen’s κ = 0,073). Việt Anh đánh khó 2/20 ảnh đối chứng và 8/20 ảnh đề xuất; Phú đánh khó lần lượt 11/20 và 10/20. [Phiếu v2](review2.csv) · [Kết quả đầy đủ](../README.md)
