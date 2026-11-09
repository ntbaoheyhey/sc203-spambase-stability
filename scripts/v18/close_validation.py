"""Report, preregister and freeze completed v18 validation; no test scorer."""
import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess

from common import OUT, artifact, now, read, stop
from b1_val_score_cache import hash_value
from b1_selection_finalization import validate_final
from comp_audit import STUDY, index

ROOT=OUT/'b1-official-validation'
DOCS=Path('docs/v16')


def committed(path):
    path=Path(path);raw=path.read_bytes()
    assert raw==subprocess.check_output(['git','show','HEAD:'+str(path)])
    assert raw==subprocess.check_output(['git','show',':'+str(path)])
    return dict(**artifact(path),commit=subprocess.check_output(['git','log','-1','--format=%H','--',str(path)],text=True).strip())


def fresh(path,value):
    with Path(path).open('x') as f:
        f.write(value if isinstance(value,str) else json.dumps(value,indent=2,allow_nan=False)+'\n')


def evidence():
    stop()
    summary=read(ROOT/'selection.json');importance=read(ROOT/'importance.json')
    binding=read(ROOT/'binding.json');continuation=read(OUT/'v18/validation-completion-recovery/result.json')
    assert summary['evaluated']==147 and summary['unavailable']==3
    assert summary['counts']['complete']==148 and summary['counts']['failed']==2
    assert continuation['status']=='SELECTION_COMPLETE_PENDING_RETENTION_AND_FREEZE'
    assert continuation['new_allocations']==continuation['new_metrics']==0 and not continuation['selected_test_scored']
    assert artifact(continuation['original_failure']['path'])==continuation['original_failure']
    assert continuation['selection']==artifact(ROOT/'selection.json')
    assert continuation['importance']==artifact(ROOT/'importance.json')
    assert importance['counts']==summary['counts']
    diagnosis=read(OUT/'v18/comp-audit-v2/verdict.json')
    assert diagnosis['verdict']=='NO_MEASUREMENT_BUG_FOUND_REAL_EFFECT'
    assert diagnosis['cstar_label']=='EXPLORATORY' and not diagnosis['measurement_code_changed']
    assert artifact(STUDY/'journal/events.jsonl')==read(OUT/'v18/state-check.json')['journal']
    assert not (OUT/'b1-selected-test').exists() and not (OUT/'local-only/b1-selected-test').exists()
    chosen=validate_final(summary,summary['counts'],binding['rows'])
    return summary,importance,binding,chosen


