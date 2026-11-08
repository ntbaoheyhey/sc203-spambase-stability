"""Publish separate reports only after complete results and independent audit."""
import argparse
import csv
import math
from pathlib import Path

import common as c


def verified(stage):
    path = c.OUT / ('verify-full-aggregates-' + stage + '.json')
    audit = c.read(path)
    assert audit['status'] == 'PASS' and audit['stage'] == stage
    for pin in audit['evidence']:
        assert c.sha(pin['path']) == pin['sha256'], pin['path']
    return path, audit


def number(value):
    return 'không xác định' if value is None else format(float(value), '.6f')


def interval(value):
    return 'không xác định' if value is None else '[' + '; '.join(map(number, value)) + ']'


def baseline():
    audit_path, audit = verified('baseline')
    delta_path = c.OUT / 'verify-baseline-deltas.json'
    delta_audit = c.read(delta_path)
    assert delta_audit['status'] == 'PASS'
    for pin in delta_audit['evidence']:
        assert c.sha(pin['path']) == pin['sha256']
    root = c.OUT / 'r2-alt-analysis-adapter/r2-analysis'
    summary = c.read(root / 'summary.json')
    assert summary['n_sources'] == 474
    adapter = c.read(root.parent / 'adapter.json')
    assert adapter['inference_device'] == 'mps' and adapter['metric_device'] == 'cpu'
    lines = [
        '# R2-alt — kết quả toàn cohort, bản 3', '',
        '## Verified', '',
        'Phạm vi: **partial reproduction on the locked 474-source cohort**. '
        'Suy luận Mac MPS và metric CPU mang nhãn **DEVICE DEVIATION**. '
        'Bản này cập nhật kết quả sau REPRODUCTION_REPORT_v2.md; các bản cũ giữ nguyên.', '',
        '| Shard | Nguồn hoàn tất | Thiết bị suy luận | Thiết bị metric | T4-h mới |',
        '|---|---:|---|---|---:|',
    ]
    sources = [root / 'summary.json', audit_path, delta_path, root.parent / 'adapter.json']
    for shard in [1, 2]:
        path = c.OUT / f'mps-shard-s{shard}/completion.json'
        item = c.read(path)
        assert item['completed'] == item['expected'] == 237
        assert item['status'] == 'inference_complete_pending_metrics'
        assert item['gpu_t4_hours'] == 0
        lines.append(f'| s{shard} | 237/237 | MPS | CPU | 0 |')
        sources.append(path)
    lines += ['', 'Kaggle R2 vẫn unavailable: các nhánh remote dừng tại bước kiểm hash. '
              'Kết quả dưới đây chỉ là R2-alt.', '',
              '| Bảng | Verdict theo quy tắc đã khóa | Số ô khớp dung sai | Số chiều khớp |',
              '|---|---|---:|---:|']
    for name, item in summary['decisions'].items():
        count = str(item.get('cells_within_tolerance', 'NA')) + '/' + str(item.get('cells_total', 'NA'))
        signs = str(item.get('directions_match', 'NA')) + '/' + str(item.get('directions_total', 'NA'))
        lines.append(f"| {name} | {item['level']} | {count} | {signs} |")
    lines += ['', 'Verdict giữ quy tắc hạ mức khi có sai lệch thiết bị; không tự nâng thành tái lập chính xác.', '',
              '| Metric toàn cohort | Copy: mean [CI95%] | SonicMaster: mean [CI95%] | CI95% SonicMaster − Copy |',
              '|---|---|---|---|']
    displayed = []
    for metric in ['mel_ssim', 'mr_stft', 'lsd', 'si_sdr', 'pq', 'kl', 'fad_original', 'fad_v5']:
        pin = summary['summaries']['all-' + metric]
        assert c.sha(pin['path']) == pin['sha256']
        item = c.read(pin['path'])
        assert item['n_sources'] == 474
        a, b = item['input'], item['baseline']
        label = {'kl': 'KL × 1000', 'fad_original': 'FAD HTSAT-tiny gốc, CPU',
                 'fad_v5': 'FAD-CLAP v2 HTSAT-base, CPU'}.get(metric, metric)
        lines.append(f"| {label} | {number(a['mean'])} {interval(a['ci95'])} | "
                     f"{number(b['mean'])} {interval(b['ci95'])} | "
                     f"{interval(item.get('delta_baseline_minus_input_ci95'))} |")
        sources.append(Path(pin['path']))
        displayed.append({'metric': metric, 'input': a, 'baseline': b,
                          'delta_ci95': item.get('delta_baseline_minus_input_ci95')})
    lines += ['', 'Mean và CI mô tả cohort cố định. CI của chênh lệch dùng bootstrap theo nguồn đã khóa. '
              'Mel-SSIM, SI-SDR và PQ cao hơn là tốt hơn; các metric còn lại thấp hơn là tốt hơn. '
              'Hai phiên bản FAD được báo riêng, không thay thế lẫn nhau.', '',
              'Ngoại lệ được người dùng cho phép: chấm riêng baseline Copy/SonicMaster và target trên '
              'toàn cohort trước freeze. Không dùng test83 hoặc 62 consumed để fit/chọn/tune; '
              'P1 chỉ 247 train + 82 validation. Phương pháp mới trên test83 vẫn cần FROZEN_SELECTION hợp lệ.', '',
              f"Kiểm tổng hợp độc lập: {audit['count']} mục PASS; sai lệch lớn nhất "
              f"{audit['max_absolute_error']:.3g}, dung sai {audit['tolerance']:.3g}. "
              'Kiểm này không chứng minh tính tương đương thiết bị trên toàn cohort.', '',
              f"Kiểm riêng toàn bộ CI paired: {delta_audit['scalar_intervals_checked']} khoảng scalar và "
              f"{delta_audit['fad_intervals_checked']} khoảng FAD; cả ba verdict bảng được tính lại độc lập, PASS. "
              'Khoảng không xác định được giữ nguyên, không âm thầm loại nguồn.', '',
              '## Assumed / chưa xác minh', '',
              'Không suy thứ hạng metric thành sở thích người nghe, hoặc thành hiệu quả của phương pháp mới. '
              'Chưa có dữ liệu người nghe. Mọi kết luận M3 phụ thuộc gate P1 riêng.', '',
              f'Nguồn kết quả: `{root}/summary.json`. Kiểm độc lập: `{audit_path}`.', '']
    return c.DOCS / 'REPRODUCTION_REPORT_v3.md', lines, sources, displayed


