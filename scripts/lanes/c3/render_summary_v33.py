"""Format verified remote estimates, with no local statistical calculation."""
import argparse
import csv
import hashlib
import json
from pathlib import Path


def number(value):
    return '—' if value is None else f'{value:.6g}'


def interval(value):
    return '—' if value is None else '[' + '; '.join(map(number, value)) + ']'


def main(job):
    assert job.startswith('c3-v33-') and '/' not in job
    folder = Path('outputs/lanes/c3/jobs') / job
    manifest = json.loads((folder / 'manifest.json').read_text())
    path = folder / 'collected' / manifest['result_path']
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    result = json.loads(path.read_text())
    proof_path = Path('outputs/lanes/c3/provenance') / (job + '_verified.json')
    proof = json.loads(proof_path.read_text())
    assert proof['status'] == 'VERIFIED_BOUND_SOURCE_SUMMARIES' and proof['result_sha256'] == digest
    target = Path('outputs/lanes/c3/summaries'); target.mkdir(exist_ok=True)
    csv_path = target / (job + '.csv')
    fields = ['arm', 'alpha', 'metric', 'stratum_kind', 'stratum', 'eligible_sources', 'eligible_variants',
              'n_sources', 'n_variants', 'mean', 'mean_ci95', 'baseline_mean', 'baseline_mean_ci95',
              'paired_delta', 'paired_delta_ci95', 'undefined_bootstrap_draws', 'status', 'source_ids', 'missing']
    with csv_path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields); writer.writeheader()
        for row in result['tables']:
            writer.writerow({key: json.dumps(row[key]) if isinstance(row[key], (list, dict)) else row[key] for key in fields})
    lines = ['# Đường baseline trên DEV_FIT — kết quả nhanh', '',
             'Đã tổng hợp đủ 11 endpoint blend từ S đến X và M1; đây là kết quả thăm dò trên bốn nguồn, '
             'chưa phải đường Pareto fidelity–quality vì thiếu PQ và full endpoints.', '',
             f'Kết quả Kaggle private `{manifest["kernel_ref"]}`, version {manifest["version"]}; '
             f'JSON `{path}`, SHA256 `{digest}`; receipt `{proof_path}`. '
             f'Bảng đủ các nhóm, 19 loại và vocal strata: `{csv_path}`.', '',
             'Giữ scorer aa1b21ce3106d75e6d771af9cf671dc9d2008ecc. S là author PCM16 reload; '
             'alpha là trọng số X trong blend. Trung bình đều variant hợp lệ trong mỗi nguồn, rồi trung bình đều nguồn. '
             'Mean và delta đều dùng các cặp candidate/S hữu hạn trên cùng variant; thiếu được giữ trong JSON/CSV. '
             'CI95 bootstrap theo nguồn với 10.000 draw, seed20261120, dùng chung draw khi membership giống nhau. '
             'Không chọn alpha mới; không truy cập DEV_GATE/CONFIRM/OFFICIAL.', '',
             '| Arm / alpha | Metric | n nguồn / cặp | Mean [CI95] | Delta so S [CI95] | Undefined draws |',
             '|---|---|---:|---|---|---:|']
    for row in result['tables']:
        if row['stratum_kind'] != 'all' or row['metric'] == 'kl_x1000':
            continue
        lines.append(f'| {row["arm"]} / {number(row["alpha"])} | {row["metric"]} '
                     f'| {row["n_sources"]} / {row["n_variants"]} '
                     f'| {number(row["mean"])} {interval(row["mean_ci95"])} '
                     f'| {number(row["paired_delta"])} {interval(row["paired_delta_ci95"])} '
                     f'| {number(row["undefined_bootstrap_draws"])} |')
    lines += ['', 'Delta âm là cải thiện cho LSD, raw KL và các attribute absolute-error; '
              'delta dương là cải thiện cho Mel-SSIM và Multi-Mel-SNR. Đơn vị/định nghĩa đủ trong JSON. '
              'Các nhóm/loại đồng xuất hiện không phải mẫu độc lập để cộng n.', '',
              'Với một nguồn chỉ có điểm mô tả, không xuất CI; ô không đủ cặp giữ missing. '
              'Bốn nguồn có thể cho bootstrap CI rất lạc quan. PQ/CE/CU/PC, ViSQOL, vocal supplement '
              'và whole-functional FAD còn thiếu trong bảng này. Các phép tính chạy trên Kaggle; '
              'Mac chỉ kiểm binding và định dạng lại số đã có.', '']
    Path('docs/lanes/c3/BASELINE_CURVE_v33.md').write_text('\n'.join(lines))
    print(json.dumps(dict(rendered='docs/lanes/c3/BASELINE_CURVE_v33.md', csv=str(csv_path), statistical_computation=False)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('job'); main(parser.parse_args().job)