def report():
    s,importance,binding,chosen=evidence()
    previous=read(OUT/'completed-validation-analysis/importance.json')
    outer=read(OUT/'completed-validation-analysis/outer-procedure.json')
    events=[json.loads(line) for line in (STUDY/'journal/events.jsonl').read_text().splitlines()]
    slots={e['details']['slot_id']:e['details'] for e in events if 'slot_id' in e['details']}
    final=[index(p.name) for p in sorted(STUDY.glob('final-*.json')) if len(p.stem)==70]
    assert len(final)==150
    winner=next((r for r in final if chosen and r['config']==chosen['config']),None)
    if chosen:
        assert winner['status']=='EVALUATED' and winner['evaluation']['summary']==s['validation_summary']
    text='''# v18 final validation comparison and selection

The original 150 trial slots are resolved: 148 COMPLETE + 2 FAIL, with 30 per
source fold. The fixed final union has 147 EVALUATED + 3 UNAVAILABLE under the
explicit user amendment. No new Optuna suggestions, repeat lost calls or test
dependent selection occurred. The final comparison does not append trial events.
See V18_STATE_CHECK.md for the journal audit and the 112-to-124 timeline.

## Lost requests and missingness

| Original slot | Inner status | Missing sample / branch | Final status | Cause |
|---|---|---|---|---|
| 0 | FAIL | 1879522_deg3 / B1-C | UNAVAILABLE | Attempt 0001 storage guard interrupted persistence; stale fixed-category reservation double-charged concurrent growth. |
| 4 | FAIL | 1322093_deg1 / B1-0 | UNAVAILABLE | Attempt 0002 second capacity guard refusal; original incompressible whole-campaign reservation exceeded available margin before realized savings were credited. |
| 37 | COMPLETE | 1558414_deg2 / B1-0 | UNAVAILABLE | Attempt 0008 user STOP arrived 0.947 s after durable metric intent and before persisted result. |

Each request has an intent but no result/complete marker. Retained render bytes
or other samples cannot establish the missing result, so repeating the call would
break the unconditional no-repeat rule. No value is imputed. Slots 0 and 4 have
no completed inner-CV objective or completed inner-fold evaluation artifact:
their position in a top region is **not assessable**, not assumed poor. Their
partial per-file metrics do not constitute a comparable fold score.
'''
    slot=slots[37];pool=[x for x in slots.values() if x['fold']==slot['fold'] and x['status']=='COMPLETE']
    rank=1+sum(x['result']['objective']>slot['result']['objective'] for x in pool)
    text+=f"\nSlot 37 ranks {rank}/{len(pool)} by its original fold-1 completed inner-CV SSIM objective ({slot['result']['objective']:.9f}); it is outside that fold's top quartile and is infeasible. This rank is descriptive only, never a reason for exclusion. Its lost final score remains unknown.\n"
    for k in (0,4,37):text+=f"\n- Slot {k}: config `{json.dumps(slots[k]['config'],sort_keys=True)}`; SHA256 `{slots[k]['config_sha256']}`.\n"
    text+='\nExact intent/render pins and recovery evidence are in validation-final-availability-audit/result.json, validation-budget-interruption-recovery/, validation-second-budget-recovery-v2/, and v18/state-check.json under the output root. The approved third request is documented in V18_FINAL_AVAILABILITY_AMENDMENT.md. Missingness may affect selection; no unbiased missing-data claim is made.\n\n## Selected method\n\n'
    if chosen:
        text+=f"C*: `{json.dumps(chosen['config'],sort_keys=True)}`. Config SHA256 `{hash_value(chosen['config'])}`. Label: **EXPLORATORY**. Candidate evidence SHA256 `{hash_value(winner)}` (canonical content hash, without file newline).\n\n"
        text+='The controller uses the unchanged feasible maximum-mel-SSIM rule and tie order. Validation after selection is optimistic; the outer-CV procedure estimate is the honest selection-procedure estimate, although this validation cohort had prior pilot exposure. The outer estimate evaluates five fold-specific choices, not C* itself.\n\n| Quantity | Selected validation (optimistic) | Outer CV (procedure estimate) |\n|---|---:|---:|\n'
        for k in ('ssim','delta_ssim','pq','delta_pq','kl','baseline_kl'):
            scale=1000 if k in ('kl','baseline_kl') else 1
            text+=f"| {k}{' x1000' if scale==1000 else ''} | {s['validation_summary'][k]*scale:.9f} | {outer['pooled'][k]*scale:.9f} |\n"
        for label,fn in [('Mean target guard',lambda v:v['guard']['average_normalized_deterioration']),('Compression guard',lambda v:next(a['normalized_deterioration'] for a in v['guard']['attributes'] if a['attribute']=='comp'))]:
            text+=f"| {label} | {fn(s['validation_summary']):.9f} | {fn(outer['pooled']):.9f} |\n"
        text+=f"| Feasible | {s['validation_summary']['feasible']} | {outer['pooled']['feasible']} |\n"
        text+='\nAll observed attributes, with unchanged fitting-only normalization:\n\n| Label | n / sources | Selected guard | Outer guard | Eligible per-label guard |\n|---|---:|---:|---:|---|\n'
        om={r['attribute']:r for r in outer['pooled']['guard']['attributes']}
        for r in s['validation_summary']['guard']['attributes']:
            if r['n']:
                text+=f"| {r['attribute']} | {r['n']} / {r['sources']} | {r['normalized_deterioration']:.9f} | {om[r['attribute']]['normalized_deterioration']:.9f} | {r['eligible']} |\n"
        text+='\nFrozen full-validation fitting details:\n\n```json\n'+json.dumps(chosen,indent=2)+'\n```\n'
    else:text+='**NO_NONTRIVIAL_SELECTION**. No C* preregistration, freeze or test scoring is created. Proceed only to fixed-B1 analysis after this report is committed.\n'
    text+='\nSeven validation-absent labels: **small, big, mix, real, volume, stereo, clip**. They remain a separate test stratum; no validation normalizer is invented for them. Smaller observed groups remain reported even when below the 10-sample/5-source guard threshold.\n\n## Official importance\n\n'
    text+=f"Official importance is {'exactly identical' if importance==previous else 'different (see machine comparison receipt)'} to the completed-trial snapshot in WS5_COMPLETED_TRIAL_ANALYSIS.md. Both estimators use all completed trials, including infeasible ones, and the original inner-CV SSIM objective. Importance for fidelity does not establish importance for satisfying constraints.\n\n| Parameter | fANOVA mean ± SD | PED-ANOVA mean ± SD |\n|---|---:|---:|\n"
    for parameter in ('transfer','alpha','time_width','frequency_width','clamp_factor'):
        vals=[]
        for method in ('fanova','ped_anova'):
            v=importance['importance_variation'][method]['parameters'][parameter]
            vals.append(f"{v['mean']:.6f} ± {v['sample_std']:.6f}")
        text+='| '+parameter+' | '+' | '.join(vals)+' |\n'
    text+='\nThe fold/seed variation is confounded; 30 allocations per fold limit stability. The complete official fold estimates, raw importances, warnings, counts and feasible counts are retained in b1-official-validation/importance.json.\n\n## Outcome and evidence\n\nV18_COMP_GUARD_DIAGNOSIS.md finds no measurement bug using guard-independent synthetic controls, metadata/hash checks, and all 28 validation compression samples. Keep the original outer-CV guard failure; C* is exploratory. No threshold, search-space, route rule, seed, fold, KL/PQ/lag amendment or 1e-6 tolerance changed. No B1 test metric was opened before this report; no C* test score exists. No GPU work occurred.\n'
    fresh(DOCS/'V18_FINAL_COMPARISON.md',text)
    fresh(OUT/'v18/final-comparison-report.json',dict(utc=now(),status='PASS',selected=chosen,
        config_sha256=hash_value(chosen['config']) if chosen else None,importance_exact_match=importance==previous,
        slot37_rank=rank,slot37_rank_population=len(pool),label='EXPLORATORY',
        report=artifact(DOCS/'V18_FINAL_COMPARISON.md'),selection=artifact(ROOT/'selection.json'),importance=artifact(ROOT/'importance.json')))


