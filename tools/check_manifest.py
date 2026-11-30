"""Rà data_manifest.csv và evidence/selected.csv trước khi nộp (TV2).

Chạy từ thư mục gốc repo:
    python tools/check_manifest.py
    python tools/check_manifest.py --k 50 --images /content/coco/val2017   # kiểm thêm checksum

Chỉ đọc tệp, không sửa gì. Thoát với mã 1 nếu có lỗi.
"""
import argparse
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

MANIFEST_COLS = ['sample_id', 'source_name', 'source_url', 'source_version', 'source_item_id',
                 'access_date', 'license_ref', 'rights_status', 'approved_use', 'rights_checked_on',
                 'rights_checked_by', 'share_allowed', 'transformations', 'checksum', 'role', 'group_id']
SELECTED_COLS = ['method', 'rank', 'sample_id', 'verified', 'reference']
DATE = re.compile(r'^\d{4}-\d{2}-\d{2}$')


def read_csv(path):
    raw = path.read_bytes()
    if raw.startswith(b'\xef\xbb\xbf'):
        return None, None, 'có BOM UTF-8 (thường do Excel lưu) — lưu lại bằng VS Code, UTF-8 không BOM'
    try:
        text = raw.decode('utf-8')
    except UnicodeDecodeError:
        return None, None, 'không phải UTF-8'
    rows = list(csv.reader(text.splitlines()))
    return rows[0] if rows else [], rows[1:], None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default='.', help='thư mục gốc repo')
    ap.add_argument('--k', type=int, default=None, help='K đã khai báo (mặc định đọc submission.json)')
    ap.add_argument('--images', default=None, help='thư mục ảnh gốc để kiểm checksum (tùy chọn)')
    args = ap.parse_args()
    root = Path(args.root)
    errors, warns = [], []

    k = args.k
    sub_path = root / 'submission.json'
    if k is None and sub_path.exists():
        k = json.loads(sub_path.read_text(encoding='utf-8')).get('protocol', {}).get('k')

    # --- manifest ---
    header, rows, err = read_csv(root / 'data_manifest.csv')
    if err:
        errors.append(f'data_manifest.csv {err}')
        rows = []
    elif header != MANIFEST_COLS:
        errors.append(f'data_manifest.csv sai tiêu đề cột: {header}')
    manifest = {}
    for i, r in enumerate(rows, 2):
        if len(r) != len(MANIFEST_COLS):
            errors.append(f'manifest dòng {i}: có {len(r)} cột, cần {len(MANIFEST_COLS)}')
            continue
        d = dict(zip(MANIFEST_COLS, r))
        sid = d['sample_id']
        if sid in manifest:
            errors.append(f'manifest dòng {i}: trùng sample_id {sid}')
        manifest[sid] = d
        if d['rights_status'] not in ('allowed', 'review', 'blocked'):
            errors.append(f'{sid}: rights_status = {d["rights_status"]!r}')
        if d['share_allowed'] not in ('yes', 'no', 'review'):
            errors.append(f'{sid}: share_allowed = {d["share_allowed"]!r}')
        if d['role'] not in ('train', 'dev', 'pool', 'test', 'excluded'):
            errors.append(f'{sid}: role = {d["role"]!r}')
        if d['rights_status'] != 'allowed' and d['role'] != 'excluded':
            errors.append(f'{sid}: quyền chưa rõ ({d["rights_status"]}) nhưng role không phải excluded')
        for col in ('access_date', 'rights_checked_on'):
            if not DATE.match(d[col]):
                errors.append(f'{sid}: {col} = {d[col]!r}, cần YYYY-MM-DD')
        for col in ('source_name', 'source_url', 'source_item_id', 'license_ref', 'approved_use',
                    'rights_checked_by', 'group_id'):
            if not d[col].strip():
                errors.append(f'{sid}: thiếu {col}')
        if d['rights_checked_by'] in ('Ten-thanh-vien', 'Nguoi-kiem-demo'):
            errors.append(f'{sid}: rights_checked_by vẫn là giá trị mẫu {d["rights_checked_by"]!r}')
        if d['checksum'] and not re.match(r'^sha256:[0-9a-f]{64}$', d['checksum']):
            errors.append(f'{sid}: checksum sai định dạng')
        if args.images and d['checksum']:
            p = Path(args.images) / d['source_item_id']
            if not p.exists():
                warns.append(f'{sid}: không thấy ảnh {p} để kiểm checksum')
            elif 'sha256:' + hashlib.sha256(p.read_bytes()).hexdigest() != d['checksum']:
                errors.append(f'{sid}: checksum không khớp ảnh gốc')

    # --- selected ---
    header, srows, err = read_csv(root / 'evidence' / 'selected.csv')
    if err:
        errors.append(f'evidence/selected.csv {err}')
        srows = []
    elif header != SELECTED_COLS:
        errors.append(f'selected.csv sai tiêu đề cột: {header}')
    per_method = {}
    verified_of = {}
    for i, r in enumerate(srows, 2):
        if len(r) != len(SELECTED_COLS):
            errors.append(f'selected dòng {i}: có {len(r)} cột')
            continue
        d = dict(zip(SELECTED_COLS, r))
        if d['method'] not in ('baseline', 'proposed'):
            errors.append(f'selected dòng {i}: method = {d["method"]!r}')
        if d['verified'] not in ('true', 'false'):
            errors.append(f'selected dòng {i}: verified = {d["verified"]!r} (cần true/false viết thường)')
        per_method.setdefault(d['method'], []).append((int(d['rank']), d['sample_id']))
        if d['sample_id'] not in manifest:
            errors.append(f'selected dòng {i}: {d["sample_id"]} không có trong data_manifest.csv')
        elif manifest[d['sample_id']]['role'] != 'pool':
            errors.append(f'selected dòng {i}: {d["sample_id"]} có role={manifest[d["sample_id"]]["role"]}, phải là pool')
        prev = verified_of.setdefault(d['sample_id'], d['verified'])
        if prev != d['verified']:
            errors.append(f'{d["sample_id"]}: verified khác nhau giữa hai danh sách')
    for m, lst in per_method.items():
        ranks = sorted(r for r, _ in lst)
        n = k if k else len(lst)
        if ranks != list(range(1, n + 1)):
            errors.append(f'{m}: rank phải là 1..{n}, đang có {len(ranks)} dòng')
        ids = [s for _, s in lst]
        if len(ids) != len(set(ids)):
            errors.append(f'{m}: có ảnh bị chọn hai lần')
    if srows and set(per_method) != {'baseline', 'proposed'}:
        errors.append(f'selected.csv cần đủ baseline và proposed, đang có {sorted(per_method)}')
    extra = set(manifest) - set(verified_of)
    if srows and extra:
        warns.append(f'{len(extra)} dòng manifest không xuất hiện trong selected.csv (được phép nếu là dev/minh họa)')

    # --- tóm tắt ---
    share = {}
    for d in manifest.values():
        share[d['share_allowed']] = share.get(d['share_allowed'], 0) + 1
    print(f'manifest: {len(manifest)} dòng | share_allowed: {share}')
    for m, lst in sorted(per_method.items()):
        hit = sum(verified_of[s] == 'true' for _, s in lst)
        print(f'{m}: {hit}/{len(lst)} ảnh verified=true')
    for w in warns:
        print('CẢNH BÁO:', w)
    for e in errors:
        print('LỖI:', e)
    print('KẾT QUẢ:', 'ĐẠT' if not errors else f'{len(errors)} lỗi')
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
