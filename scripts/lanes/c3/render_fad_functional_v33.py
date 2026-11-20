"""Format already computed remote functional estimates without arithmetic."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

from render_summary_v33 import number, interval


def main(job):
    folder = Path('outputs/lanes/c3/jobs') / job
    manifest = json.loads((folder / 'manifest.json').read_text())
    path = folder / 'collected' / manifest['result_path']
    result = json.loads(path.read_text())
    proof = json.loads((Path('outputs/lanes/c3/provenance') / (job + '_verified.json')).read_text())
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    assert proof['status'] == 'VERIFIED_BOUND_FAD_FUNCTIONAL' and proof['result_sha256'] == digest
    csv_path = Path('outputs/lanes/c3/summaries') / (job + '.csv')
    with csv_path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(result['tables'][0]))
        writer.writeheader()
        for row in result['tables']:
            writer.writerow({k: json.dumps(v) if isinstance(v, (list, dict)) else v for k, v in row.items()})
    lines = ['# FAD whole-functional trên bốn nguồn DEV_FIT', '',
             'Đã tính FAD trên embeddings X/S/Cv_FLOAT có sẵn và bootstrap lại toàn phân phối theo nguồn; '
             'kết quả chỉ thăm dò trên n = 4, chưa có FAD IAD, kiểm định NI hay kết luận cổng.', '',
             f'Kaggle private {manifest["kernel_ref"]}, version {manifest["version"]}; '
             f'kết quả {path}, SHA256 {digest}. Bảng CSV: {csv_path}.', '',
             'Recipe C1 music/Audioset epoch15 CLAP giữ nguyên, khác MSR FAD-CLAP. '
             'Primary lặp mỗi clean vector cho bảy variant; hai sensitivity lần lượt deduplicate clean '
             'và lấy mean embedding candidate trong nguồn. Các cách này thay covariance hoặc estimand, '
             'không chọn một cách sau khi xem điểm. Mọi CI là percentile pointwise từ 10.000 draw nguồn, '
             'seed 20261120; cùng draw cho mọi arm và phép tính. Không có per-source FAD.', '',
             '| Thiết kế | Arm | n nguồn / cặp | FAD [CI95] | Delta so S [CI95] |',
             '|---|---|---:|---|---|']
    for row in result['tables']:
        lines.append(f'| {row["design"]} | {row["arm"]} | {row["n_sources"]} / {row["n_variant_pairs"]} '
                     f'| {number(row["fad"])} {interval(row["ci95"])} '
                     f'| {number(row["delta_vs_S"])} {interval(row["delta_ci95"])} |')
    repeat = result['anchor_repeat_sensitivity']
    lines += ['', f'Với bốn S anchor được lặp, FAD trước là {number(repeat["before_fad"])} '
              f'{interval(repeat["before_ci95"])} và sau là {number(repeat["repeat_fad"])} '
              f'{interval(repeat["repeat_ci95"])}. Delta whole-functional là '
              f'{number(repeat["functional_delta"])} {interval(repeat["functional_delta_ci95"])}. '
              'Đây là độ nhạy của lần chạy lặp đã quan sát, không tự xác lập pass một biên FAD.', '',
              'JSON giữ 11 subset của 2/3/4 nguồn và so sánh cutoff với SVD không cutoff. '
              'Các subset mô tả finite pool, không là CI quần thể hoặc FAD-inf. Bias mẫu hữu hạn chưa loại, '
              'null chưa hiệu chuẩn và PQ-matched/joint-GO còn mở. Không dùng DEV_GATE, CONFIRM hoặc OFFICIAL. '
              'Audio/model/GPU calls đều bằng 0 trong job này; Mac chỉ kiểm metadata và định dạng số. '
              'Bootstrap NPZ giữ riêng trên Kaggle cùng hash, chưa download về Mac.', '']
    report = Path('docs/lanes/c3/FAD_FUNCTIONAL_v33.md')
    report.write_text('\n'.join(lines))
    print(json.dumps(dict(report=str(report), csv=str(csv_path), local_statistical_execution=False)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('job')
    main(parser.parse_args().job)
