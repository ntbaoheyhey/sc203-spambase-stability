"""Kaggle-only figures copied from the sealed final Pareto means."""
import hashlib
import json
from pathlib import Path
import time


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(spec):
    started = time.monotonic()
    assert not Path('STOP').exists()
    for name, digest in spec['source_hashes'].items():
        assert sha(name) == digest, name
    data = {}
    for name, pin in spec['original'].items():
        assert sha(pin['path']) == pin['sha256'], name
        data[name] = json.loads(Path(pin['path']).read_text())
    result, report, audit = (data[k] for k in ('result.json', 'report.json', 'audit.json'))
    assert result['status'] == 'COMPLETE_ORIGINAL_SEALED_PARETO_REPORT'
    assert result['files']['report.json'] == spec['original']['report.json']['sha256']
    assert result['files']['audit.json'] == spec['original']['audit.json']['sha256']
    assert audit['status'] == 'PASS_COMPLETE_FINAL_PARETO_ASSEMBLY'
    assert (audit['sources'], audit['samples'], audit['cells']) == (64, 448, 6720)
    assert report['status'] == 'COMPLETE_SEALED_PARETO_REPORT'
    assert report['official_split'] == 'train' and report['role'] == 'fgd-dev'
    assert report['sources'] == 64 and report['selection'] is False
    assert report['fresh_test_accessed'] is report['new_gate'] is False
    assert [r['alpha'] for r in report['grid_means']] == [i / 10 for i in range(11)]
    assert set(report['arm_means']) == {'FGD', 'DFT', 'M1', 'B1-0'}
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    out = Path('pareto-figures')
    out.mkdir(exist_ok=False)
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10,
                         'axes.spines.top': False, 'axes.spines.right': False,
                         'svg.fonttype': 'none', 'pdf.fonttype': 42})
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.7), layout='constrained')
    style = {'FGD': ('#0072B2', 's'), 'DFT': ('#D55E00', 'D'),
             'M1': ('#009E73', '^'), 'B1-0': ('#CC79A7', 'v')}
    x = [row['ssim'] for row in report['grid_means']]
    for ax, metric, label in zip(axes, ('pq', 'kl_x1000', 'visqol'),
                                 ('PQ (higher is better)', 'KL x 1000 (lower is better)',
                                  'ViSQOL (higher is better)')):
        y = [row[metric] for row in report['grid_means']]
        ax.plot(x, y, '--o', color='#4D4D4D', linewidth=1.3, markersize=4,
                label='X/S blend; adjacent alpha grid', zorder=2)
        for index, text in ((0, 'S (0)'), (5, '0.5'), (10, 'X (1)')):
            ax.annotate(text, (x[index], y[index]), xytext=(5, 7),
                        textcoords='offset points', fontsize=8)
        for arm, (color, marker) in style.items():
            value = report['arm_means'][arm]
            ax.scatter(value['ssim'], value[metric], c=color, marker=marker,
                       s=65, edgecolors='white', linewidths=0.6, label=arm, zorder=3)
        ax.set_xlabel('Mel-SSIM (higher is better)')
        ax.set_ylabel(label)
        ax.grid(alpha=0.18)
        ax.margins(x=0.12, y=0.18)
    axes[0].legend(loc='best', fontsize=8, framealpha=0.9)
    fig.suptitle('64 official-train dev sources / 448 variants; fixed alpha grid', fontsize=13)
    fig.supxlabel('FGD/DFT: F0 perturbed-clean latents, not G-F1. Dashed lines show grid adjacency; '
                  'no alpha selection or extrapolation.', fontsize=9)
    for extension in ('png', 'svg', 'pdf'):
        fig.savefig(out / ('pareto-frontier.' + extension), dpi=200,
                    metadata={'Creator': 'SC203 sealed Pareto figure worker'})
    plt.close(fig)
    files = {p.name: {'sha256': sha(p), 'bytes': p.stat().st_size}
             for p in sorted(out.iterdir())}
    receipt = dict(status='COMPLETE_SEALED_PARETO_FIGURES', original=spec['original'],
                   source_hashes=spec['source_hashes'], files=files,
                   matplotlib_version=matplotlib.__version__, sources=64, samples=448,
                   metric_calls=0, statistical_calls=0, gate_calls=0, model_calls=0,
                   audio_bytes=0, gpu_hours=0, fresh_test_accessed=False,
                   wall_seconds=time.monotonic() - started)
    (out / 'result.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(dict(status=receipt['status'], files=files)), flush=True)
