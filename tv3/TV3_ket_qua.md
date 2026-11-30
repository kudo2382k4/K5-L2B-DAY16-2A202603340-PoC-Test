# TV3 · Kết quả chốt tham số trên dev (Day 16 · Đề A)

> Chạy `tv3/tv3_method.ipynb` (Ô 1 → Ô 5) trên MacBook (CPU/MPS), ngày 2026-11-30: chỉ dùng nhãn của 500 ảnh dev, không đụng pool.

## Môi trường
```
python 3.13.7 | ultralytics 8.4.222 | sahi 0.14.1 | torch 2.15.0 | CUDA False | MPS True
```
Thiết bị chạy: `mps` (Ô 4 tự chọn). Trọng số `yolo11n.pt` do Ultralytics tải về lúc chạy Ô 4.

## Đối chiếu với notebook chung trên `main`
- Ô 2–5 của `tv3_method.ipynb` khớp `day16_A.ipynb` (commit 0610dc5): cùng `SPLIT_SEED=2026`, `BASELINE_SEED=16`, `N_DEV=500`, `N_POOL=2000`, `CONF=0.30`, `IOU=0.50`, `SMALL_H=32`, `LOW=0.05`, `SLICE=320`, `OVERLAP=0.2`, `yolo11n.pt`; Ô 3 chia giống hệt.
- Sau khi chạy, main có thêm Ô 1/Ô 3 bản TV2 (thêm assert và in SHA-256 cách chia, không đổi cách chia) và `GROUP_ID='2A202603340'` (bỏ tiền tố `NHOM-`). Hai thay đổi này không ảnh hưởng Ô 4–5, nên không chạy lại.
- Trước khi chạy, TV3 đã chép bản sửa `sliced_pred(slice_size=None)` của Lead vào Ô 4 và dùng `GROUP_ID`/`CHECKED_BY` như trên main. Chỉ giữ thêm dòng `mps` (Ô 4) và ô thử Ô 4b.
- SHA-256 cách chia dev/pool tính lại trên máy này: `8489bfd838ac442a4d247dba2e70346ae72928832dbd9b4d00da63a5e542cf60`, trùng số TV2 đưa ra. 5 ảnh baseline đầu (`random.Random(16).sample(pool, 50)`) cũng trùng: `000000216296.jpg`, `000000279541.jpg`, `000000287545.jpg`, `000000168330.jpg`, `000000247917.jpg`.

## Thử SAHI-diff trên 20 ảnh dev (Ô 4b, không dùng nhãn)
```
file               cả ảnh≥0.3  SAHI  ①thêm  ②lưng chừng  ③tổng conf
000000013348.jpg            0     3      3            4       1.480
000000001584.jpg            4     5      0           11       0.000
000000015272.jpg            0     0      0            8       0.000
000000002923.jpg            0     0      0            5       0.000
000000015517.jpg            0     0      0            4       0.000
000000000785.jpg            1     1      0            2       0.000
000000002685.jpg            6     6      0            2       0.000
000000000139.jpg            1     1      0            1       0.000
000000001675.jpg            0     0      0            0       0.000
000000002149.jpg            0     0      0            0       0.000
000000002157.jpg            0     0      0            0       0.000
000000003553.jpg            1     2      0            0       0.000
000000003661.jpg            0     0      0            0       0.000
000000006012.jpg            0     0      0            0       0.000
000000006954.jpg            5     6      0            0       0.000
000000007108.jpg            0     0      0            0       0.000
000000007818.jpg            0     0      0            0       0.000
000000010764.jpg            1     2      0            0       0.000
000000013546.jpg            3     2      0            0       0.000
000000014038.jpg            0     0      0            0       0.000
Thời gian: cả ảnh 4.3s, SAHI 1.5s cho 20 ảnh -> ước tính Ô 6 (2000 ảnh) ~ 10 phút
```
Ước tính 10 phút ở trên bị đội lên vì có thời gian khởi động mô hình. Ô 5 chạy cả ảnh và 3 × 500 lượt SAHI chỉ hết 158 s, nên Ô 6 (2000 ảnh, 1 cỡ ô) trên máy này dự kiến mất khoảng 5 phút (trên Colab GPU còn nhanh hơn).

