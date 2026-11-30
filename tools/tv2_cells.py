"""Mã nguồn các ô notebook do TV2 phụ trách (Ô 1, Ô 3, Ô 8, Ô 10b).

Đây là nguồn duy nhất của các ô này:
  - `python tools/tv2_cells.py` sinh lại docs/tv2_cells.ipynb để Lead mở trên Colab và chép ô sang day16_A.ipynb.
  - tools/test_tv2_cells.py chạy thử đúng các chuỗi này trên tập nhỏ.
"""
import json
from pathlib import Path

O1 = r'''# Ô 1 · Cài thư viện và tải COCO val2017 (TV2 soạn)
# Chạy lại được sau khi Colab ngắt: phần nào đã có thì bỏ qua, không tải lại.
!pip -q install ultralytics sahi
!mkdir -p /content/coco && cd /content/coco && \
  ( [ -d val2017 ] || ( wget -q http://images.cocodataset.org/zips/val2017.zip && \
                        unzip -q val2017.zip && rm val2017.zip ) ) && \
  ( [ -f annotations/instances_val2017.json ] || \
    ( wget -q http://images.cocodataset.org/annotations/annotations_trainval2017.zip && \
      unzip -q annotations_trainval2017.zip annotations/instances_val2017.json && \
      rm annotations_trainval2017.zip ) )
from pathlib import Path
n_img = len(list(Path('/content/coco/val2017').glob('*.jpg')))
assert n_img == 5000, f'val2017 phải có 5000 ảnh, đang có {n_img}: xóa /content/coco rồi chạy lại ô này'
assert Path('/content/coco/annotations/instances_val2017.json').exists()
print('COCO val2017: đủ 5000 ảnh và tệp nhãn')
import ultralytics, sahi, torch, sys
print('python', sys.version.split()[0], '| ultralytics', ultralytics.__version__,
      '| sahi', sahi.__version__, '| torch', torch.__version__, '| GPU', torch.cuda.is_available())
'''

O3 = r'''# Ô 3 · Chia dev / pool mà chưa mở nhãn (TV2 soạn)
# Chỉ chia theo tên file. Phần nhãn bị xóa khỏi bộ nhớ; chỉ giữ thông tin ảnh (giấy phép, URL) cho manifest.
from collections import Counter
files = sorted(p.name for p in IMG_DIR.glob('*.jpg'))
assert len(files) == 5000, f'cần 5000 ảnh val2017, đang có {len(files)}'
rng = random.Random(SPLIT_SEED); rng.shuffle(files)
dev  = sorted(files[:N_DEV])
pool = sorted(files[N_DEV:N_DEV + N_POOL])
assert len(dev) == N_DEV and len(pool) == N_POOL and not set(dev) & set(pool)
print(len(files), 'ảnh |', len(dev), 'dev |', len(pool), 'pool')

meta = json.load(open(ANN))
licenses = {l['id']: l for l in meta['licenses']}
img_info = {im['file_name']: im for im in meta['images']}
del meta   # bỏ phần nhãn để không "nhìn trộm"
assert all(f in img_info for f in dev + pool), 'có ảnh không có thông tin trong instances_val2017.json'

# Dấu vân tay của cách chia: chạy lại ở bất kỳ runtime nào cũng phải ra cùng chuỗi này.
SPLIT_HASH = hashlib.sha256(('\n'.join(dev) + '|' + '\n'.join(pool)).encode()).hexdigest()
print('SHA-256 cách chia dev/pool:', SPLIT_HASH)
# Giấy phép ảnh trong pool: đọc từ thông tin ảnh, không phải nhãn.
for lid, n in sorted(Counter(img_info[f]['license'] for f in pool).items()):
    print(f'  license {lid}: {n:4d} ảnh pool | {licenses[lid]["name"]}')
'''

O8 = r'''# Ô 8 · data_manifest.csv (TV2 soạn, Lead chạy SAU Ô 7)
SHARE_OK = {4, 5, 7, 8}   # CC BY, CC BY-SA, No known copyright, US Gov: được đăng lại kèm hình vẽ khung
cols = ['sample_id','source_name','source_url','source_version','source_item_id','access_date',
        'license_ref','rights_status','approved_use','rights_checked_on','rights_checked_by',
        'share_allowed','transformations','checksum','role','group_id']
assert CHECKED_BY != 'Ten-thanh-vien', 'Sửa CHECKED_BY ở Ô 2 thành tên người kiểm quyền (TV2)'
chosen = sorted(set(baseline) | set(proposed))
assert all(f in pool for f in chosen), 'ảnh đã chọn phải thuộc pool'
with open(OUT / 'data_manifest.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(cols)
    for f in chosen:
        im = img_info[f]; lic = licenses[im['license']]
        w.writerow([sid(f), 'COCO-2017', im['coco_url'], 'val2017', f, TODAY,
                    f"{lic['name']} ({lic['url']}); annotations CC BY 4.0",
                    'allowed', 'lab-hoc-tap-phi-thuong-mai', TODAY, CHECKED_BY,
                    'yes' if im['license'] in SHARE_OK else 'review', 'none',
                    'sha256:' + hashlib.sha256((IMG_DIR / f).read_bytes()).hexdigest(),
                    'pool', 'unknown'])
n_yes = sum(img_info[f]['license'] in SHARE_OK for f in chosen)
print('Đã ghi', OUT / 'data_manifest.csv', '|', len(chosen), 'ảnh |',
      n_yes, 'share_allowed=yes |', len(chosen) - n_yes, 'review')
'''

