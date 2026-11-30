# Day 16 · Đề A · Tìm thêm ảnh có người nhỏ bị bỏ sót

Tìm thêm ảnh chứa người nhỏ mà mô hình đã bỏ sót. So sánh cách tìm của nhóm với chọn ngẫu nhiên. Đây là bài làm theo nhóm.

## Nộp bài theo 4 bước

1. Sao chép cả thư mục mẫu của đề A. Giữ nguyên tên tệp và tiêu đề cột CSV.
2. Mở `submission.json`. Điền mã nhóm vào `group_id` và cấu hình thử nghiệm vào mục `protocol`. Giữ nguyên `schema` và `track`. Đổi `status` thành `completed` nếu đã hoàn thành, hoặc `partial` nếu nộp phần đã làm. Với bài chạy lỗi, ghi bước lỗi, log và hướng sửa trong báo cáo.
3. Điền `data_manifest.csv` và các bảng trong `evidence/` rồi lưu CSV dạng UTF-8. Hoàn thành phần **Khung báo cáo nộp bài** bên dưới.
4. Chuẩn bị một link repo hoặc notebook mà người chấm có quyền xem. Đặt README, JSON và CSV cùng bài nộp. Nếu dùng notebook, đính kèm hoặc liên kết tới các tệp minh chứng từ notebook. Xem thông báo của Lab Coach về kênh nộp, thời hạn và ai cần gửi link.

## Cách làm và ghi kết quả