## Output Ô 5
```
Tỷ lệ nền trên dev: 65/500
Ngẫu nhiên trên dev: 5/30
slice=256: precision@30 = 26/30 | ảnh có SAHI-diff > 0: 57
slice=320: precision@30 = 26/30 | ảnh có SAHI-diff > 0: 46
slice=480: precision@30 = 26/30 | ảnh có SAHI-diff > 0: 21
```

## SLICE đề xuất: 320 px
Quy tắc: precision@30 cao nhất; hòa hoặc chênh ≤ 1 ảnh thì giữ 320 (giá trị chốt trước khi xem dev).
Cả ba cỡ ô đều đạt 26/30, hòa nhau, nên giữ `SLICE = 320`. Ô 2 không cần đổi.
Precision của slice chọn cao hơn ngẫu nhiên trên dev: 26/30 (86,7%) so với 5/30 (16,7%). Tỷ lệ nền trên dev là 65/500 = 13%.

## Thời gian chạy
Ô 1: 1,2 s · Ô 2: 0,003 s · Ô 3: 0,2 s · Ô 4: 10,3 s (gồm tải `yolo11n.pt` 5,4 MB) · Ô 4b: 5,8 s · Ô 5: 157,7 s. Tổng Ô 1 → Ô 5 khoảng 3 phút.
Ô 1 chỉ mất 1,2 s vì dữ liệu COCO đã được tải từ trước:
- Ảnh val2017 (~815 MB) tải bằng chính Ô 1 trong lần chạy đầu, mất khoảng 5 phút.
- File nhãn (253 MB) tải trên một kết nối chỉ được 60–300 KB/s, nên TV3 tải lại bằng 16 kết nối song song (khoảng 1,5 phút) rồi chạy lại notebook từ Ô 1.

## Lần chạy chính thức của Lead (main, commit bad77bb → e8f1df4)
Lead chạy `day16_A_local_run.ipynb` bằng `tools/run_local.py` trên Windows 11 + RTX 4050 Laptop GPU (`python 3.12.10 | ultralytics 8.4.223 | sahi 0.14.1 | torch 2.6.0+cu124`). Mã Ô 2–5 giống bản TV3, trừ hai chỗ không đổi kết quả: `full_pred` chạy theo lô 16 ảnh (tránh hết bộ nhớ GPU) và dòng `DEVICE` không có nhánh `mps`. Tham số Ô 2 trùng hết.

```
Ô 5 (dev):  nền 65/500 | ngẫu nhiên 5/30 | slice 256: 26/30 (58) | slice 320: 26/30 (47) | slice 480: 25/30 (20)
Ô 6 (pool): SLICE 320 | SAHI-diff > 0: 195 ảnh | khung lưng chừng > 0: 493 ảnh
            SHA-256 08c5c2c309e91fa75955683beaceb748858fcfc8eeadd6d459f37348dca95956 | 2026-11-30T17:48:11
Ô 7 (pool): Baseline 7/50 = 14,0% | Proposed 48/50 = 96,0% | chênh +82,0 điểm % | nền 250/2000 = 12,5% | trùng 1 ảnh
```
Thời gian (từ metadata notebook): Ô 5 khoảng 135 s, Ô 6 khoảng 230 s.

Theo quy tắc ghi trước (commit bddc3b6), 256 và 320 hòa 26/30 nên giữ `SLICE=320`, cùng kết luận với lần chạy của TV3 trên Mac. Số ảnh có SAHI-diff > 0 lệch 1 ảnh mỗi cỡ so với Mac (57/46/21), và slice 480 ra 25/30 thay vì 26/30: do khác phần cứng (MPS so với CUDA), không đổi lựa chọn.

