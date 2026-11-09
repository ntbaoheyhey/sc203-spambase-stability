"""Render completed validation-trial findings without choosing a final method."""
from common import *


def main():
    source = OUT / 'completed-validation-analysis'
    verified = read(source / 'result.json')
    if verified['status'] != 'PASS' or any(artifact(p['path']) != p for p in verified['outputs']):
        raise RuntimeError('Verified complete-trial evidence required')
    if verified['counts'] != dict(allocated=150, per_fold=[30]*5, complete=148,
                                 failed=2, pending=0, real_trials=150, scope='official_val'):
        raise RuntimeError('Original completed trial accounting differs')
    ctx = launch('completed-validation-report', __file__, device='cpu-report',
                 parameters=dict(new_trials=0, new_metric_calls=0, new_gpu_hours=0,
                                 changes_final_selection=False, test_results=False))
    dest = OUT / 'completed-validation-report'
    dest.mkdir()
    put(dest / 'intent.json', dict(utc=now(), evidence=artifact(source/'result.json'),
                                  parameters=ctx['parameters']))
    importance = read(source / 'importance.json')
    outer = read(source / 'outer-procedure.json')
    pooled = outer['pooled']
    lines = ['# Completed validation trials: importance and outer-fold procedure', '',
        'Verified on 2026-11-09. All 150 original allocations are resolved: 148 complete, '
        'two original failures, 30 slots in each of five source folds. All five outer '
        'evaluations are complete. The fixed-union final candidate comparison remains '
        'active; no final selection, freeze or selected-test result is reported here.', '',
        'The outer selection procedure improves pooled mel-SSIM and PQ, but **fails '
        'the pooled validation target guard for compression**. Three of five outer '
        'folds satisfy all validation feasibility constraints. This is an evaluation '
        'of five fold-specific choices, not one fixed B1 method or a test-set win.', '',
        '## Source-held-out results', '',
        '| Fold / seed | Sources / samples | Choice from inner CV | Delta mel-SSIM | Delta PQ | KL x1000 | Mean target worsening | Feasible |',
        '|---|---:|---|---:|---:|---:|---:|---|']
    for f in outer['folds']:
        s = f['summary']; c = f['choice']['config']
        recipe = f"{c['transfer']}; alpha {c['alpha']:.6f}; time/frequency {c['time_width']}/{c['frequency_width']}; clamp {c['clamp_factor']}"
        lines.append(f"| {f['fold']} / {f['seed']} | {s['sources']} / {s['samples']} | {recipe} | {s['delta_ssim']:+.6f} | {s['delta_pq']:+.6f} | {1000*s['kl']:.6f} | {s['guard']['average_normalized_deterioration']:.6f} | {'YES' if s['feasible'] else 'NO'} |")
    lines += ['', f"Pooled 72 samples from 64 sources: mel-SSIM {pooled['ssim']:.6f} "
        f"versus S {pooled['ssim']-pooled['delta_ssim']:.6f} (delta {pooled['delta_ssim']:+.6f}); "
        f"PQ {pooled['pq']:.6f} versus {pooled['pq']-pooled['delta_pq']:.6f} "
        f"(delta {pooled['delta_pq']:+.6f}); KL x1000 {1000*pooled['kl']:.6f} "
        f"versus {1000*pooled['baseline_kl']:.6f}.", '',
        f"Mean normalized target worsening is {pooled['guard']['average_normalized_deterioration']:.6f} "
        '(limit 0.02), but compression is 0.084533 (limit 0.05; 28 samples, 27 sources). '
        'Folds 0 and 3 also violate their KL and mean target-guard limits. '
        'Small attribute groups remain reported even when below the per-attribute eligibility threshold.', '',
        '| Across five folds | Unweighted mean | Sample variance | Sample SD |',
        '|---|---:|---:|---:|']
    for key, v in outer['across_fold_variation'].items():
        lines.append(f"| {key} | {v['mean']:.9f} | {v['sample_variance']:.9g} | {v['sample_std']:.9f} |")
    lines += ['', 'Pooled results weight samples; the table above weights the five folds equally. '
        'SD is descriptive fold variation, not a confidence interval. Seed and outer '
        'fold are confounded by the preregistered assignment; this does not isolate seed effects.', '',
        '## Hyperparameter importance (TA2)', '',
        'Both estimators computed successfully in all five studies. Each uses all completed '
        'trials, including infeasible trials, and the recorded inner-CV mel-SSIM objective. '
        'These importances do not measure importance for satisfying PQ/KL/target guards. '
        'Feasible completed-trial counts by fold are 18/28, 20/30, 20/30, 19/30 and 20/30. '
        'Raw importances and Optuna ExperimentalWarning categories remain in the evidence.', '',
        '| Parameter | fANOVA mean +/- fold SD | PED-ANOVA mean +/- fold SD |',
        '|---|---:|---:|']
    keys = ['alpha', 'transfer', 'time_width', 'frequency_width', 'clamp_factor']
    for key in keys:
        a = importance['importance_variation']['fanova']['parameters'][key]
        b = importance['importance_variation']['ped_anova']['parameters'][key]
        lines.append(f"| {key} | {a['mean']:.6f} +/- {a['sample_std']:.6f} | {b['mean']:.6f} +/- {b['sample_std']:.6f} |")
    lines += ['', 'Alpha has the largest mean importance in both estimators. The transfer '
        'choice has substantial fANOVA importance; PED-ANOVA gives a different ranking '
        'among the remaining knobs. Thirty allocations per fold and adaptive sampling '
        'limit ranking stability. No search range, trial, candidate or final rule is changed '
        'in response to this analysis.', '',
        '![Validation hyperparameter importance](figures/validation_importance.png)', '',
        '## Coverage and provenance', '',
        'Selection uses only official-val: 72 examples from 64 source-disjoint sources, '
        '12 EQ/Dynamics labels, 64 T4 examples plus eight MPS variants. These sources '
        'were used by earlier project pilots, so they are not untouched external validation. '
        'Seven degradation labels are absent. Only compression meets the pooled '
        'per-attribute support threshold; all 12 observed labels are shown below.', '',
        '| Attribute | Samples / sources | Normalized worsening | Eligible for individual limit |',
        '|---|---:|---:|---|']
    for a in pooled['guard']['attributes']:
        if a['n']:
            lines.append(f"| {a['attribute']} | {a['n']} / {a['sources']} | {a['normalized_deterioration']:.6f} | {'YES' if a['eligible'] else 'NO'} |")
    lines += ['', 'Absent: ' + ', '.join(pooled['guard']['absent_attributes']) + '.', '',
        'The analysis cloned the complete hash-verified journal and its final snapshot '
        'into a separate local directory. The original journal constructor audited '
        'its chain, runtime, Optuna states and results; the unchanged importance module '
        'then ran on that copy. It acquired no live study lock and made zero suggestions '
        'or metric calls. All outer summaries reproduced exactly from their existing '
        'predictions; the complete original journal and evidence hashes stayed unchanged.', '',
        'The analysis environment matches the controller snapshot (Python 3.11.17, '
        'NumPy 2.1.3, Optuna 4.5.0). Audio metrics remain from the canonical scoring '
        'worker (NumPy 1.26.4); no audio was rescored. These supplemental files do not '
        'replace the official controller output required by the future freeze. '
        'When final comparison completes, compare its official importance to this '
        'snapshot before claiming the same study analysis.', '',
        'Evidence: `outputs/v16_20261108T162135Z/completed-validation-analysis/` '
        '(intent, result, importance, outer-procedure) and '
        '`completed-validation-report/` under the same output root. '
        'Full fixed B1 test statistics, final validation selection and any frozen test '
        'remain separate unfinished work.']
    document = DOCS / 'WS5_COMPLETED_TRIAL_ANALYSIS.md'
    if document.exists():
        raise RuntimeError('Do not overwrite an existing report silently')
    document.write_text('\n'.join(lines) + '\n')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False})
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.5), sharey=True)
    labels = ['Alpha', 'Transfer', 'Time smoothing', 'Frequency smoothing', 'Clamp']
    for ax, method, title, color in zip(axes, ['fanova','ped_anova'], ['fANOVA','PED-ANOVA'], ['#276479','#9a5f36']):
        data = importance['importance_variation'][method]['parameters']
        means = [data[k]['mean'] for k in keys]; errors = [data[k]['sample_std'] for k in keys]
        ax.barh(range(5), means, color=color, alpha=.9)
        ax.errorbar(means, range(5), xerr=errors, fmt='none', ecolor='#30343b', capsize=4)
        ax.set_yticks(range(5), labels); ax.set_xlim(-.06, .93)
        ax.set_title(title); ax.set_xlabel('Normalized importance (mean +/- fold SD)')
        ax.grid(axis='x', alpha=.15); ax.set_axisbelow(True)
    axes[0].invert_yaxis()
    fig.suptitle('Completed official-validation trials: 148 complete / 150 allocated', fontsize=13, y=.97)
    fig.text(.5, .025, 'Five source folds; SD is not a confidence interval. Fidelity objective includes infeasible trials.', ha='center', fontsize=9)
    fig.tight_layout(rect=[0,.06,1,.92])
    png = DOCS / 'figures/validation_importance.png'
    svg = png.with_suffix('.svg')
    fig.savefig(png, dpi=170); fig.savefig(svg); plt.close(fig)
    result = dict(utc=now(), status='RENDERED_PENDING_VISUAL_AND_SOURCE_REVIEW',
        evidence=artifact(source/'result.json'), outputs=[artifact(p) for p in (document,png,svg)],
        new_trials=0, new_metric_calls=0, new_gpu_hours=0)
    put(dest/'result.json', result)
    record(ctx, 'v16_completed_validation_report', [dest/'intent.json',dest/'result.json'],
           status=result['status'], split='official_val')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