O10B = r'''# Ô 10b · Ghi nguồn và giấy phép cho ảnh minh họa (TV2 soạn, Lead chạy SAU Ô 10)
# CC BY / CC BY-SA yêu cầu ghi nguồn và nêu rõ ảnh đã bị chỉnh sửa (ở đây: vẽ thêm khung bao).
by_sid = {sid(f): f for f in img_info}
lines = ['# Nguồn và giấy phép ảnh minh họa', '',
         'Ảnh gốc từ COCO 2017 val (cocodataset.org), thuộc tác giả trên Flickr theo giấy phép ghi bên dưới. '
         'Nhóm đã chỉnh sửa: vẽ khung xanh lá (người nhỏ theo nhãn gốc), đỏ (YOLO11n cả ảnh, conf ≥ 0,30), '
         'vàng (người SAHI thấy thêm). Nhãn COCO: CC BY 4.0.', '',
         'COCO không lưu tên tác giả. Cột "Trang ảnh" mở trang Flickr của ảnh (nếu tác giả còn để công khai); '
         'TV2 mở từng link và điền tên tác giả vào cột "Tác giả" bằng tay.', '',
         '| Tệp | Tác giả | Trang ảnh (Flickr) | Bản COCO | Giấy phép |', '| --- | --- | --- | --- | --- |']
figs = sorted((OUT / 'evidence').glob('fig_*.jpg'))
assert len(figs) >= 3, 'chạy Ô 10 trước: cần ≥ 3 ảnh minh họa'
for p in figs:
    f = by_sid[p.stem.split('_', 2)[2]]
    im = img_info[f]; lic = licenses[im['license']]
    assert im['license'] in SHARE_OK, f'{p.name}: giấy phép {lic["name"]} không cho đăng lại ảnh đã chỉnh sửa'
    photo_id = im['flickr_url'].rsplit('/', 1)[1].split('_')[0]
    lines.append(f'| `{p.name}` | (điền tay) | https://www.flickr.com/photo.gne?id={photo_id} '
                 f'| {im["coco_url"]} | [{lic["name"]}]({lic["url"]}) |')
(OUT / 'evidence' / 'fig_credits.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
print('\n'.join(lines))
print('\n-> Mở từng link "Trang ảnh", điền tên tác giả vào evidence/fig_credits.md trước khi nộp.')
'''

CELLS = [('Ô 1', O1), ('Ô 3', O3), ('Ô 8', O8), ('Ô 10b', O10B)]


def build_notebook(path):
    md = ('# Các ô do TV2 soạn · Day 16 Đề A\n\n'
          'Chép từng ô sang `day16_A.ipynb` đúng vị trí: Ô 1 đầu tiên; Ô 3 sau Ô 2; '
          'Ô 8 sau Ô 7; Ô 10b ngay sau Ô 10. Không chạy notebook này độc lập '
          '(Ô 3, 8, 10b dùng biến của Ô 2, 6, 7, 10).\n\n'
          'Đã chạy thử trên máy với N_DEV, N_POOL = 30, 60: xem `docs/TV2_ban_giao.md`.')
    nb = {'nbformat': 4, 'nbformat_minor': 5,
          'metadata': {'colab': {'provenance': []}, 'kernelspec': {'name': 'python3', 'display_name': 'Python 3'},
                       'accelerator': 'GPU'},
          'cells': [{'cell_type': 'markdown', 'metadata': {}, 'source': md, 'id': 'tv2-intro'}]}
    for i, (_, src) in enumerate(CELLS):
        nb['cells'].append({'cell_type': 'code', 'metadata': {}, 'execution_count': None, 'outputs': [],
                            'source': src.strip('\n'), 'id': f'tv2-cell-{i}'})
    Path(path).write_text(json.dumps(nb, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')


if __name__ == '__main__':
    out = Path(__file__).resolve().parent.parent / 'docs' / 'tv2_cells.ipynb'
    out.parent.mkdir(exist_ok=True)
    build_notebook(out)
    print('Đã ghi', out)