- Trong `protocol.target_failure`, định nghĩa người nhỏ và thế nào là một ca bỏ sót. Nếu dùng mô hình phát hiện, ghi phiên bản, ngưỡng tin cậy và ngưỡng IoU (độ chồng giữa hai khung bao) dùng để xác minh.
- Chọn cùng `K` ảnh từ cùng kho ứng viên cho hai cách. Dùng chọn ngẫu nhiên làm đối chứng. Tách tập dùng để phát triển phương pháp khỏi kho ứng viên. Nếu giả lập kho chưa gán nhãn, chỉ mở nhãn sau khi đã chốt danh sách.
- Điền `evidence/selected.csv`. Đặt `method=baseline` cho chọn ngẫu nhiên và `method=proposed` cho cách của nhóm. Đánh `rank` từ 1 đến `K` riêng cho mỗi cách. `verified=true` khi ảnh có lỗi mục tiêu đã xác minh, `false` khi đã kiểm và ảnh không có lỗi đó.
- Báo tỷ lệ ảnh có lỗi mục tiêu cho từng cách và mức chênh theo điểm phần trăm. Nếu đối chứng bằng 0, chỉ báo chênh lệch. Minh họa ít nhất **3 ảnh** đúng hoặc sai bằng tư liệu được phép chia sẻ.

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
  "track": "A",
  "status": "completed",
  "protocol": {
    "pool": "kho-demo-v1",
    "evaluation_unit": "image",
    "baseline": {
      "name": "Lấy mẫu ngẫu nhiên",
      "seed": 16
    },
    "proposed": {
      "name": "Tìm ảnh tương tự",
      "seed": null
    },
    "split_rule": "Tách tập dev khỏi kho ứng viên theo cảnh.",
    "verification_rule": "Đối chiếu nhãn gốc và dự đoán sau khi khóa danh sách. Ngưỡng tin cậy 0,30 và IoU 0,50.",
    "k": 2,
    "target_failure": "Ảnh có ít nhất một người cao dưới 32 px mà detector bỏ sót."
  }
}
```

`data_manifest.csv` minh họa một dòng. Thêm một dòng cho mỗi mẫu dùng trong các bảng minh chứng.

```csv
sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id
img-01,DuLieuDemo,https://example.org/day16-demo,v1,goc-01,2026-11-29,Giay-phep-demo,allowed,lab,2026-11-29,Nguoi-kiem-demo,no,none,,pool,scene-01
```

`evidence/selected.csv`

```csv
method,rank,sample_id,verified,reference
baseline,1,img-02,false,README.md
baseline,2,img-03,false,README.md
proposed,1,img-01,true,README.md
proposed,2,img-02,false,README.md
```

Kết quả ví dụ: đối chứng 0/2, cách của nhóm 1/2, chênh lệch **+50 điểm phần trăm**.

## Khung báo cáo nộp bài

Điền nội dung thật dưới từng mục sau.

### Vấn đề và nghiên cứu

**Phạm vi.** Nhóm tìm ảnh có người nhỏ mà detector bỏ sót trên COCO 2017 `val2017`. Mô hình bị kiểm tra là YOLO11n (Ultralytics), chạy trên cả ảnh với `imgsz=640`.

- **Người nhỏ:** khung `person` có `iscrowd=0` và cao dưới 32 px. Mốc 32 px theo định nghĩa vật thể nhỏ của COCO (diện tích dưới 32²).
- **Ca bỏ sót:** người nhỏ không khớp với khung dự đoán nào có độ tin cậy ≥ 0,30 và IoU ≥ 0,50.
- **Đơn vị đếm:** ảnh. Một ảnh có lỗi khi có ít nhất một ca bỏ sót.

**Giả thuyết.** Có hai dấu hiệu cho thấy một ảnh nhiều khả năng chứa người nhỏ bị bỏ sót:

1. Cắt ảnh thành ô nhỏ rồi chạy lại cùng mô hình (SAHI), ô đó thấy thêm người nhỏ mà bản chạy cả ảnh không thấy.
2. Bản chạy cả ảnh có khung người nhỏ với độ tin cậy lưng chừng (0,05–0,30), tức mô hình "thấy lờ mờ" nhưng không đủ tự tin để báo.

Vì vậy, chọn K = 50 ảnh theo hai dấu hiệu này sẽ cho tỷ lệ ảnh có lỗi cao hơn chọn ngẫu nhiên 50 ảnh từ cùng pool.

**Tài liệu đã đọc.**

- F. C. Akyon, S. O. Altinuc, A. Temizel. *Slicing Aided Hyper Inference and Fine-tuning for Small Object Detection*. ICIP 2022, arXiv:2202.06934. Bài này cho thấy suy luận trên các ô chồng nhau, mỗi ô được phóng to, giúp phát hiện vật nhỏ tốt hơn mà không cần huấn luyện lại. Nhóm dùng chênh lệch giữa suy luận theo ô và suy luận cả ảnh làm tín hiệu nghi bỏ sót.
- T.-Y. Lin và cộng sự. *Microsoft COCO: Common Objects in Context*. ECCV 2014, arXiv:1405.0312. Nguồn của bộ dữ liệu và định nghĩa vật thể nhỏ.
- B. Settles. *Active Learning Literature Survey*. Computer Sciences Technical Report 1648, University of Wisconsin–Madison, 2009. Cơ sở cho việc chọn mẫu theo độ không chắc chắn của mô hình (tiêu chí khung độ tin cậy lưng chừng).

**Lý do chọn phương pháp.**

- Không cần nhãn khi chọn, đúng điều kiện giả lập kho chưa gán nhãn.
- Dùng lại chính mô hình đang kiểm tra, không cần mô hình thứ hai.
- Cách chọn tất định, chạy lại cho cùng kết quả.
- Tham số duy nhất cần chốt là kích thước ô SAHI, và tham số này được chọn trên tập dev tách riêng khỏi pool.

### Dữ liệu và quyền sử dụng

**Lý do chọn dữ liệu.** Nhóm dùng COCO 2017 val (5.000 ảnh, [cocodataset.org](https://cocodataset.org), tệp `val2017.zip` và `instances_val2017.json` trong `annotations_trainval2017.zip`) vì ba lý do:
- Có nhãn khung `person` nên xác minh được "người nhỏ bị bỏ sót" một cách tự động, theo cùng một quy tắc cho cả hai cách chọn.
- Có nhiều người ở xa, kích thước nhỏ trong cảnh đường phố, thể thao và đám đông.
- YOLO11n được huấn luyện trên COCO train2017, không dùng val2017, nên kết quả trên val2017 không bị lẫn dữ liệu huấn luyện.

Ngày truy cập ghi trong cột `access_date` của `data_manifest.csv`.

**Cách chia tập.**
- Sắp xếp 5.000 tên file, xáo bằng `random.Random(2026)`. 500 ảnh đầu là **dev**: được mở nhãn, chỉ dùng để chốt kích thước ô SAHI. 2.000 ảnh tiếp theo là **pool**: kho ứng viên, coi như chưa gán nhãn. 2.500 ảnh còn lại không dùng.
- Việc chia chỉ dựa vào tên file, chạy trước khi đọc nhãn. Nhóm không lọc pool theo "ảnh có người", vì muốn lọc như vậy phải đọc nhãn.
- Dấu vân tay của cách chia (SHA-256 của danh sách dev và pool, in ở Ô 3) là `8489bfd838ac442a4d247dba2e70346ae72928832dbd9b4d00da63a5e542cf60`. Chạy lại ở bất kỳ máy nào cũng phải ra đúng chuỗi này.
- Đơn vị đếm là ảnh. Mỗi ảnh COCO là một ảnh Flickr riêng và COCO không có mã cảnh, nên tách theo ảnh và ghi `group_id=unknown` trong manifest.
- Manifest có một dòng cho mỗi ảnh xuất hiện trong `evidence/selected.csv`, `role=pool`, kèm URL gốc, giấy phép và checksum SHA-256 của ảnh.

**Quyền của dữ liệu, nhãn và mô hình.**

| Thành phần | Giấy phép / điều khoản | Cách dùng trong bài |
| --- | --- | --- |
| Ảnh COCO val2017 | Mỗi ảnh theo giấy phép Flickr ghi trong `images[].license`. COCO Consortium không sở hữu ảnh. | Học tập phi thương mại. Ảnh chỉ nằm trên Colab, không đưa lên GitHub. |
| Nhãn `instances_val2017.json` | CC BY 4.0, COCO Consortium | Chỉ dùng để xác minh sau khi khóa danh sách, và để chốt tham số trên dev. |
| YOLO11n (Ultralytics, `yolo11n.pt`) | AGPL-3.0 | Dùng nguyên trọng số đã huấn luyện sẵn, không sửa, không phân phối lại. |
| SAHI | MIT | Thư viện suy luận cắt ô. |

Phân bố giấy phép ảnh, đọc từ thông tin ảnh chứ không phải nhãn:

| Giấy phép ảnh | dev | pool | `share_allowed` |
| --- | ---: | ---: | --- |
| CC BY-NC-SA 2.0 | 140 | 557 | `review` |
| CC BY-NC 2.0 | 62 | 266 | `review` |
| CC BY-NC-ND 2.0 | 147 | 546 | `review` |
| CC BY 2.0 | 90 | 350 | `yes` |
| CC BY-SA 2.0 | 35 | 173 | `yes` |
| CC BY-ND 2.0 | 26 | 105 | `review` |
| No known copyright restrictions | 0 | 3 | `yes` |
| United States Government Work | 0 | 0 | `yes` |

- Cả 8 giấy phép đều cho phép dùng học tập phi thương mại, nên mọi ảnh có `rights_status=allowed` và không ảnh nào bị `excluded`.
- Ảnh minh họa có vẽ thêm khung bao, tức là bản đã chỉnh sửa và được đăng lại trong repo. Vì vậy nhóm chỉ dùng ảnh `share_allowed=yes`: CC BY, CC BY-SA, không giới hạn bản quyền, hoặc tác phẩm của chính phủ Mỹ.
- Ảnh NC và ND được ghi `review` và không dùng làm minh họa. Với ND, lý do là giấy phép không cho đăng bản đã chỉnh sửa. Với NC, nhóm chưa chắc việc đăng công khai có hợp lệ hay không.
- Pool có 526/2.000 ảnh (26,3%) được phép chia sẻ.
- Nguồn, giấy phép và trang Flickr của từng ảnh minh họa ghi trong `evidence/fig_credits.md`, kèm ghi chú rằng nhóm đã vẽ thêm khung.
- Người kiểm quyền: Nguyen Dinh Phu (TV2), trùng cột `rights_checked_by` trong manifest. Bảng chi tiết: `docs/TV2_ban_giao.md`.

**Người trong ảnh.** Nhóm không tự thu dữ liệu, không có người tham gia và không dùng dữ liệu diễn cảnh hay mô phỏng. Người trong ảnh COCO là người thật do người dùng Flickr chụp. Nhóm chỉ đếm khung bao, không nhận diện danh tính, và chỉ đăng lại ảnh có giấy phép cho phép.

**Giới hạn.**
- Nhãn COCO có thể thiếu người rất nhỏ. Một ảnh bị chấm `false` có thể vẫn có người nhỏ bị bỏ sót nhưng không có nhãn.
- Ngưỡng "nhỏ" dùng chiều cao < 32 px. COCO định nghĩa vật nhỏ theo diện tích < 32², nên hai cách đếm không trùng hoàn toàn.
- Không có mã cảnh. Hai ảnh cùng tác giả hoặc cùng sự kiện có thể nằm ở cả dev và pool.
- COCO không lưu tên tác giả, và một số trang Flickr gốc đã bị xóa hoặc chuyển sang riêng tư, nên việc ghi tên tác giả phụ thuộc vào việc trang còn truy cập được.
- Chỉ dùng 2.500/5.000 ảnh val2017 cho vừa thời gian lab.

### Cài đặt và chạy lại

**Môi trường của lần chạy chính thức (Lead).** `python 3.12.10 | ultralytics 8.4.223 | sahi 0.14.1 | torch 2.6.0+cu124 | GPU True`, máy Windows 11 với NVIDIA GeForce RTX 4050 Laptop GPU (dòng in ở Ô 1 của `day16_A_local_run.ipynb`). Lead chạy trên máy cục bộ thay cho Colab, bằng `tools/run_local.py`: mã các ô giữ nguyên như `day16_A.ipynb`, chỉ đổi đường dẫn `/content/coco` → `C:/tmp/day16/coco` và `/content/A` → `C:/tmp/day16/A`; Ô 1 (lệnh shell của Colab) được thay bằng ô kiểm dữ liệu cục bộ, Ô 11 (đóng gói trên Colab) bỏ qua. COCO tải sẵn từ cocodataset.org; trọng số `yolo11n.pt` tải sẵn từ trang phát hành của Ultralytics (`ultralytics/assets`, v8.3.0). TV3 đã chạy thử Ô 1 → Ô 5 trên MacBook (CPU/MPS) với python 3.13.7, ultralytics 8.4.222, sahi 0.14.1, torch 2.15.0.

**Thứ tự chạy.** Ô 1 → Ô 10b theo thứ tự (Ô 11 chỉ đóng gói; bản cục bộ chép kết quả thẳng vào repo). Tham số ở Ô 2: `SPLIT_SEED=2026`, `BASELINE_SEED=16`, `N_DEV=500`, `N_POOL=2000`, `K=50`, `CONF=0.30`, `IOU=0.50`, `SMALL_H=32`, `LOW=0.05`, `SLICE=320`, `OVERLAP=0.2`, `WEIGHTS='yolo11n.pt'`. Ô 3 chia theo tên file và in SHA-256 cách chia `8489bfd838ac442a4d247dba2e70346ae72928832dbd9b4d00da63a5e542cf60` (TV2, TV3 và Lead ra cùng chuỗi). Đổi `SLICE` thì phải chạy lại Ô 2 → 4.

**Chốt tham số trên dev (Ô 5).** Chỉ dùng nhãn 500 ảnh dev; tỷ lệ nền 65/500 (13%). Quy tắc ghi trước khi chạy Ô 5 (commit bddc3b6): precision@30 cao nhất; hòa có 320 thì giữ 320. Kết quả lần chạy chính thức: ngẫu nhiên 5/30; slice 256: 26/30; slice 320: 26/30; slice 480: 25/30. 256 và 320 hòa nên giữ `SLICE=320`. Lần chạy thử của TV3 trên Mac ra cùng kết luận (26/30, 26/30, 26/30); số ảnh có SAHI-diff > 0 lệch 1 ảnh mỗi cỡ (57/46/21 trên Mac so với 58/47/20 trên GPU), do khác phần cứng.

**Khóa danh sách (Ô 6).** Chạy trên 2.000 ảnh pool với `SLICE=320` hết khoảng 3 phút 50 giây (Ô 5: khoảng 2 phút 15 giây). SHA-256 `evidence/locked_lists.txt`: `08c5c2c309e91fa75955683beaceb748858fcfc8eeadd6d459f37348dca95956`, thời điểm 2026-11-30T17:48:11 (+07:00). Commit khóa bad77bb (17:48:12) được push lên origin trước khi Ô 7 mở nhãn pool (17:48:16); `.gitattributes` giữ nguyên byte của tệp để SHA-256 không đổi khi checkout.

**Bước chạy lại khi demo.**
1. Kiểm khóa: `shasum -a 256 evidence/locked_lists.txt` (Windows: `certutil -hashfile evidence\locked_lists.txt SHA256`) ra đúng chuỗi `08c5c2c3…95956` ở trên.
2. Chạy Ô 2, Ô 3, rồi `random.Random(16).sample(pool, 50)`: ra đúng 50 dòng baseline trong `evidence/locked_lists.txt` (5 ảnh đầu: `000000216296.jpg`, `000000279541.jpg`, `000000287545.jpg`, `000000168330.jpg`, `000000247917.jpg`). Bước này không cần GPU.
3. `python tools/check_manifest.py --images <thư mục val2017>`: in baseline 7/50, proposed 48/50 và `KẾT QUẢ: ĐẠT`.
4. Chạy lại Ô 1 → Ô 6 trên cùng máy và cùng phiên bản thư viện sẽ cho cùng danh sách, vì mọi bước đều cố định seed hoặc tất định. Trên phần cứng khác, danh sách baseline vẫn trùng, nhưng điểm của detector có thể lệch nhẹ (như Ô 5 trên Mac so với GPU), nên vài ảnh proposed có thể khác và SHA-256 khác.

### Đối chứng và kết quả

**Điều kiện so sánh.** Hai cách chọn cùng lấy K = 50 ảnh từ cùng pool 2.000 ảnh, xác minh bằng cùng một hàm `has_target_failure` (người nhỏ cao < 32 px, iscrowd=0, không có khung YOLO11n chạy cả ảnh với conf ≥ 0,30 khớp IoU ≥ 0,50). Đơn vị đếm là ảnh: ảnh có lỗi khi có ≥ 1 người nhỏ bị bỏ sót.

- Baseline: lấy mẫu ngẫu nhiên, `random.Random(16).sample(pool, 50)`.
- Proposed: SAHI-diff (ô 320 px, chốt trên dev) + số khung người nhỏ độ tin cậy 0,05–0,30, lấy top 50. Không dùng nhãn.

| Cách | Ảnh có lỗi / K | Tỷ lệ | Khoảng tin cậy 95% (Wilson) |
| --- | --- | --- | --- |
| Baseline: ngẫu nhiên (seed 16) | 7 / 50 | 14,0 % | 7,0–26,2 % |
| Proposed: SAHI-diff (ô 320 px) | 48 / 50 | 96,0 % | 86,5–98,9 % |
| Tỷ lệ nền toàn pool (tham khảo) | 250 / 2000 | 12,5 % | |

- Chênh lệch: **+82,0 điểm phần trăm** (48/50 so với 7/50). Hai khoảng tin cậy không chồng nhau.
- Baseline 14,0 % gần tỷ lệ nền 12,5 %, đúng như kỳ vọng với mẫu ngẫu nhiên.
- Số ảnh trùng giữa hai danh sách: 1.
- Trong pool có 195 ảnh có SAHI-diff > 0, nhiều hơn K = 50, nên cả 50 ảnh proposed đều được chọn theo tiêu chí ①, không phải lấp theo tên file.

**Bằng chứng.**

- `evidence/locked_lists.txt`: hai danh sách khóa trước khi mở nhãn pool. SHA-256 `08c5c2c309e91fa75955683beaceb748858fcfc8eeadd6d459f37348dca95956`, thời điểm 2026-11-30T17:48:11, commit khóa `bad77bb` ("Lock selection lists before opening pool labels"). Commit kết quả `e8f1df4` có sau commit khóa.
- `evidence/selected.csv`: 100 dòng (50 baseline, 50 proposed) kèm `verified`.
- `evidence/fig_*.jpg`: ảnh minh họa (xem mục dưới); nguồn và giấy phép trong `evidence/fig_credits.md`.
- Output Ô 6, Ô 7 trong `day16_A_local_run.ipynb`: SHA-256 và dòng tỷ lệ in ra trùng với bảng trên.

**TV4 kiểm lại độc lập (e2).**

- `python tools/check_manifest.py`: ĐẠT.
- Thứ tự và rank trong `selected.csv` khớp từng dòng với `locked_lists.txt`.
- 50 ảnh baseline đúng bằng `random.Random(16).sample(pool, 50)`.
- Không có ảnh dev nào trong hai danh sách.
- `verified` viết thường.

### Phân tích lỗi và bước tiếp theo

**Kiểm tay 10 ảnh pool (e3).**

- Chọn 5 ảnh `verified=true` (3 proposed đầu, 2 baseline đầu) và 5 ảnh `verified=false` (2 ca sai duy nhất của proposed, 3 baseline đầu).
- TV4 chạy lại YOLO11n trên CPU và vẽ khung để xem bằng mắt.
- 10/10 ảnh cho cùng `verified` như `selected.csv`.

| sample_id | Cách, hạng | verified | Mắt người thấy | Khớp? |
| --- | --- | --- | --- | --- |
| [coco-254814](http://images.cocodataset.org/val2017/000000254814.jpg) | proposed 1 | true | Ngã tư đông xe máy; 6 người nhỏ có nhãn (20–30 px), mô hình bỏ sót cả 6 | Có |
| [coco-509014](http://images.cocodataset.org/val2017/000000509014.jpg) | proposed 2 | true | Bãi trượt tuyết; 3 người ở xa (8–30 px) bị bỏ sót | Có |
| [coco-39405](http://images.cocodataset.org/val2017/000000039405.jpg) | proposed 3 | true | Khán giả trên khán đài tennis; 9/9 người nhỏ có nhãn bị bỏ sót | Có |
| [coco-133819](http://images.cocodataset.org/val2017/000000133819.jpg) | baseline 16 | true | Hành khách sau kính xe buýt và người đi bộ bị che một phần; 6 người bỏ sót | Có |
| [coco-5586](http://images.cocodataset.org/val2017/000000005586.jpg) | baseline 17 | true | Khán giả tennis (6–20 px); 9/9 người nhỏ bị bỏ sót | Có |
| [coco-151480](http://images.cocodataset.org/val2017/000000151480.jpg) | proposed 29 | false | Sân bóng chày; không có người < 32 px trong nhãn | Có |
| [coco-301135](http://images.cocodataset.org/val2017/000000301135.jpg) | proposed 34 | false | Phố Paris; 1 người nhỏ có nhãn và đã được phát hiện | Có |
| [coco-216296](http://images.cocodataset.org/val2017/000000216296.jpg) | baseline 1 | false | Sân tennis, 3 người lớn, đều được phát hiện | Có |
| [coco-279541](http://images.cocodataset.org/val2017/000000279541.jpg) | baseline 2 | false | Quầy pizza, 1 người bị cắt khung, đã được phát hiện | Có |
| [coco-287545](http://images.cocodataset.org/val2017/000000287545.jpg) | baseline 3 | false | Hươu cao cổ, không có người | Có |

Kết quả: 10/10 ảnh mắt người và script khớp. Trên 5 ảnh dev ở bước c4 (`tv4/TV4_ban_giao.md`), 4/5 là bỏ sót thật; ca còn lại là khung lệch có IoU 0,36.

**Ảnh minh họa.** Xanh lá = người nhỏ theo nhãn gốc, đỏ = detector cả ảnh (conf ≥ 0,30), vàng = người SAHI thấy thêm.

- Ca đúng `evidence/fig_dung_coco-364884.jpg`:
  - Khán giả hai bên lòng máng trượt tuyết, chỉ cao vài chục pixel.
  - Cả ảnh chỉ báo 1 người. SAHI (ô 320 px) thấy thêm nhiều khung vàng trùng với khung xanh của nhãn.
- Ca đúng `evidence/fig_dung_coco-570756.jpg`:
  - Người đứng xa trên bãi biển, cao dưới 20 px, nằm dưới các con diều. Mô hình chỉ báo 4 người ở gần.
  - Lưu ý: ảnh này có một nhãn person lỗi rộng 375 × 20 px bao cả nhóm người (iscrowd=0), nên cũng bị tính là "người nhỏ".
  - Bỏ nhãn này đi, ảnh vẫn có lỗi vì còn nhiều người nhỏ có nhãn khác bị bỏ sót.
- Ca sai `evidence/fig_sai_coco-151480.jpg`:
  - Khung vàng là khán giả thật đứng sau rào sân bóng chày, nhưng COCO không gán nhãn họ.
  - Mọi người có nhãn đều cao ≥ 32 px, nên ảnh bị tính là không có lỗi.
  - SAHI không nhìn nhầm. Nguyên nhân là **nhãn thiếu**.
- Ca sai `evidence/fig_sai_coco-301135.jpg`:
  - Khung vàng là người đi bộ và người ngồi trong ô tô ở cuối phố (xem phóng to). Đây là người thật nhưng không có nhãn.
  - Người nhỏ duy nhất có nhãn đã được bản cả ảnh phát hiện.
  - Nguyên nhân cũng là nhãn thiếu.

Như vậy cả 2/50 ca sai của proposed đều do nhãn COCO thiếu người nhỏ, không phải SAHI thấy nhầm vật thể khác. Điều này không làm tăng con số 48/50: nhóm vẫn báo đúng theo quy tắc xác minh đã khóa.

**Giới hạn.**

- Chỉ một mô hình (YOLO11n, imgsz 640) và một kích thước ô SAHI (320 px).
- IoU 0,50 khắt khe với khung chỉ vài pixel. Ảnh dev 45596: mô hình có thấy người nhưng khung lệch (IoU 0,36) vẫn bị tính là bỏ sót.
- Nhãn COCO không đầy đủ:
  - Thiếu người nhỏ trong đám đông (2 ca sai ở trên).
  - Có nhãn lỗi (khung 375 × 20 px ở ảnh 570756, khung 3,9 px ở ảnh dev 19109).
  - Vì vậy kết quả đo theo nhãn, không hẳn theo thực tế.
- K = 50 nhỏ, khoảng tin cậy rộng: baseline 7–26 %, proposed 87–99 %. Chênh lệch lớn nên kết luận "proposed tốt hơn ngẫu nhiên" vẫn đứng, nhưng con số +82 điểm chưa chính xác đến từng điểm.
- Nhiều ảnh proposed là cảnh đám đông (khán đài, đường phố). Phương pháp có thể thiên về loại cảnh này hơn là người nhỏ đứng riêng lẻ.
- TV4 kiểm lại trên CPU; runtime chính của Lead chạy trên máy khác. Trên 10 ảnh đã kiểm, kết quả trùng nhau.

**Bước tiếp theo.**

- Thử IoU 0,3 hoặc tiêu chí "tâm khung nằm trong khung nhãn" để tách ca khung lệch khỏi ca bỏ sót thật.
- Thử nhiều kích thước ô cùng lúc, và `imgsz=1280` cho bản cả ảnh.
- Kiểm tay thêm ảnh đám đông để ước lượng tỷ lệ nhãn thiếu.
- Dùng các ảnh tìm được để fine-tune YOLO11n rồi đo lại trên một pool mới (seed khác).

### Demo và đóng góp

**Đóng góp.** Tên theo tài khoản commit; chi tiết xem `git log`.

| Thành viên | Vai trò | Đóng góp chính | Minh chứng |
| --- | --- | --- | --- |
| kudo2382k4 | Lead | Thiết kế protocol; notebook chung `day16_A.ipynb`; mục Vấn đề và nghiên cứu; ghép các ô của TV2; sửa 2 lỗi trong notebook (`SLICE` bị cố định khi khai báo hàm; hết bộ nhớ GPU khi truyền cả danh sách ảnh); chạy bản chính thức trên GPU bằng `tools/run_local.py` với quy tắc chọn `SLICE` ghi trước; khóa danh sách; đối chiếu tác giả ảnh trên Flickr; rà và merge các nhánh; nộp bài | commit `a3465e5`, `bddc3b6`, `5519205`, `bad77bb` (khóa), `e8f1df4` (kết quả); `evidence/fig_credits.md` |
| Nguyen Dinh Phu | TV2 · Dữ liệu và quyền | Bảng giấy phép COCO val2017; mục Dữ liệu và quyền sử dụng; soạn và thử Ô 1, 3, 8, 10b; SHA-256 cách chia để đối chiếu; script `tools/check_manifest.py` | `docs/TV2_ban_giao.md`, `tools/` |
| LeVinhKhai | TV3 · Phương pháp | Thử YOLO11n + SAHI trên dev (Mac) và chốt `SLICE = 320` độc lập; mục Cài đặt và chạy lại; tự kiểm 8 điểm sau khi khóa; kịch bản demo | `tv3/TV3_ket_qua.md`, `tv3/tv3_method.ipynb` |
| 11thanh2233 | TV4 · Đánh giá | Kiểm logic xác minh trên 5 ảnh dev; mục Đối chứng và kết quả (kèm khoảng tin cậy Wilson); kiểm tay 10 ảnh pool; mục Phân tích lỗi | `tv4/TV4_ban_giao.md` |

**Bước đã demo** (chạy thử trên máy Lead ngày 2026-11-30, chạy lại được trước người chấm):

1. Kiểm khóa: `sha256sum evidence/locked_lists.txt` (Windows: `certutil -hashfile evidence\locked_lists.txt SHA256`) ra `08c5c2c309e91fa75955683beaceb748858fcfc8eeadd6d459f37348dca95956`, trùng output Ô 6 và `submission.json`. Commit khóa `bad77bb` (17:48:12) có trước commit kết quả `e8f1df4`; quy tắc chọn `SLICE` (commit `bddc3b6`) có trước cả hai.
2. Tái tạo baseline chỉ từ tên file: xáo 5.000 tên file theo seed 2026, lấy `random.Random(16).sample(pool, 50)` → trùng đúng 50 dòng baseline trong `evidence/locked_lists.txt` (3 ảnh đầu `000000216296.jpg`, `000000279541.jpg`, `000000287545.jpg`). Không cần GPU, không đọc nhãn.
3. `python tools/check_manifest.py --images <thư mục val2017>` → `manifest: 99 dòng`, `baseline: 7/50`, `proposed: 48/50`, `KẾT QUẢ: ĐẠT` (kể cả checksum ảnh gốc).
4. Mở `evidence/fig_dung_coco-364884.jpg`: bản cả ảnh chỉ báo 1 người (khung đỏ) trong khi khán đài có nhiều người nhỏ có nhãn (khung xanh lá); SAHI thấy thêm nhiều người (khung vàng). Kịch bản nói 1 phút: `tv3/TV3_ket_qua.md`.

**Giải thích một ca sai** (`evidence/fig_sai_coco-301135.jpg`, proposed hạng 34, `verified=false`): ảnh được xếp cao vì SAHI thấy một số người nhỏ ở cuối phố mà bản cả ảnh không báo (khung vàng). Phóng to thì đó là người thật, ví dụ một người đứng ở cửa hàng và hai người sau chiếc ô tô. Nhưng COCO không gán nhãn họ, còn người nhỏ duy nhất có nhãn trong ảnh đã được bản cả ảnh phát hiện, nên theo quy tắc xác minh đã khóa ảnh bị tính là không có lỗi. Phương pháp không thấy nhầm; nguyên nhân là nhãn thiếu. Nhóm vẫn báo 48/50 theo đúng quy tắc, và ghi giới hạn này ở mục Phân tích lỗi.

**Phần làm thêm.**

- Quy tắc chọn tham số được commit trước khi chạy Ô 5, và commit khóa được push trước khi mở nhãn pool (script dừng nếu push lỗi): `tools/run_local.py`.
- Ba thành viên tính lại độc lập SHA-256 cách chia dev/pool và ra cùng chuỗi `8489bfd8…cf60`; TV3 chốt `SLICE` độc lập trên phần cứng khác và ra cùng kết luận.
- Khoảng tin cậy 95% cho hai tỷ lệ và kiểm tay 10 ảnh pool (10/10 khớp): mục Đối chứng và kết quả, Phân tích lỗi.
- Nguồn và giấy phép từng ảnh minh họa được đối chiếu trên Flickr: `evidence/fig_credits.md`.
