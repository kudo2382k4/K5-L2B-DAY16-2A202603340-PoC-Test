"""Chạy day16_A.ipynb trên máy cục bộ của Lead (thay cho Colab), đúng thứ tự và đúng luật khóa.

    .venv/Scripts/python tools/run_local.py <thư_mục_coco> <thư_mục_kết_quả>

<thư_mục_coco> chứa val2017/ và annotations/instances_val2017.json (đã tải sẵn).
Script:
  1. Chép notebook, đổi '/content/coco' và '/content/A' sang đường dẫn cục bộ.
     Ô 1 (lệnh shell Colab) được thay bằng ô kiểm dữ liệu cục bộ; Ô 11 (zip + tải về Colab) bỏ qua.
  2. Chạy Ô 1 → 5 trong MỘT kernel.
  3. Chọn SLICE theo quy tắc ghi sẵn dưới đây (commit trước khi chạy). Nếu khác 320: sửa Ô 2,
     chạy lại Ô 2 → 3 → 4.
  4. Chạy Ô 6, chép evidence/locked_lists.txt vào repo, commit, push và kiểm commit đã có trên origin.
     Push thất bại thì DỪNG, không chạy Ô 7.
  5. Chạy Ô 7 → 10b, lưu notebook đã chạy (day16_A_local_run.ipynb) và chép kết quả vào repo.

QUY TẮC CHỌN SLICE (chốt trước khi chạy Ô 5):
  - Chọn kích thước ô có precision@30 cao nhất trên dev.
  - Hòa mà có 320 trong nhóm hòa: giữ 320 (giá trị mặc định đã ghi trong protocol).
  - Hòa mà không có 320: chọn kích thước nhỏ nhất trong nhóm hòa.
"""
import hashlib
import re
import shutil
import subprocess
import sys
from pathlib import Path

import nbformat
from nbclient import NotebookClient

REPO = Path(__file__).resolve().parent.parent
DATA = Path(sys.argv[1]).resolve()
WORK = Path(sys.argv[2]).resolve()
RUN_NB = REPO / 'day16_A_local_run.ipynb'

LOCAL_O1 = f'''# Ô 1 (bản cục bộ) · Dữ liệu đã tải sẵn vào {DATA.as_posix()} bằng curl từ cocodataset.org
from pathlib import Path
n_img = len(list(Path('{DATA.as_posix()}/val2017').glob('*.jpg')))
assert n_img == 5000, f'val2017 phải có 5000 ảnh, đang có {{n_img}}'
assert Path('{DATA.as_posix()}/annotations/instances_val2017.json').exists()
print('COCO val2017: đủ 5000 ảnh và tệp nhãn')
import ultralytics, sahi, torch, sys, platform
print('python', sys.version.split()[0], '| ultralytics', ultralytics.__version__,
      '| sahi', sahi.__version__, '| torch', torch.__version__, '| GPU', torch.cuda.is_available())
print('máy:', platform.platform(), '|', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU')
'''


def log(*a):
    print('[run_local]', *a, flush=True)


def git(*args, check=True):
    r = subprocess.run(['git', *args], cwd=REPO, capture_output=True, text=True, encoding='utf-8')
    if check and r.returncode != 0:
        raise SystemExit(f'git {" ".join(args)} lỗi:\n{r.stdout}\n{r.stderr}')
    return r.stdout.strip()


def text_of(cell):
    out = []
    for o in cell.get('outputs', []):
        if o.get('output_type') == 'stream':
            out.append(o.get('text', ''))
        elif 'data' in o and 'text/plain' in o['data']:
            out.append(o['data']['text/plain'])
    return ''.join(out)