def p1():
    audit_path, audit = verified('p1')
    root = c.OUT / 'p1-full-statistics'
    result = c.read(root / 'result.json')
    assert result['status'] == 'complete' and result['sources'] == 329
    assert result['test_scored'] is False and result['FROZEN_SELECTION_created'] is False
    rows = list(csv.DictReader((root / 'noop.csv').open()))
    from r2_roster import load_roster
    roster = load_roster('p1_trainval329')
    observations = []
    for source in roster:
        copy = c.read(c.OUT / 'p1-full-cpu-metrics/alpha_0' / (source['id'] + '.json'))
        model = c.read(c.OUT / 'r2-alt-cpu-metrics/metrics/baseline' / (source['id'] + '.json'))
        assert copy['v11_split'] == model['v11_split'] == source['v11_split']
        observations.append((copy['metrics'], model['metrics']))
    lines = ['# P1-full — headroom và gate trên train + validation', '', '## Verified', '',
             'Phạm vi 329 nguồn: 247 train + 82 validation; suy luận MPS/metric CPU, '
             '**DEVICE DEVIATION**. Đây là phân tích thăm dò, oracle được dùng target.', '',
             f"Gate P1-full: **{result['gate_P1_full']}**. "
             'Gate này chỉ quyết định đủ headroom để xem xét M3 full, không xác nhận phương pháp cải thiện.', '',
             'Các ứng viên qua gate: ' + (', '.join(result['passed_candidates']) or 'không có') + '.', '',
             '| Metric | Copy thắng | SonicMaster thắng | Hòa | Delta thuận Copy | CI95% |',
             '|---|---:|---:|---:|---:|---|']
    for row in rows:
        if row['split'] != 'trainval':
            continue
        assert int(row['sources']) == 329
        metric = row['metric']
        direction = -1 if metric in ['mr_stft', 'lsd'] else 1
        differences = [direction * (a[metric] - b[metric]) for a, b in observations]
        assert sum(d > 0 for d in differences) == int(row['copy_wins'])
        assert sum(d < 0 for d in differences) == int(row['model_wins'])
        assert sum(d == 0 for d in differences) == int(row['ties'])
        assert abs(math.fsum(differences) / 329 - float(row['copy_favorable_delta'])) <= 1e-10
        lines.append(f"| {row['metric']} | {row['copy_wins']} | {row['model_wins']} | {row['ties']} | "
                     f"{number(row['copy_favorable_delta'])} | {interval([row['ci_low'], row['ci_high']])} |")
    lines += ['', 'Các bảng đầy đủ mean/CI, headroom so từng baseline và per-source-best, '
              'Pareto và gate theo train/validation riêng được giữ trong output; không chọn K hoặc '
              'alpha sau khi xem test.', '',
              f"Kiểm độc lập {audit['count']} mục PASS, sai lệch lớn nhất {audit['max_absolute_error']:.3g}. "
              'Các tiêu chí thực tiễn và quy tắc chọn giữ nguyên PREREG_v12.', '',
              '## Assumed / chưa xác minh', '',
              'Chưa xác nhận phương pháp mới ngoài mẫu; không tạo FROZEN_SELECTION từ oracle. '
              'Bản báo cáo không mở test83 và không phải kết quả nghe.', '',
              f'Kết quả: `{root}/result.json`; bảng: `summary.csv`, `headroom.csv`, `pareto.csv`, `noop.csv`.', '']
    sources = [audit_path, root / 'result.json', *[root / name for name in ['summary.csv', 'headroom.csv', 'pareto.csv', 'noop.csv']]]
    return c.DOCS / 'P1_FULL_REPORT.md', lines, sources, rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--stage', choices=['baseline', 'p1'], required=True)
    args = parser.parse_args()
    ctx = c.launch('report-full-' + args.stage, 'scripts/v15/report_full_results.py', device='local-report')
    c.stop()
    path, lines, sources, displayed = (baseline if args.stage == 'baseline' else p1)()
    with path.open('x') as stream:
        stream.write('\n'.join(lines))
    receipt = c.OUT / ('report-full-' + args.stage + '.json')
    c.put(receipt, {'utc': c.now(), 'status': 'complete', 'stage': args.stage,
                    'report': c.artifact(path), 'sources': [c.artifact(p) for p in sources],
                    'displayed_values': displayed, 'final_z': False, 'new_computation': False})
    c.record(ctx, 'v15_report_full_' + args.stage, [receipt, path])
    print(path)


if __name__ == '__main__':
    main()
