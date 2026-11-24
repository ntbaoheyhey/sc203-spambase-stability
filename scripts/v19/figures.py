"""Delivery figures from durable result files only; never computes statistics."""
from pathlib import Path
import math
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg


def render(analysis, destination):
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    groups = [r['group'] for r in analysis['fad_groups']]
    means = {(r['group'], r['metric'], r['branch']): r['mean'] for r in analysis['means']}
    contrasts = {r['contrast_id']: r for r in analysis['contrasts']}
    scope_label = 'SYNTHETIC FIXTURE — NO METHOD EVIDENCE' if analysis['scope']=='synthetic' else 'EXPLORATORY C*'
    fig = Figure(figsize=(10, 6), layout='constrained')
    FigureCanvasAgg(fig)
    ax = fig.add_subplot()
    # Fixed-B1 verdicts remain unavailable; no optional fixed-B1 comparison.
    branches = [('input', 'X'), ('vae', 'V'), ('sonicmaster', 'S'),
                ('blend_0p5', 'Blend 0.5'), ('vrg_residual_1', 'Residual 1'),
                ('B1-selected', 'C*'), ('oracle_upper_bound', 'Oracle upper bound')]
    for branch, label in branches:
        x, y = [means['All', metric, branch] for metric in ('ssim', 'pq')]
        assert all(isinstance(v, (int, float)) and math.isfinite(v) for v in (x, y))
        ax.scatter(x, y, s=100, marker='X' if branch == 'B1-selected' else
                   '*' if branch == 'oracle_upper_bound' else 'o', label=label)
    ax.set(xlabel='mel-SSIM (higher is better)', ylabel='Audiobox PQ (higher is better)',
           title=scope_label+f"\n{analysis['samples']} samples / {analysis['sources']} sources")
    ax.grid(alpha=.2)
    ax.legend(loc='center left', bbox_to_anchor=(1.02, .5))
    fig.savefig(destination / 'selected-pareto.png', dpi=160)
    fig = Figure(figsize=(12, 11), layout='constrained')
    FigureCanvasAgg(fig)
    axes = fig.subplots(1, 2, sharey=True)
    for ax, metric, title in zip(axes, ('ssim', 'pq'), ('Delta mel-SSIM vs S', 'Delta PQ vs S')):
        for index, group in enumerate(groups):
            row = contrasts['|'.join((group, metric, 'B1-selected', 'sonicmaster'))]
            values = [row.get(k) for k in ('delta_method_minus_comparator', 'ci_low', 'ci_high')]
            if all(v is not None and math.isfinite(v) for v in values):
                point, lo, hi = values
                ax.hlines(index, lo, hi, color='#276d9c', linewidth=2)
                ax.plot(point, index, 'o', color='#184a6b', markersize=4)
        ax.axvline(0, color='black', linewidth=.8)
        if metric == 'pq':
            ax.axvline(-.10, color='#a8413a', linestyle='--', label='C2 point threshold -0.10')
            ax.legend(loc='lower right', fontsize=8)
        ax.set_title(title)
        ax.grid(axis='x', alpha=.2)
        ax.set_yticks(range(len(groups)), [g.replace('attribute:', '') for g in groups])
    axes[0].invert_yaxis()
    fig.suptitle(scope_label+' — all 23 registered groups\nSource-cluster 95% percentile CIs; not simultaneous intervals', fontsize=13)
    fig.savefig(destination / 'selected-group-intervals.png', dpi=160)
    return [destination / 'selected-pareto.png', destination / 'selected-group-intervals.png']