def prereg():
    s,importance,binding,chosen=evidence();assert chosen
    prior=[committed(DOCS/name) for name in ('V18_FINAL_COMPARISON.md','V18_COMP_GUARD_DIAGNOSIS.md','V18_FINAL_AVAILABILITY_AMENDMENT.md')]
    selection=committed(ROOT/'selection.json');env=read(LOCAL_RUNTIME)
    source_pins=binding['sources']+[artifact(p) for p in (
        'scripts/v18/close_validation.py','scripts/v16/b1_selected_transfer.py',
        'scripts/v16/b1_selected_execution.py','scripts/v16/b1_selected_contract.py',
        'scripts/v16/b1_selected_rules.py')]
    for pin in source_pins:
        assert artifact(pin['path'])==pin
        committed(pin['path'])
    environment={k:env[k] for k in ('runtime','packages','model')}
    text=f'''# v18 C* locked preregistration

UTC {now()}. Frozen after full validation comparison and diagnosis, before any
fixed-B1 S2 metric output was read. This registration does not authorize C* test scoring.

Hypothesis: **C* beats SonicMaster on all 7 locked win criteria, including the
compression guard on test.** Status: **EXPLORATORY**; the outer-CV procedure
failed the compression guard and the independent audit found no measurement bug.

C* config SHA256: `{hash_value(chosen['config'])}`.

```json
{json.dumps(chosen,indent=2)}
```

Use the existing canonical Mac CPU runtime, identical common support, original
relative timing, PCM16 export and upstream metrics. Preserve all scientific
bindings and the approved KL/PQ/lag amendment. No Kaggle or GPU scoring is allowed.
The canonical-JSON environment SHA256 is `{hash_value(environment)}`. Exact
environment and source pins are registered below and will also be bound by
FROZEN_SELECTION_v18.json, including selection, fitting sources, routes and
validation denominators.

```json
{json.dumps(dict(environment=environment,implementations=source_pins),indent=2)}
```

The analysis retains 23 groups (All, Single/Double/Triple, 19 degradation labels),
1000 source-cluster resamples, seed 20261108, the locked Holm family of 4600 slots,
and the approved KL/PQ/lag interpretation. All original seven criteria apply:

1. SSIM delta versus S has source-bootstrap 95% CI lower bound > 0.
2. PQ delta versus S is >= -0.10; report its CI.
3. KL <= 1.05 times S KL.
4. Beat X and blend 0.5 on at least one CI-supported fidelity metric among SSIM, MR-STFT, LSD.
5. Show every locked group and degradation type without selective reporting.
6. Mean normalized target worsening <= 0.02 and each supported attribute <= 0.05 (>=10 samples, >=5 sources); canonical clip is included under the existing unification evidence.
7. Beat residual lambda=1 on SSIM or target guard without losing on the other.

Small, big, mix, real, volume, stereo and clip are a separately reported
validation-absent stratum. They have no valid frozen validation normalizers;
report unresolved normalized guards and raw absolute errors, without inventing
denominators or importing test normalizers to pass the selected-method guard.
The original route rule applies: unseen, ambiguous and unsupported labels use S
when transfer is route. No test-dependent routing or threshold change is allowed.

The outer-CV compression guard history, every fold and all 12 observed labels
are retained in V18_FINAL_COMPARISON.md and WS5_COMPLETED_TRIAL_ANALYSIS.md.
Only 3/5 outer folds were feasible and the pooled comp guard exceeded 0.05.
Post-selection validation is optimistic, and this cohort had earlier pilot exposure.
The 150 slots remain 148 COMPLETE + 2 FAIL; final coverage is 147 evaluated plus
the three explicitly approved unavailable configurations, without imputation.

Interpretation: all seven criteria passing can be called confirmatory for C*
only if confirmatory-eligible. This C* is exploratory, so all seven passing is
**exploratory pass**. Any failed or unresolved criterion is reported as is and
does not become a win. The fixed-B1 S2 verdict is a separate confirmatory analysis.

No C* test scoring occurs until separate explicit user approval after this lock.
At most one authorized C* test pass; never repeat a request with an existing intent.

Selection commit: `{selection['commit']}`. Prior document commits:
{json.dumps(prior,indent=2)}
'''
    fresh(DOCS/'PREREG_v18_CSTAR.md',text)


