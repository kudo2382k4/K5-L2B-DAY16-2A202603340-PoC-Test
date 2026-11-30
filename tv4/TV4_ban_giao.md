# TV4 · Đánh giá: bàn giao (Day 16 · Đề A)

## c4 · Kiểm logic xác minh bằng mắt trên dev

Chỉ chạy trên **bản sao** Colab, sau Ô 1 → Ô 5. Chỉ dùng nhãn dev, không đụng pool.
Ô 5 đã `del gt_dev`, nên ô này đọc lại nhãn dev rồi xóa đi khi xong.

```python
# Ô c4 (TV4, bản sao): 5 ảnh dev có fail_dev=True
# Tím = người nhỏ bị bỏ sót · xanh lá = người nhỏ đã được phát hiện · đỏ = khung cả ảnh conf ≥ CONF
from PIL import Image, ImageDraw
from IPython.display import display
gt_dev = load_gt(dev)
for f in [f for f in dev if fail_dev[f]][:5]:
    im = Image.open(IMG_DIR / f).convert('RGB'); d = ImageDraw.Draw(im)
    full_hi = hi(full_dev[f])
    for b in full_hi: d.rectangle(b[:4], outline=(255, 0, 0), width=2)
    for g in gt_dev[f]:
        if g[3] - g[1] < SMALL_H:
            missed = all(iou(g, b) < IOU for b in full_hi)
            d.rectangle(g, outline=(255, 0, 255) if missed else (0, 255, 0), width=2)
    print(f, img_info[f]['coco_url']); display(im)
del gt_dev
```

Mỗi ảnh phải có ít nhất 1 khung tím mà không có khung đỏ nào phủ lên.

### Kết quả c4 (TV4 chạy ngày 2026-11-30)

Chạy trên máy cục bộ (CPU), ultralytics 8.4.222, torch 2.15.0+cpu, `yolo11n.pt`, imgsz 640. Cùng logic với ô trên nhưng chỉ tải những ảnh dev có người nhỏ theo nhãn (73/500 ảnh). Cách chia dev/pool tính lại ra `SPLIT_HASH = 8489bfd8…cf60`, trùng số của TV2 và TV3. Không đọc nhãn pool. Đây là 5 ảnh đầu tiên (theo tên file) có `fail_dev=True`.

| Ảnh dev | Người nhỏ / bỏ sót | Có người nhỏ bị bỏ sót thật? | Ghi chú |
| --- | --- | --- | --- |
| [000000001584](http://images.cocodataset.org/val2017/000000001584.jpg) | 5 / 5 | Có | Hành khách sau kính xe buýt hai tầng, cao 20–25 px. Một người cạnh nhóm trẻ em có khung đỏ nhưng IoU chỉ 0,20. Ca khó: bị kính che. |
| [000000013348](http://images.cocodataset.org/val2017/000000013348.jpg) | 6 / 6 | Có | Nhân viên sân bay cạnh máy bay, cao 6–21 px. Mô hình không báo người nào. Ca bỏ sót rõ nhất. |
| [000000019109](http://images.cocodataset.org/val2017/000000019109.jpg) | 3 / 3 | Có, 2/3 | Hai người đứng sau hàng xe máy (14 và 24 px) đúng là bị bỏ sót. Khung thứ ba chỉ cao 3,9 px, mắt người không nhận ra: nhãn quá nhỏ, khó kiểm. |
| [000000034417](http://images.cocodataset.org/val2017/000000034417.jpg) | 1 / 1 | Không chắc | Chụp qua kính xưởng bánh. Khung 14 px nằm cạnh người áo xanh, có thể là người ở xa hoặc bóng phản chiếu trên kính. Nhãn đáng ngờ. |
| [000000045596](http://images.cocodataset.org/val2017/000000045596.jpg) | 1 / 1 | Có người, nhưng thực ra đã được phát hiện | Người cầm ô cao 26 px có khung đỏ phủ lên, nhưng khung đỏ rộng hơn nên IoU = 0,36 < 0,50 → bị tính là bỏ sót. Ca do IoU khắt khe, không phải mô hình không thấy. |

**Kết luận c4.**

- Hàm `has_target_failure` hoạt động đúng định nghĩa: 4/5 ảnh có người nhỏ bị bỏ sót thật mà mắt người xác nhận được.
- Có hai kiểu "lỗi" do định nghĩa chứ không do mô hình:
  - Khung lệch có IoU 0,3–0,5 (ảnh 45596).
  - Nhãn quá nhỏ hoặc đáng ngờ (khung 3,9 px ở ảnh 19109, ảnh 34417).
- Cả hai kiểu nên đưa vào phần Giới hạn của README. Gợi ý thử IoU 0,3 ở bước tiếp theo là có cơ sở.
- Không đổi tham số nào: định nghĩa đã chốt trong protocol, c4 chỉ để kiểm.

## Sau mốc khóa (đã làm, sau commit khóa `bad77bb` và kết quả `e8f1df4`)

- e2: `check_manifest.py` ĐẠT. `selected.csv` khớp từng dòng với `locked_lists.txt`, baseline đúng seed 16, không có ảnh dev. Bảng kết quả đã điền trong README mục "Đối chứng và kết quả" (7/50 so với 48/50, +82,0 điểm, nền 250/2000).
- e3: kiểm tay 10 ảnh pool, 10/10 khớp. Bảng nằm trong README mục "Phân tích lỗi".
- f2: phân tích 4 ảnh `fig_*`. Hai ca sai của proposed đều do nhãn COCO thiếu người thật mà SAHI thấy; ảnh 570756 có một nhãn lỗi rộng 375 × 20 px.

**Lead cần làm:**

- Merge nhánh `tv4-danh-gia`.
- `evidence/fig_credits.md` còn cột tác giả "(điền tay)". TV2 hoặc Lead cần điền trước khi nộp.
