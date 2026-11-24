"""Official-validation adapter; inherited arithmetic retained without modifying live WS3 dependencies.

The original synthetic implementation remains unchanged and separately archived by Git.
"""
import math
import warnings
import numpy as np
import optuna
from b1_val_trial_journal import canonical, digest

PARAMETERS = ('transfer', 'alpha', 'time_width', 'frequency_width', 'clamp_factor')


def report_study(study, *, seed, allocated_slots):
    completed = [t for t in study.trials if t.state == optuna.trial.TrialState.COMPLETE]
    feasible = [t for t in completed if all(v <= 0 for v in t.user_attrs['constraint_values'])]
    report = dict(seed=seed, allocated_slots=allocated_slots, optuna_trials=len(study.trials),
        complete=len(completed), feasible=len(feasible),
        failed=sum(t.state == optuna.trial.TrialState.FAIL for t in study.trials),
        objective='held_out_mean_mel_SSIM', objective_population='all_complete_including_infeasible',
        constraints_are_not_the_importance_target=True,
        variable_parameters=[p for p in PARAMETERS if len({canonical(t.params[p]) for t in completed}) > 1],
        trial_values_sha256=digest(canonical([dict(number=t.number, config=t.params, objective=t.value,
            constraints=t.user_attrs['constraint_values']) for t in completed])))
    reason = None
    if len(completed) < 2:
        reason = 'FEWER_THAN_TWO_COMPLETE_TRIALS'
    elif any(t.value is None or not math.isfinite(t.value) for t in completed):
        reason = 'NONFINITE_OBJECTIVE'
    elif len({t.value for t in completed}) < 2:
        reason = 'CONSTANT_OBJECTIVE'
    elif not report['variable_parameters']:
        reason = 'CONSTANT_PARAMETERS'
    methods = [('fanova', lambda: optuna.importance.FanovaImportanceEvaluator(seed=seed)),
               ('ped_anova', lambda: optuna.importance.PedAnovaImportanceEvaluator())]
    for label, factory in methods:
        if reason:
            report[label] = dict(status='UNDEFINED', reason=reason, importance=None)
            continue
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            try:
                evaluator = factory()
                # Optuna's default normalize=True turns an all-zero vector into
                # a uniform ranking. Preserve the raw vector and call it undefined.
                raw = optuna.importance.get_param_importances(study, evaluator=evaluator,
                    params=list(PARAMETERS), normalize=False)
                total = sum(raw.values())
                if set(raw) != set(PARAMETERS) or any(not math.isfinite(v) or v < 0 for v in raw.values()):
                    raise ValueError('Incomplete or nonfinite importance output')
                if total <= 0:
                    outcome = dict(status='UNDEFINED', reason='ZERO_TOTAL_IMPORTANCE', importance=None, raw=raw)
                else:
                    outcome = dict(status='COMPUTED', importance={p: v/total for p,v in raw.items()}, raw=raw)
            except Exception as exc:
                # Only a type is exported: third-party exception text may contain
                # absolute paths. The exception remains an explicit failed estimate.
                outcome = dict(status='FAILED', error_type=type(exc).__name__, importance=None)
        report[label] = dict(outcome, warning_categories=sorted({w.category.__name__ for w in caught}))
    return report


def report_journal(journal):
    journal._audit()
    if journal.spec['scope'] != 'official_val':
        raise RuntimeError('Official validation journal required')
    from b1_val_protocol import require_plan
    require_plan()
    folds = [dict(fold=f, **report_study(study, seed=journal.spec['seeds'][f],
        allocated_slots=sum(s['fold'] == f for s in journal.state['slots'])))
        for f, study in enumerate(journal.state['studies'])]
    variation = {}
    for name in ('fanova', 'ped_anova'):
        available = [r for r in folds if r[name]['status'] == 'COMPUTED']
        variation[name] = dict(available_folds=[r['fold'] for r in available],
            missing_folds=[r['fold'] for r in folds if r[name]['status'] != 'COMPUTED'],
            parameters={p: dict(mean=float(np.mean([r[name]['importance'][p] for r in available])),
                sample_std=float(np.std([r[name]['importance'][p] for r in available], ddof=1))
                    if len(available) > 1 else None) for p in PARAMETERS} if available else None)
    return dict(scope='official_val', real_trials=journal.counts()['allocated'],
        counts=journal.counts(), folds=folds, importance_variation=variation,
        variation_confounds_seed_with_outer_fold=True, pooled_raw_objectives=False,
        routes_are_fitted_functions_not_scalar_knobs=True,
        limitations=['Thirty allocations per seed include failures; rankings may be unstable.',
            'Fidelity importance is not importance for a feasible method win.',
            'Unavailable estimators are retained, never replaced by zero or uniform rankings.'])
