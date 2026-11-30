"""Chạy thử Ô 3, Ô 8, Ô 10b trên tập nhỏ ngoài Colab (TV2).

    python tools/test_tv2_cells.py <thư_mục_coco_tạm> <thư_mục_kết_quả>

<thư_mục_coco_tạm> cần annotations/instances_val2017.json. Script tự tạo val2017/ gồm 5000 tệp giữ chỗ
rỗng, rồi chỉ tải ảnh thật cho các ảnh pool (để tính checksum và vẽ minh họa). Ô 6, 7, 10 của nhóm
khác được thay bằng bản giả: danh sách chọn ngẫu nhiên, verified ngẫu nhiên. Không dùng kết quả này để nộp.
"""
import json
import random
import shutil
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tv2_cells import O1, O3, O8, O10B  # noqa: E402

coco, out = Path(sys.argv[1]), Path(sys.argv[2])
shutil.rmtree(out, ignore_errors=True)

# Ô 2 của Lead, chỉ đổi đường dẫn và kích thước thử.
O2_TEST = f'''
import json, random, hashlib, csv, datetime
from pathlib import Path
ROOT    = Path(r"{coco}")
IMG_DIR = ROOT / 'val2017'
ANN     = ROOT / 'annotations' / 'instances_val2017.json'
OUT     = Path(r"{out}")
(OUT / 'evidence').mkdir(parents=True, exist_ok=True)
GROUP_ID   = '2A202603340'
CHECKED_BY = 'TV2-test'
TODAY      = datetime.date.today().isoformat()
SPLIT_SEED    = 2026
BASELINE_SEED = 16
N_DEV, N_POOL = 30, 60
K             = 10
CONF, IOU     = 0.30, 0.50
SMALL_H       = 32
'''

# Tệp giữ chỗ cho đủ 5000 tên ảnh (Ô 3 chỉ cần tên file).
img_dir = coco / 'val2017'
img_dir.mkdir(exist_ok=True)
names = [im['file_name'] for im in json.load(open(coco / 'annotations' / 'instances_val2017.json'))['images']]
for n in names:
    (img_dir / n).touch(exist_ok=True)

def split_shell(src):
    """Tách lệnh `!` (kể cả các dòng nối bằng dấu \\ ở cuối) khỏi phần Python của một ô Colab."""
    sh, py, cont = [], [], False
    for line in src.splitlines():
        if line.startswith('!') or cont:
            sh.append(line[1:] if line.startswith('!') else line)
            cont = line.rstrip().endswith(chr(92))
        else:
            py.append(line)
    return '\n'.join(sh), '\n'.join(py)


g = {}
print('=== Ô 1: kiểm cú pháp shell, chạy phần Python ===')
sh1, src1 = split_shell(O1)
sh_file = out.parent / 'o1_check.sh'
sh_file.write_text(sh1.split('\n', 1)[1] + '\n')        # bỏ dòng pip install
import os, shutil as _sh, subprocess  # noqa: E401,E402
BASH = os.environ.get('BASH_EXE') or _sh.which('bash')   # Windows: đặt BASH_EXE tới bash của Git, tránh bash.exe của WSL
r = subprocess.run([BASH, '-n', str(sh_file)], capture_output=True, text=True)
print('  cú pháp shell:', 'OK' if r.returncode == 0 else (r.stderr or r.stdout or f'mã lỗi {r.returncode}'))
r = subprocess.run([BASH, '-c', sh1.split('\n', 1)[1].replace('/content/coco', coco.as_posix())],
                   capture_output=True, text=True)
print('  chạy lại khi dữ liệu đã có (phải bỏ qua tải):', 'OK' if r.returncode == 0 else (r.stderr or r.stdout or f'mã lỗi {r.returncode}'))
src1 = src1.replace('/content/coco', coco.as_posix())
try:
    exec(src1, {})
except ModuleNotFoundError as e:
    print('  (bỏ qua dòng in phiên bản trên máy này:', e, ')')

print('=== Ô 2 (bản thử) + Ô 3 ===')
exec(O2_TEST, g)
exec(O3, g)

# Tải ảnh thật cho pool (để Ô 8 tính checksum đúng ảnh và Ô 10 vẽ được).
for f in g['pool']:
    p = img_dir / f
    if p.stat().st_size == 0:
        urllib.request.urlretrieve(g['img_info'][f]['coco_url'], p)

print('=== Ô 6, 7 giả lập ===')
exec('''
baseline = random.Random(BASELINE_SEED).sample(pool, K)
proposed = sorted(pool)[:K]                       # giả: thay cho xếp hạng SAHI
lock_rows = [('baseline', r, f) for r, f in enumerate(baseline, 1)] + \\
            [('proposed', r, f) for r, f in enumerate(proposed, 1)]
def sid(f): return f'coco-{img_info[f]["id"]}'
verified = {f: random.Random(f).random() < 0.4 for f in set(baseline) | set(proposed)}   # giả
with open(OUT / 'evidence' / 'selected.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['method', 'rank', 'sample_id', 'verified', 'reference'])
    for m, r, f in lock_rows:
        w.writerow([m, r, sid(f), str(verified[f]).lower(), 'README.md#doi-chung-va-ket-qua'])
print('baseline', baseline[:3], '... | proposed', proposed[:3], '...')
''', g)

print('=== Ô 8 ===')
exec(O8, g)

print('=== Ô 10 giả lập (chép ảnh có quyền chia sẻ) + Ô 10b ===')
exec('''
shareable = [f for f in proposed + baseline if img_info[f]['license'] in SHARE_OK]
for tag, f in zip(['dung', 'dung', 'sai'], dict.fromkeys(shareable)):
    shutil.copy(IMG_DIR / f, OUT / 'evidence' / f'fig_{tag}_{sid(f)}.jpg')
''', {**g, 'shutil': shutil})
exec(O10B, g)
