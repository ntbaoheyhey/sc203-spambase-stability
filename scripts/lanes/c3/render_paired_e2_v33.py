"""Format already-verified Kaggle estimates; no local statistics."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from render_summary_v33 import number, interval


def main(job):
    assert job.startswith('c3-v33-') and '/' not in job
    folder = Path('outputs/lanes/c3/jobs') / job
    manifest = json.loads((folder / 'manifest.json').read_text())
    path = folder / 'collected' / manifest['result_path']
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    result = json.loads(path.read_text())
    proof_path = Path('outputs/lanes/c3/provenance') / (job + '_verified.json')
    proof = json.loads(proof_path.read_text())
    is_post = result.get('summary_kind') == 'POST'
    expected_status = 'VERIFIED_BOUND_PAIRED_POST_SUMMARIES' if is_post else 'VERIFIED_BOUND_PAIRED_E2_SUMMARIES'
    assert proof['status'] == expected_status and proof['result_sha256'] == digest
    target = Path('outputs/lanes/c3/summaries'); target.mkdir(exist_ok=True)
    csv_path = target / (job + '.csv')
    fields = list(result['tables'][0])
    with csv_path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields); writer.writeheader()
        for row in result['tables']:
            writer.writerow({key: json.dumps(row[key]) if isinstance(row[key], (list, dict)) else row[key] for key in fields})
    title = '# So sánh POST ghép cặp trên DEV_FIT' if is_post else '# So sánh E2 ghép cặp trên DEV_FIT'
    intro = ('Đã chấm độc lập POST và S từ bốn shard trên cùng bốn nguồn và 28 cặp; bảng nhanh chỉ mô tả fidelity, chưa đủ PQ để kết luận chất lượng hoặc chọn phương pháp.' if is_post else
             'Đã chấm độc lập sáu arm E2 trên cùng bốn nguồn và 28 cặp; bảng nhanh chỉ mô tả fidelity, chưa đủ PQ để kết luận Pareto hay chọn w.')
    arm_description = ('POST giữ đúng bốn shard và cấu hình đã giao; reference S là author PCM16 reload. Bốn request gốc được giữ riêng. ' if is_post else
                       'C_ORACLE_ROUNDTRIP là D(E(C)), khác Cv_FLOAT = D(E(X)). IAD_ORACLE dùng bốn mức w đã khóa; DFT0_ORACLE là decoder không nhìn X. ')
    lines = [title, '', intro, '',
             f'Kết quả private `{manifest["kernel_ref"]}`, version {manifest["version"]}; '
             f'JSON `{path}`, SHA256 `{digest}`; receipt `{proof_path}`; bảng nhóm/19 loại/nhãn vocal `{csv_path}`.', '',
             arm_description + 'Các arm được chấm bằng cùng source scorer aa1b21ce31, '
             'support raw [0,1320960), không align hoặc fit gain. Giữ riêng request/source/result/scorer binding '
             'từng arm; C/X/reference và cohort 336 dòng BLEND/M1 đã đối chiếu.', '',
             'Ước lượng trung bình variant hợp lệ trong mỗi nguồn rồi trung bình đều nguồn; delta là candidate trừ '
             'reference được ghi trong từng dòng. Cả hai mean dùng cùng tập cặp hữu hạn. CI95 dùng 10.000 bootstrap '
             'theo nguồn, seed20261120, cùng draw cho membership nguồn giống nhau. Với n=4, CI chỉ thăm dò và '
             'pointwise; thiếu dữ liệu được giữ rõ, không nội suy hay cộng n giữa các nhóm chồng lấn.', '',
             '| Candidate | Reference | Metric | n nguồn / cặp | Mean [CI95] | Delta [CI95] |',
             '|---|---|---|---:|---|---|']
    for row in result['tables']:
        if row['stratum_kind'] != 'all' or row['metric'] == 'kl_x1000':
            continue
        lines.append(f'| {row["candidate"]} | {row["reference"]} | {row["metric"]} '
                     f'| {row["n_sources"]} / {row["n_pairs"]} '
                     f'| {number(row["mean"])} {interval(row["mean_ci95"])} '
                     f'| {number(row["paired_delta"])} {interval(row["paired_delta_ci95"])} |')
    lines += ['', 'Delta dương tốt hơn cho Mel-SSIM và Multi-Mel-SNR; delta âm tốt hơn cho LSD, raw KL '
              'và attribute absolute-error. Vocal strata là phân tầng theo nhãn metadata; chưa phải metric stem vocal. '
              'PQ/CE/CU/PC, ViSQOL, vocal supplement và whole-functional FAD còn thiếu. Không dùng DEV_GATE, '
              'CONFIRM, OFFICIAL hay reserve. Mac chỉ kiểm binding và định dạng số đã tính trên Kaggle.', '']
    report = Path('docs/lanes/c3/POST_PAIRED_FAST_v33.md' if is_post else 'docs/lanes/c3/E2_PAIRED_FAST_v33.md')
    report.write_text('\n'.join(lines))
    print(json.dumps(dict(report=str(report), csv=str(csv_path), local_statistical_execution=False)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('job'); main(parser.parse_args().job)
