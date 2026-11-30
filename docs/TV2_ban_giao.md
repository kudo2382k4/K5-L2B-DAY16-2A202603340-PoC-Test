# TV2 → Lead: bàn giao phần Dữ liệu và quyền

Theo sơ đồ bàn giao trong hướng dẫn: Ô 1, 3, 8 đã thử; bảng giấy phép; đoạn Dữ liệu và quyền.

| Sản phẩm | Ở đâu |
| --- | --- |
| Ô 1, Ô 3, Ô 8, Ô 10b | Lead đã chép vào `day16_A.ipynb` (commit `020e748`); TV2 đã đối chiếu, khớp từng chữ với `tools/tv2_cells.py`. Bản riêng: `docs/tv2_cells.ipynb` |
| Bảng giấy phép | Mục 2 bên dưới |
| Đoạn Dữ liệu và quyền sử dụng | Đã viết thẳng vào `README.md` |
| Script rà manifest | `tools/check_manifest.py` |

## 1. Lead cần làm gì với các ô của TV2

| Ô | Vị trí trong `day16_A.ipynb` | Khác bản trong hướng dẫn |
| --- | --- | --- |
| Ô 1 | Đầu tiên | Chạy lại sau khi Colab ngắt sẽ không tải lại phần đã có; kiểm đủ 5000 ảnh. |
| Ô 3 | Sau Ô 2 | Thêm `assert` đủ 5000 / 500 / 2000; in `SHA-256 cách chia` và số ảnh pool theo giấy phép. Cần `hashlib` (đã import ở Ô 2). |
| Ô 8 | Sau Ô 7 | Báo lỗi nếu `CHECKED_BY` còn là `'Ten-thanh-vien'`; kiểm mọi ảnh đã chọn thuộc pool; in số ảnh `share_allowed=yes`. |
| Ô 10b (mới) | Ngay sau Ô 10 | Ghi `evidence/fig_credits.md`: nguồn, giấy phép và trang Flickr của từng `fig_*.jpg`. |

Ô 2 trong `day16_A.ipynb` đã đặt (Lead, commit `020e748`):

```python
GROUP_ID   = '2A202603340'      # mã nhóm học viên
CHECKED_BY = 'Nguyen Dinh Phu'  # TV2 là người kiểm quyền
```

**Số để Lead so khi chạy Ô 3 trên runtime chính** (đã tính từ tên file và thông tin ảnh, không đọc nhãn):

```
5000 ảnh | 500 dev | 2000 pool
SHA-256 cách chia dev/pool: 8489bfd838ac442a4d247dba2e70346ae72928832dbd9b4d00da63a5e542cf60
```

Nếu SHA-256 khác, cách chia đã bị đổi (sai seed, sai N, hoặc thiếu ảnh): dừng lại, không chạy Ô 5–6.

Năm ảnh baseline đầu tiên phải là `000000216296.jpg`, `000000279541.jpg`, `000000287545.jpg`, `000000168330.jpg`, `000000247917.jpg` (`random.Random(16).sample(pool, 50)`). Dùng được làm bước demo "chạy lại ra đúng danh sách".

## 2. Bảng giấy phép COCO 2017 val

Nguồn: trường `licenses` và `images[].license` trong `instances_val2017.json` (COCO 2017, COCO Consortium). Đây là thông tin ảnh, không phải nhãn, nên đọc trước khi khóa danh sách vẫn đúng luật.

