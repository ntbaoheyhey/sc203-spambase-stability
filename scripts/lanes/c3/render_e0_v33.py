"""Render verified remote E0 estimates; never recompute statistics on the Mac."""
import argparse
import hashlib
import json
from pathlib import Path


def number(value):
    return '—' if value is None else f'{value:.6g}'


def interval(value):
    return '—' if value is None else '[' + '; '.join(map(number, value)) + ']'


def main(job, output='docs/lanes/c3/E0_POWER.md'):
    assert job.startswith('c3-v33-e0-') and '/' not in job
    destination = Path(output)
    assert str(destination).startswith('docs/lanes/c3/') and '..' not in destination.parts
    if destination.exists():
        assert job in destination.read_text(), 'Use a separate report for a different E0 input; preserve existing contrasts'
    folder = Path('outputs/lanes/c3/jobs') / job
    manifest = json.loads((folder / 'manifest.json').read_text())
    path = folder / 'collected' / manifest['result_path']
    result = json.loads(path.read_text())
    proof_path = Path('outputs/lanes/c3/provenance') / (job + '_verified.json')
    proof = json.loads(proof_path.read_text())
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    assert proof['status'] == 'VERIFIED_BOUND_E0_RESULTS' and proof['result_sha256'] == digest
    assert result['status'] == 'COMPLETE' and result['gate_eligible'] is False
    lines = [
        '# E0 v33 — ước lượng ban đầu trên DEV_FIT', '',
        'Đã có PARTIAL_E0 cho các contrast baseline dưới đây; chưa đủ căn cứ khóa G1 hoặc phân bổ panel. '
        'Các số chỉ được định dạng lại từ kết quả Kaggle đã kiểm binding; không tính thống kê trên Mac.', '',
        f'Kết quả: `{path}`; SHA256 `{digest}`. Receipt: `{proof_path}`. '
        f'Kernel private: `{manifest["kernel_ref"]}`, version {manifest["version"]}.', '',
        f'Split lock `{result["split_lock_sha256"]}`. Scorer API `c3-v33-devfit-v1.1`, numerical pin '
        '`aa1b21ce3106d75e6d771af9cf671dc9d2008ecc`. Đầu vào score và source hashes giữ trong JSON. '
        'Cv_FLOAT là D(E(X)), không phải C_ORACLE_ROUNDTRIP=D(E(C)); S là author PCM16 reload. '
        'Mọi contrast bên dưới có chiều candidate − S.', '',
        'Đơn vị độc lập là nguồn: trung bình đều các variant có cặp trong nguồn, rồi trung bình đều nguồn. '
        'Trong từng nhóm/loại chỉ lấy variant đủ điều kiện; nhóm/loại đồng xuất hiện có thể dùng chung nguồn, '
        'không cộng các n thành tổng độc lập. Bootstrap percentile 95%, 10.000 draw, seed 20261120; '
        'các endpoint có cùng membership dùng cùng chỉ số nguồn.', '',
        '## Endpoint toàn bộ nguồn', '',
        '| Contrast | Metric | n nguồn / variant có cặp | Mean delta [CI95] | Paired SD [CI95] |',
        '|---|---|---:|---|---|',
    ]
    for row in result['tables']:
        if row['stratum_kind'] != 'all':
            continue
        lines.append(f'| {row["contrast"]} | {row["metric"]} | {row["n_sources"]} / {row["paired_variants"]} '
                     f'| {number(row.get("mean_delta"))} {interval(row.get("mean_ci95"))} '
                     f'| {number(row.get("paired_sd"))} {interval(row.get("paired_sd_ci95"))} |')
    lines += ['', '## n để đạt power phát hiện 80%, chưa phải joint GO', '',
              'One-sided paired noncentral-t, giả định hiệu nguồn độc lập và phân phối chuẩn. '
              'Mel-SSIM phát hiện true delta +0,03 so với null 0; Multi-Mel-SNR phát hiện +0,5 dB so với 0. '
              'PQ dùng raw scale, NI margin −0,05 và true delta giả định 0. '
              'Ba alpha chỉ là sensitivity lập kế hoạch, không tự bảo đảm FWER hoặc cho phép dùng lại gate.', '',
              '| Contrast | Metric | n tại α=0,05 | n tại α=0,0125 | n tại α=0,003125 | n từ hai biên CI của SD, α=0,0125 |',
              '|---|---|---:|---:|---:|---|']
    for row in result['tables']:
        if row['stratum_kind'] != 'all':
            continue
        estimates = {p['alpha']: p for p in row['power']}
        ns = [number(estimates.get(alpha, {}).get('n')) for alpha in [0.05, 0.0125, 0.003125]]
        sensitivity = ', '.join(number(p['n']) for p in estimates.get(0.0125, {}).get('sd_ci_n', [])) or '—'
        lines.append(f'| {row["contrast"]} | {row["metric"]} | ' + ' | '.join(ns) + f' | {sensitivity} |')
    lines += ['', 'CI của SD và n từ hai biên chỉ mô tả độ nhạy, không là CI đã hiệu chuẩn cho n cần. '
              'JSON giữ thêm SD ×0,5/1/1,5/2 và các scenario PQ true delta −0,04/−0,025/0/+0,025 khi PQ có số. '
              'Với 2–4 nguồn, bootstrap có thể suy biến và rất lạc quan; không lấy những n nhỏ này làm panel chính thức.', '',
              '## Coverage theo 5 nhóm, 19 loại và vocal', '',
              'Các ô thiếu giữ nguyên, không được thay bằng 0. n/variant là số có cặp theo từng metric; '
              'mẫu số eligible và danh sách missing nằm trong JSON. Với một nguồn chỉ có mean mô tả, không có SD/CI/power.', '',
              '| Contrast | Phân tầng | Metric | n / variant có cặp | Mean [CI95] | SD [CI95] | n80 tại α=0,0125 |',
              '|---|---|---|---:|---|---|---:|']
    for row in result['tables']:
        if row['stratum_kind'] == 'all':
            continue
        estimate = next((p for p in row['power'] if p['alpha'] == 0.0125), {})
        lines.append(f'| {row["contrast"]} | {row["stratum_kind"]}: {row["stratum"]} | {row["metric"]} '
                     f'| {row["n_sources"]} / {row["paired_variants"]} '
                     f'| {number(row.get("mean_delta"))} {interval(row.get("mean_ci95"))} '
                     f'| {number(row.get("paired_sd"))} {interval(row.get("paired_sd_ci95"))} '
                     f'| {number(estimate.get("n"))} |')
    lines += ['', '## Covariance và phạm vi còn thiếu', '',
              'Covariance/correlation giữ đúng thứ tự cột, chỉ trên cùng nguồn và cùng variant giữa mọi cột được đưa vào. '
              'Không bù PQ thiếu, không coi covariance baseline là variance IAD. Các ma trận toàn nguồn trong kết quả:', '']
    for row in result['covariance']:
        if row['stratum_kind'] == 'all':
            lines += [f'- `{row["input_job"]}`: n={row["n_sources"]}; cột `{json.dumps(row["columns"])}`; '
                      f'covariance `{json.dumps(row["covariance"])}`; correlation `{json.dumps(row["correlation"])}`; '
                      f'cột thiếu `{json.dumps(row["missing_columns"])}`.']
    lines += ['', 'Đây là biến thiên giữa nguồn của baseline proxy, chưa phải repeat/numerical noise. '
              'Các bootstrap SD bằng 0 được giữ và đếm trong `zero_sd_bootstrap_draws`; '
              'draw undefined và missingness không bị loại âm thầm.', '',
              'Joint-GO, whole-functional FAD và matched-PQ chưa ước lượng. PQ chỉ có số ở những ô ghi n dương; '
              'cần bổ sung các endpoint còn thiếu, '
              'mở rộng nguồn DEV_FIT theo thứ tự đã khóa và có vector hiệu thực/covariance cho simulation toàn quy tắc. '
              'Ở true effect đúng mean threshold, không hứa 80% GO chỉ bằng tăng n. '
              'FAD phải tính lại functional theo source draws; matched-PQ phải nội suy lại target và alpha trong mỗi draw.', '',
              'Đề xuất hành động là hoàn thiện full endpoint và E0 trên DEV_FIT trước khi C1 quyết panel. '
              'POWER_RESERVE, DEV_GATE, CONFIRM và OFFICIAL chưa được dùng; không đổi membership hoặc margin. '
              'Đây không phải chứng nhận metric đầy đủ hay kết luận efficacy IAD.', '']
    destination.write_text('\n'.join(lines))
    print(json.dumps(dict(rendered=str(destination), result_sha256=digest, statistical_computation=False)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('job')
    parser.add_argument('--output', default='docs/lanes/c3/E0_POWER.md')
    args = parser.parse_args()
    main(args.job, args.output)