LOCAL_RUNTIME=OUT/'local-only/b1-official-validation/execution/binding.json'


def freeze():
    s,importance,binding,chosen=evidence();assert chosen
    prereg_pin=committed(DOCS/'PREREG_v18_CSTAR.md')
    report_pin=committed(DOCS/'V18_FINAL_COMPARISON.md')
    retention,retention_pin=read(ROOT/'selected-retention/result.json'),committed(ROOT/'selected-retention/result.json')
    assert retention['status']=='RETAINED_PENDING_COMMITTED_FREEZE' and retention['chosen']==chosen
    assert retention['new_metrics']==retention['new_trials']==0 and len(retention['retained'])==72
    assert retention['selection']==artifact(ROOT/'selection.json') and retention['importance']==artifact(ROOT/'importance.json')
    for row in retention['retained']:
        assert artifact(row['receipt']['path'])==row['receipt']
        r=read(row['receipt']['path'])
        for k in ('original_render','audio','floats'):assert artifact(r[k]['path'])==r[k]
        f=read(r['floats']['path']);assert artifact(f['archive']['path'])==f['archive']
    env=read(LOCAL_RUNTIME)
    free=shutil.disk_usage('.').free;required=(36+15)*2**30
    assert free>=required
    sources=binding['sources']+[artifact(p) for p in ('scripts/v18/close_validation.py',
        'scripts/v16/b1_selected_transfer.py','scripts/v16/b1_selected_execution.py',
        'scripts/v16/b1_selected_contract.py','scripts/v16/b1_selected_rules.py')]
    for pin in sources:
        assert artifact(pin['path'])==pin
        committed(pin['path'])
    result=dict(schema=18,status='FROZEN_SELECTION_REQUIRES_USER_TEST_APPROVAL',utc=now(),
        scope='official_val_selection_then_official_test',**chosen,
        config_sha256=hash_value(chosen['config']),scientific_label='EXPLORATORY',
        preregistration=prereg_pin,selection_report=report_pin,retention_result=retention_pin,
        selection_result=committed(ROOT/'selection.json'),importance_result=committed(ROOT/'importance.json'),
        validation_binding=committed(ROOT/'binding.json'),validation_runtime=committed(ROOT/'runtime.json'),
        environment=dict(runtime=env['runtime'],packages=env['packages'],model=env['model']),
        implementations=sources,validation_counts=s['counts'],unavailable_slots=[0,4,37],
        continuation=committed(OUT/'v18/validation-continuation/result.json'),
        completion_recovery=committed(OUT/'v18/validation-completion-recovery/result.json'),
        test_plan_identity=retention['test_plan_identity'],test_samples=1400,test_sources=200,
        common_support_frames=1320960,selected_test_passes=1,selected_test_scored=False,
        explicit_user_test_approval_required=True,test_dependent_selection=False,
        storage_preflight=dict(utc=now(),free_bytes=free,selected_test_limit_bytes=36*2**30,
            headroom_bytes=15*2**30,required_free_bytes=required,status='PASS',reservation=False),
        future_executor_note='The legacy v16 executor is intentionally not launched by this v18 freeze; an approved pass must bind this exact v18 artifact and preserve once-only registries.')
    fresh('FROZEN_SELECTION_v18.json',result)
    fresh(OUT/'v18/pre-s2-access-attestation.json',dict(utc=now(),
        attestation='No fixed-B1 S2 or per-sample test metric output read in v18 before preregistration/freeze; this is agent attestation, not an OS access audit.',
        preregistration=prereg_pin,freeze=artifact('FROZEN_SELECTION_v18.json'),
        cstar_test_scored=False,s2_results_blinded=True))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['report','prereg','freeze']);args=parser.parse_args()
    globals()[args.stage]()
    print(json.dumps(dict(status='CREATED_PENDING_COMMIT',stage=args.stage)))