def main():
    nb = nbformat.read(REPO / 'day16_A.ipynb', as_version=4)
    # Chỉ mục ô code theo tên "Ô n" (ô code ngay sau markdown "## Ô n ·").
    idx = {}
    for i, c in enumerate(nb.cells[:-1]):
        m = re.match(r'## (Ô \d+b?) ·', ''.join(c.source)) if c.cell_type == 'markdown' else None
        if m and nb.cells[i + 1].cell_type == 'code':
            idx[m.group(1)] = i + 1
    for name in ['Ô 1', 'Ô 2', 'Ô 3', 'Ô 4', 'Ô 5', 'Ô 6', 'Ô 7', 'Ô 8', 'Ô 9', 'Ô 10', 'Ô 10b', 'Ô 11']:
        assert name in idx, f'notebook thiếu {name}'

    for c in nb.cells:
        if c.cell_type == 'code':
            c.source = c.source.replace('/content/coco', DATA.as_posix()).replace('/content/A', WORK.as_posix())
    nb.cells[idx['Ô 1']].source = LOCAL_O1
    nb.cells[idx['Ô 11']] = nbformat.v4.new_markdown_cell(
        '*(Ô 11 không chạy trên máy cục bộ: kết quả được `tools/run_local.py` chép thẳng vào repo.)*')
    nb.cells.insert(0, nbformat.v4.new_markdown_cell(
        '**Bản chạy chính thức của Lead trên máy cục bộ (GPU), thay cho Colab.** '
        f'Đường dẫn `/content/coco` → `{DATA.as_posix()}`, `/content/A` → `{WORK.as_posix()}`. '
        'Chạy bằng `tools/run_local.py`; mã các ô giữ nguyên như `day16_A.ipynb`.'))
    idx = {k: v + 1 for k, v in idx.items()}

    WORK.mkdir(parents=True, exist_ok=True)
    client = NotebookClient(nb, timeout=None, kernel_name='python3',
                            resources={'metadata': {'path': str(WORK)}})

    def run(*names):
        for n in names:
            log('chạy', n)
            try:
                client.execute_cell(nb.cells[idx[n]], idx[n])
            finally:
                nbformat.write(nb, RUN_NB)   # giữ output kể cả khi ô lỗi
            t = text_of(nb.cells[idx[n]]).strip()
            if t:
                print(t, flush=True)

    with client.setup_kernel():
        run('Ô 1', 'Ô 2', 'Ô 3', 'Ô 4', 'Ô 5')

        # --- Chọn SLICE theo quy tắc ghi sẵn ---
        res = {int(s): int(h) for s, h, _ in
               re.findall(r'slice=(\d+): precision@\d+ = (\d+)/(\d+)', text_of(nb.cells[idx['Ô 5']]))}
        assert set(res) == {256, 320, 480}, f'không đọc được kết quả Ô 5: {res}'
        top = max(res.values())
        tied = sorted(s for s, h in res.items() if h == top)
        slice_ = 320 if 320 in tied else tied[0]
        log('kết quả dev:', res, '-> chọn SLICE =', slice_)
        if slice_ != 320:
            src = nb.cells[idx['Ô 2']].source
            src, n = re.subn(r'SLICE, OVERLAP = \d+, 0\.2', f'SLICE, OVERLAP = {slice_}, 0.2', src)
            assert n == 1
            nb.cells[idx['Ô 2']].source = src
            log('SLICE khác 320: chạy lại Ô 2 → 3 → 4')
            run('Ô 2', 'Ô 3', 'Ô 4')

        run('Ô 6')

        # --- Khóa: commit + push locked_lists.txt TRƯỚC khi mở nhãn pool ---
        lock_src = WORK / 'evidence' / 'locked_lists.txt'
        (REPO / 'evidence').mkdir(exist_ok=True)
        git('pull', '--ff-only', 'origin', 'main')
        sha = re.search(r'SHA-256 danh sách đã khóa: ([0-9a-f]{64})', text_of(nb.cells[idx['Ô 6']])).group(1)
        # Windows ghi CRLF; bản trong repo ghi LF để sha256 của tệp trùng đúng LOCK_HASH.
        lock_text = lock_src.read_text(encoding='utf-8')
        assert hashlib.sha256(lock_text.encode()).hexdigest() == sha
        (REPO / 'evidence' / 'locked_lists.txt').write_bytes(lock_text.encode())
        git('add', 'evidence/locked_lists.txt')
        git('commit', '-m', 'Lock selection lists before opening pool labels\n\n'
            f'SLICE = {slice_} (chốt trên dev), SHA-256 {sha}\n\n'
            'Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>', '--', 'evidence/locked_lists.txt')
        git('push', 'origin', 'main')
        head = git('rev-parse', 'HEAD')
        remote = git('ls-remote', 'origin', 'refs/heads/main').split()[0]
        if remote != head:
            raise SystemExit(f'commit khóa {head} chưa có trên origin ({remote}): DỪNG, không chạy Ô 7')
        log('ĐÃ KHÓA: commit', head, '| SHA-256', sha)

        run('Ô 7', 'Ô 8', 'Ô 9', 'Ô 10', 'Ô 10b')

    # --- Chép kết quả vào repo ---
    for name in ['submission.json', 'data_manifest.csv']:
        shutil.copy(WORK / name, REPO / name)
    for p in (WORK / 'evidence').iterdir():
        if p.name != 'locked_lists.txt':
            shutil.copy(p, REPO / 'evidence' / p.name)
    assert hashlib.sha256((REPO / 'evidence' / 'locked_lists.txt').read_bytes()).hexdigest() == sha
    log('xong; notebook đã chạy:', RUN_NB.name)


if __name__ == '__main__':
    main()
