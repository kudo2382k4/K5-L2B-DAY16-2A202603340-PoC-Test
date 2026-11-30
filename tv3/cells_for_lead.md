# TV3 · Bàn giao cho Lead (Day 16 · Đề A)

Đánh số ô theo `day16_A.ipynb` trên `main` (commit 0610dc5: Ô 1 → Ô 11).

## 1. Ô 2 · đặt SLICE đã chốt

Kết quả Ô 5 trên dev và quy tắc chọn: xem `tv3/TV3_ket_qua.md`. Ở Ô 2 giữ `SLICE, OVERLAP = 320, 0.2`.
Các tham số khác ở Ô 2 không đổi (đã đối chiếu từng dòng với `tv3/tv3_method.ipynb`).

## 2. Ô 4 · thêm một dòng cho Mac (tùy chọn)

Ô 4 trên `main` đã sửa lỗi `slice_size=SLICE` (giờ `sliced_pred` đọc `SLICE` lúc gọi), và Ô 6 truyền `SLICE` tường minh. TV3 không cần báo lỗi này nữa.
Chỉ khác một chỗ: nếu Lead chạy trên Mac thì thay dòng `DEVICE` bằng đoạn dưới. Trên Colab, kết quả vẫn là `cuda:0`.

```python
DEVICE = ('cuda:0' if torch.cuda.is_available()
          else 'mps' if torch.backends.mps.is_available() else 'cpu')
```

Ô 5 trên `main` giống hệt Ô 5 TV3 đã chạy, nên không cần sửa.

## 3. Ô 5b · kiểm tham số, chèn NGAY TRƯỚC Ô 6

```python
# Ô 5b — Kiểm tham số trước khi khóa (TV3)
import inspect
assert inspect.signature(sliced_pred).parameters['slice_size'].default is None, \
    'sliced_pred đang cố định kích thước ô lúc def: dùng Ô 4 bản mới trên main rồi chạy lại Ô 4!'
assert SLICE == 320, f'SLICE={SLICE} khác giá trị đã chốt ở Ô 5 (320)'
SPLIT_HASH = hashlib.sha256(('\n'.join(dev) + '|' + '\n'.join(pool)).encode()).hexdigest()
assert SPLIT_HASH == '8489bfd838ac442a4d247dba2e70346ae72928832dbd9b4d00da63a5e542cf60', \
    'Cách chia dev/pool khác bản TV2/TV3 đã kiểm: dừng, không chạy Ô 6'
print({'SLICE': SLICE, 'OVERLAP': OVERLAP, 'CONF': CONF, 'IOU': IOU, 'SMALL_H': SMALL_H, 'LOW': LOW,
       'K': K, 'SPLIT_SEED': SPLIT_SEED, 'BASELINE_SEED': BASELINE_SEED,
       'N_DEV': N_DEV, 'N_POOL': N_POOL, 'len(dev)': len(dev), 'len(pool)': len(pool), 'WEIGHTS': WEIGHTS})
```

## 4. Ô 12 · demo, đặt sau Ô 10 (trước Ô 11 đóng gói)

```python
# Ô 12 — Demo (TV3): SAHI thấy thêm người nhỏ mà bản cả ảnh bỏ sót
from PIL import Image, ImageDraw
from IPython.display import display
demo = next(f for f in proposed if verified[f] and img_info[f]['license'] in SHARE_OK)
sl = sliced_pred(demo)
n, s, extra = suspicion(full_pool[demo], sl)
im = Image.open(IMG_DIR / demo).convert('RGB'); d = ImageDraw.Draw(im)
for b in hi(full_pool[demo]): d.rectangle(b[:4], outline=(255, 0, 0), width=2)   # đỏ: cả ảnh
for b in extra:               d.rectangle(b[:4], outline=(255, 255, 0), width=2) # vàng: SAHI thấy thêm
print(f'{sid(demo)}: cả ảnh báo {len(hi(full_pool[demo]))} người | SAHI thấy thêm {n} người nhỏ '
      f'| điểm (①,②,③) = ({scores[demo][0]}, {scores[demo][1]}, {float(scores[demo][2]):.3f}) '
      f'| hạng {proposed.index(demo)+1}/{K}')
display(im)
```
