"""Plot every fixed-baseline source without recomputing metrics or selection."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

import common as c
from r2_roster import load_roster


def main():
    ctx = c.launch('plot-baseline474', 'scripts/v15/plot_baseline474.py', device='local-figure')
    root = c.OUT / 'r2-alt-cpu-metrics'
    completion = c.read(root / 'result.json')
    assert completion['status'] == 'complete' and completion['completed'] == 474
    assert completion['selection_on_test'] is False and completion['new_method_test_scored'] is False
    pins = {p['path']: p['sha256'] for p in completion['receipts']}
    roster = load_roster('fixed_baseline474', True)
    metrics = ['mel_ssim', 'mr_stft', 'lsd', 'si_sdr', 'pq']
    names = ['mel-SSIM ↑', 'MR-STFT ↓', 'LSD ↓', 'SI-SDR ↑', 'PQ ↑']
    values = []
    for source in roster:
        row = {'source_id': source['source_id'], 'id': source['id']}
        for role in ['input', 'baseline']:
            path = root / 'metrics' / role / (source['id'] + '.json')
            assert c.sha(path) == pins[str(path)]
            receipt = c.read(path)
            assert receipt['id'] == source['id']
            row.update({role + '_' + m: receipt['metrics'][m] for m in metrics})
        values.append(row)
    assert len(values) == len({row['source_id'] for row in values}) == 474
    dest = Path('paper/v15/figures-baseline474')
    dest.mkdir(exist_ok=False)
    with (dest / 'plotted-values.csv').open('x', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(values[0]))
        writer.writeheader()
        writer.writerows(values)
    fig, axes = plt.subplots(2, 3, figsize=(12, 7.4), layout='constrained')
    checks = []
    for axis, metric, label in zip(axes.flat, metrics, names):
        x = np.array([row['input_' + metric] for row in values], dtype=float)
        y = np.array([row['baseline_' + metric] for row in values], dtype=float)
        assert np.isfinite(x).all() and np.isfinite(y).all()
        low, high = min(x.min(), y.min()), max(x.max(), y.max())
        pad = max((high - low) * .05, 1e-6)
        axis.scatter(x, y, s=9, alpha=.42, color='#245B78', edgecolors='none', rasterized=True)
        axis.plot([low - pad, high + pad], [low - pad, high + pad], color='#777777', lw=.8)
        axis.set_xlim(low - pad, high + pad)
        axis.set_ylim(low - pad, high + pad)
        axis.set_aspect('equal', adjustable='box')
        axis.set_xlabel('Copy')
        axis.set_ylabel('SonicMaster')
        direction = -1 if metric in ['mr_stft', 'lsd'] else 1
        difference = direction * (x - y)
        wins, losses = int((difference > 0).sum()), int((difference < 0).sum())
        ties = int((difference == 0).sum())
        axis.set_title(label, fontweight='bold', fontsize=11)
        axis.text(.03, .97, f'Copy có điểm tốt hơn: {wins}/474', transform=axis.transAxes,
                  va='top', fontsize=8.5, bbox={'facecolor': 'white', 'edgecolor': 'none', 'alpha': .85})
        axis.grid(alpha=.15)
        checks.append({'metric': metric, 'sources': len(x), 'copy_wins': wins,
                       'model_wins': losses, 'ties': ties, 'omitted_sources': 0,
                       'x_min': float(x.min()), 'x_max': float(x.max()),
                       'y_min': float(y.min()), 'y_max': float(y.max())})
    axes[1, 2].axis('off')
    axes[1, 2].text(0, .95,
        '474 nguồn, hai baseline cố định\n\n'
        'Mỗi điểm: một nguồn\nĐường chéo: cùng điểm\n'
        '↑/↓: chiều metric tốt hơn\nKhông loại hoặc cắt nguồn ngoại lệ\n\n'
        'Suy luận MPS; metric CPU\nDEVICE DEVIATION\n\n'
        'Số lần có điểm tốt hơn chỉ đếm dấu;\n'
        'không thay ngưỡng thực tiễn hay\nkiểm định xác nhận.\n'
        'Chưa có dữ liệu người nghe.', va='top', fontsize=10, linespacing=1.5)
    fig.suptitle('Copy và SonicMaster trên cohort đã khóa', fontweight='bold', fontsize=15)
    output = dest / 'baseline-scatter.png'
    fig.savefig(output, dpi=180, facecolor='white')
    plt.close(fig)
    receipt = dest / 'evidence.json'
    c.put(receipt, {'utc': c.now(), 'status': 'generated_pending_visual_review',
                    'source': c.artifact(root / 'result.json'), 'figure': c.artifact(output),
                    'plotted_values': c.artifact(dest / 'plotted-values.csv'), 'panels': checks,
                    'new_metrics': False, 'selection_on_test': False,
                    'scope': 'fixed baseline474 authorized before freeze; DEVICE DEVIATION'})
    c.record(ctx, 'v15_plot_baseline474', [receipt, output, dest / 'plotted-values.csv'])
    print(output)


if __name__ == '__main__':
    main()