| id | Giấy phép ảnh (Flickr) | Toàn val2017 | dev (500) | pool (2000) | Dùng học tập phi thương mại | Đăng lại ảnh đã vẽ khung | `share_allowed` |
| --- | --- | ---: | ---: | ---: | --- | --- | --- |
| 1 | [CC BY-NC-SA 2.0](http://creativecommons.org/licenses/by-nc-sa/2.0/) | 1431 | 140 | 557 | Được | Chưa chắc (NC + SA) | `review` |
| 2 | [CC BY-NC 2.0](http://creativecommons.org/licenses/by-nc/2.0/) | 630 | 62 | 266 | Được | Chưa chắc (NC) | `review` |
| 3 | [CC BY-NC-ND 2.0](http://creativecommons.org/licenses/by-nc-nd/2.0/) | 1414 | 147 | 546 | Được | Không (ND cấm bản chỉnh sửa) | `review` |
| 4 | [CC BY 2.0](http://creativecommons.org/licenses/by/2.0/) | 857 | 90 | 350 | Được | Được, ghi tác giả + nêu đã chỉnh sửa | `yes` |
| 5 | [CC BY-SA 2.0](http://creativecommons.org/licenses/by-sa/2.0/) | 417 | 35 | 173 | Được | Được, ghi tác giả, chia sẻ cùng giấy phép | `yes` |
| 6 | [CC BY-ND 2.0](http://creativecommons.org/licenses/by-nd/2.0/) | 246 | 26 | 105 | Được | Không (ND) | `review` |
| 7 | [No known copyright restrictions](http://flickr.com/commons/usage/) | 5 | 0 | 3 | Được | Được | `yes` |
| 8 | [United States Government Work](http://www.usa.gov/copyright.shtml) | 0 | 0 | 0 | Được | Được | `yes` |
| | **Tổng** | **5000** | **500** | **2000** | | | **526 ảnh pool `yes` (26,3%)** |

- Nhãn (`instances_val2017.json`): CC BY 4.0, COCO Consortium.
- Mọi ảnh dùng trong lab đều `rights_status=allowed`, vì cả 8 giấy phép cho phép dùng học tập phi thương mại. Không ảnh nào phải đưa vào `excluded`.
- Chỉ 26% pool có `share_allowed=yes`. Với K = 50, danh sách proposed dự kiến có khoảng 13 ảnh được phép làm minh họa, đủ cho ≥ 3 ảnh ở Ô 10. Ô 10 đã lọc sẵn `SHARE_OK = {4, 5, 7, 8}`.
- Mô hình YOLO11n (Ultralytics): AGPL-3.0, huấn luyện trên COCO train2017, không dùng val2017. SAHI: MIT.
- Ngày truy cập và ngày kiểm quyền trong manifest là ngày Lead chạy (`TODAY` ở Ô 2).

## 3. Kết quả chạy thử (máy TV2, N_DEV, N_POOL, K = 30, 60, 10)

Chạy: `python tools/test_tv2_cells.py <thư_mục_coco_tạm> <thư_mục_kết_quả>`. Script dùng `instances_val2017.json` thật, 5000 tệp giữ chỗ cho tên ảnh và tải 60 ảnh pool thật. Ô 6, 7, 10 được giả lập: danh sách và `verified` là ngẫu nhiên, **không phải kết quả thí nghiệm**.

```
=== Ô 1: kiểm cú pháp shell, chạy phần Python ===
  cú pháp shell: OK
  chạy lại khi dữ liệu đã có (phải bỏ qua tải): OK
COCO val2017: đủ 5000 ảnh và tệp nhãn
=== Ô 2 (bản thử) + Ô 3 ===
5000 ảnh | 30 dev | 60 pool
SHA-256 cách chia dev/pool: 10d8c0d5ed173a1afa3fa8dc9e4fed4aa1e2236ee24cf4f7c2d81911205e9dd7
=== Ô 8 ===
Đã ghi .../data_manifest.csv | 19 ảnh | 5 share_allowed=yes | 14 review
=== Ô 10 giả lập + Ô 10b ===
3 ảnh minh họa, đủ cột nguồn và giấy phép
$ python tools/check_manifest.py --k 10 --images .../val2017
manifest: 19 dòng | share_allowed: {'yes': 5, 'review': 14}
KẾT QUẢ: ĐẠT
```

Thử bản lỗi cố ý (True viết hoa, thiếu một dòng manifest, `Ten-thanh-vien`, role=dev): `check_manifest.py` báo đủ 4 lỗi.

**Chưa thử trên máy TV2:** dòng `pip install` và phần tải thật trong Ô 1 (khoảng 1 GB), và dòng in phiên bản `ultralytics`/`sahi`. Hai phần này chạy lần đầu trên runtime chính.

Dữ liệu thử chỉ nằm trong thư mục tạm và đã xóa sau khi thử. Không có ảnh nào trong repo.

## 4. Việc TV2 làm tiếp sau khi Lead chạy Ô 7–10

1. Rà manifest (mốc 75–90'): tải `data_manifest.csv`, `evidence/selected.csv`, `submission.json` về repo, rồi chạy

   ```
   python tools/check_manifest.py
   ```

   Kết quả phải là `ĐẠT`. Trên Colab có thể kiểm thêm checksum: `!python tools/check_manifest.py --root /content/A --images /content/coco/val2017`.
2. Ghi nguồn ảnh minh họa (mốc 90–110'): mở từng link "Trang ảnh" trong `evidence/fig_credits.md`, điền tên tác giả vào cột "Tác giả". Nếu trang Flickr không còn công khai, ghi "không còn truy cập được (ngày …)", giữ link COCO và giấy phép.