Ô 5b và Ô 12 trong `tv3/cells_for_lead.md` **chưa được chèn** vào notebook chung. Ô 5b không còn cần: output Ô 6 in `SLICE 320` và TV3 đã kiểm lại các tham số sau khi chạy (mục dưới). Ô 12 vẫn để trong `cells_for_lead.md`; khi demo dùng ảnh `evidence/fig_dung_coco-364884.jpg` (proposed hạng 7, verified=true), chính là ảnh Ô 12 sẽ chọn.

## TV3 kiểm lại sau khi Lead chạy (trên nhánh tv3-phuong-phap, đã merge main)
- SHA-256 `evidence/locked_lists.txt` = `08c5c2c3…95956`, khớp output Ô 6 và `submission.json`. ĐẠT
- Commit khóa bad77bb (17:48:12) có trước khi Ô 7 chạy (17:48:16 theo metadata). ĐẠT
- `evidence/selected.csv`: 100 dòng, mỗi cách hạng 1–50, `verified` viết thường `true`/`false`, thứ tự trùng `locked_lists.txt`. ĐẠT
- Mọi `sample_id` có trong `data_manifest.csv` với `role=pool` (99 ảnh, 1 ảnh trùng). ĐẠT
- Chia lại từ tên file theo seed 2026: SHA-256 cách chia `8489bfd8…cf60`; không ảnh dev nào trong `selected.csv`; 50 baseline = `random.Random(16).sample(pool, 50)`. ĐẠT
- Mọi ảnh `verified=true` đều có ít nhất một người nhỏ (< 32 px, iscrowd=0) trong nhãn COCO. ĐẠT
- `tools/check_manifest.py --images tv3/coco/val2017`: baseline 7/50, proposed 48/50, `KẾT QUẢ: ĐẠT`. ĐẠT
- `submission.json`: SLICE 320, K 50, seed 16, pool seed 2026, CONF 0.30, IoU 0.50, 32 px. ĐẠT
- Lưu ý (không phải phần TV3): cột `group_id` trong `data_manifest.csv` là `unknown` ở cả 99 dòng (Ô 8 ghi cứng), trong khi `GROUP_ID='2A202603340'`.

Đoạn “Cài đặt và chạy lại” đã chép vào `README.md` với số của lần chạy chính thức.

## Kịch bản demo 1 phút
1. **Vấn đề (10 s).** YOLO11n chạy cả ảnh ở 640 px bỏ sót người nhỏ (cao < 32 px). Trong pool 2.000 ảnh COCO, 250 ảnh (12,5%) có lỗi này; chọn ngẫu nhiên 50 ảnh chỉ tìm được khoảng 6 ảnh.
2. **Cách làm (15 s).** Chạy cùng mô hình trên từng ô 320×320 (SAHI). Người nhỏ được phóng to khoảng 2 lần. Ảnh nào SAHI thấy người nhỏ mà bản cả ảnh không báo thì xếp lên đầu, không cần nhãn.
3. **Chốt trên dev, không nhìn pool (10 s).** 500 ảnh dev: ngẫu nhiên 5/30, SAHI-diff 26/30. Cỡ ô 320 được chốt ở đây, trước khi chạy pool.
4. **Kết quả trên pool (15 s).** Khóa danh sách trước khi mở nhãn (SHA-256 `08c5c2c3…`, commit bad77bb). Ngẫu nhiên 7/50 = 14%, SAHI-diff 48/50 = 96%, hơn 82 điểm phần trăm.
5. **Chạy lại tại chỗ (10 s).** Mở `evidence/fig_dung_coco-364884.jpg`: khán đài trượt tuyết với rất nhiều người nhỏ (khung xanh lá theo nhãn); bản cả ảnh chỉ báo 1 người (khung đỏ), còn SAHI thấy thêm khoảng chục người (khung vàng). Chạy `shasum -a 256 evidence/locked_lists.txt` ra đúng chuỗi đã khóa. Ca sai: `fig_sai_coco-151480.jpg` (proposed hạng 29, verified=false).
