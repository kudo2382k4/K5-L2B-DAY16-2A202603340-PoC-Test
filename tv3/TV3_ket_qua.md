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

## Đoạn cho README · mục “Cài đặt và chạy lại” (Lead điền thêm số của runtime chính)

**Môi trường.** «máy/GPU của runtime chính — Lead điền». TV3 đã chạy thử Ô 1 → Ô 5 trên MacBook (CPU/MPS) với python 3.13.7, ultralytics 8.4.222, sahi 0.14.1, torch 2.15.0 (dòng in ở Ô 1). Lead thay bằng dòng phiên bản in ở Ô 1 trên runtime chính. Trọng số `yolo11n.pt` do Ultralytics tải tự động.

**Thứ tự chạy.** Notebook chung chạy Ô 1 → Ô 11 theo thứ tự, chèn Ô 5b ngay trước Ô 6 và Ô 12 (demo) sau Ô 10b; xem `tv3/cells_for_lead.md`. Tham số ở Ô 2: `SPLIT_SEED=2026`, `BASELINE_SEED=16`, `N_DEV=500`, `N_POOL=2000`, `K=50`, `CONF=0.30`, `IOU=0.50`, `SMALL_H=32`, `LOW=0.05`, `SLICE=320`, `OVERLAP=0.2`. Đổi `SLICE` thì phải chạy lại Ô 2–4, và Ô 5b kiểm điều này trước khi khóa.

**Chốt tham số trên dev (Ô 5).** Chỉ dùng nhãn 500 ảnh dev; tỷ lệ nền 65/500. precision@30: ngẫu nhiên 5/30; slice 256 26/30; slice 320 26/30; slice 480 26/30. Ba cỡ ô hòa nhau nên giữ `SLICE=320` (giá trị chốt trước khi xem dev). Chi tiết trong `tv3/TV3_ket_qua.md` và `tv3/tv3_method.ipynb`.

**Bước chạy lại khi demo.**
1. Chạy Ô 2, Ô 3, rồi `random.Random(16).sample(pool, 50)`: ra đúng 50 dòng baseline trong `evidence/locked_lists.txt` (5 ảnh đầu: `000000216296.jpg`, `000000279541.jpg`, `000000287545.jpg`, `000000168330.jpg`, `000000247917.jpg`).
2. Ô 12: chạy `sliced_pred` trên một ảnh đúng của proposed, SAHI thấy thêm người nhỏ (khung vàng) mà bản cả ảnh bỏ sót.
3. Chạy lại Ô 1 → Ô 6 ra cùng SHA-256 «SHA-256 locked_lists.txt — Lead điền sau Ô 6», vì mọi bước đều cố định seed hoặc tất định.
