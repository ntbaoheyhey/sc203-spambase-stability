"""Format verified remote estimates and source tables without statistics."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from src.lanes.c3.score_cohort_v33 import read_partitions
from render_summary_v33 import number, interval


def csv_rows(path, rows):
    if not rows:
        return
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0])); writer.writeheader()
        writer.writerows({key: json.dumps(value) if isinstance(value, (list, dict)) else value
                         for key, value in row.items()} for row in rows)


def main(job):
    assert job.startswith('c3-v33-') and '/' not in job
    folder = Path('outputs/lanes/c3/jobs') / job
    manifest = json.loads((folder / 'manifest.json').read_text())
    path = folder / 'collected' / manifest['result_path']
    result = json.loads(path.read_text()); digest = hashlib.sha256(path.read_bytes()).hexdigest()
    proof = json.loads((Path('outputs/lanes/c3/provenance') / (job + '_verified.json')).read_text())
    assert proof['status'] == 'VERIFIED_BOUND_COHORT_SUMMARY' and proof['result_sha256'] == digest
    tables, source_rows, _ = read_partitions(path.parent, result)
    target = Path('outputs/lanes/c3/summaries') / job; target.mkdir(exist_ok=True)
    for number_, pin in enumerate(result['partitioned_tables']):
        selected = [r for r in tables if (r['stratum_kind'], r['stratum']) == (pin['stratum_kind'], pin['stratum'])]
        selected_sources = [r for r in source_rows if (r['stratum_kind'], r['stratum']) == (pin['stratum_kind'], pin['stratum'])]
        csv_rows(target / f'stratum_{number_:03d}_tables.csv', selected)
        csv_rows(target / f'stratum_{number_:03d}_sources.csv', selected_sources)
    overall = [r for r in tables if r['stratum_kind'] == 'all']
    csv_rows(target / 'overall.csv', overall)
    lines = ['# Baseline BLEND/M1 trên cohort DEV_FIT 28 nguồn', '',
             'Đã tổng hợp đủ bảy shard fast trên 28 nguồn mới và 196 cặp; cohort này tách riêng E2 bốn nguồn. '
             'Kết quả mô tả fidelity và attribute, chưa có chất lượng cảm nhận để kết luận Pareto.', '',
             f'Kaggle private {manifest["kernel_ref"]}, version {manifest["version"]}; '
             f'JSON {path}, SHA256 {digest}. Các bảng tổng hợp và source rows: {target}.', '',
             'Giữ 2.352 dòng điểm gốc, bảy request/result/source pins và hash từng dòng, cùng audio/scorer bindings. '
             'Scorer aa1b21ce3106d75e6d771af9cf671dc9d2008ecc giữ nguyên. '
             'Mỗi endpoint lấy trung bình variant hợp lệ trong nguồn rồi trung bình đều nguồn; '
             'CI95 pointwise có 10.000 draw nguồn, seed 20261120, dùng chung indices khi membership giống nhau. '
             'Không lấy trung bình các shard means. Missingness giữ từng cặp và cả candidate/baseline-defined. '
             'Đủ 19 loại, 5 nhóm và vocal strata; các nhóm chồng lấp không phải mẫu độc lập để cộng n.', '',
             '| Arm / alpha | Metric | n nguồn / cặp | Mean [CI95] | Delta so S [CI95] |',
             '|---|---|---:|---|---|']
    for row in overall:
        if row['metric'] == 'kl_x1000':
            continue
        lines.append(f'| {row["arm"]} / {number(row["alpha"])} | {row["metric"]} '
                     f'| {row["n_sources"]} / {row["n_pairs"]} | {number(row["mean"])} {interval(row["mean_ci95"])} '
                     f'| {number(row["paired_delta"])} {interval(row["paired_delta_ci95"])} |')
    lines += ['', 'Delta là candidate−S; dương tốt hơn cho Mel-SSIM/Multi-Mel-SNR, âm tốt hơn cho LSD/KL '
              'và attribute absolute-error. Alpha là trọng số X. Không chọn alpha hay cấu hình từ bảng này. '
              'CI không điều chỉnh đa so sánh; strata ít nguồn vẫn chỉ thăm dò, n=1 chỉ có point.', '',
              'PQ/CE/CU/PC, ViSQOL, vocal supplement và FAD chưa có trong fast cohort này. '
              'Không mở DEV_GATE, CONFIRM hoặc OFFICIAL. Thống kê chạy trên Kaggle; Mac chỉ kiểm metadata '
              'và định dạng lại các số đã tính. Full requests không cấp thêm GPU reservation.', '']
    report = Path('docs/lanes/c3/BASELINE_COHORT28_FAST_v33.md'); report.write_text('\n'.join(lines))
    print(json.dumps(dict(report=str(report), tables=str(target), local_statistical_execution=False)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('job'); main(parser.parse_args().job)
