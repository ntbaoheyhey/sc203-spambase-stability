"""Post-result diagnostics of complete outer predictions; no new selection."""
from common import *
from collections import Counter
import statistics


def main():
    from analyze_completed_validation import load_index
    from b1_selection_cv import summarize_predictions
    from target_guard import ATTRIBUTES
    original = OUT/'completed-validation-analysis'
    previous = read(original/'result.json')
    if previous['status'] != 'PASS':
        raise RuntimeError('Complete reviewed validation procedure required')
    previous_intent = read(original/'intent.json')
    for pin in previous['outputs'] + previous_intent['inputs'] + previous_intent['sources']:
        if artifact(pin['path']) != pin:
            raise RuntimeError('Complete validation input or output changed')
    study = OUT/'local-only/b1-official-validation/study'
    journal = study/'journal/events.jsonl'
    events = [json.loads(line) for line in journal.read_text().splitlines()]
    spec = events[-1]['spec']['specification_hash']
    outer = [load_index(study, f'outer-{f}-result.json', spec) for f in range(5)]
    rows = []
    for fold, (value, _) in enumerate(outer):
        predictions = value['evaluation']['predictions']
        if any(p['fold'] != fold for p in predictions):
            raise RuntimeError('Outer-fold identity mismatch')
        rows += predictions
    pooled = summarize_predictions(rows, include_clip=True)
    if pooled != read(original/'outer-procedure.json')['pooled']:
        raise RuntimeError('Full outer summary does not reproduce exactly')
    pins = [artifact(original/'result.json'),artifact(original/'outer-procedure.json'),artifact(journal)]
    pins += [pin for _, pair in outer for pin in pair]
    sources = [artifact('scripts/v16/'+name+'.py') for name in
               ('diagnose_outer_validation','analyze_completed_validation','b1_selection_cv','target_guard')]
    ctx = launch('outer-validation-diagnostic', __file__, device='cpu-statistics',
        parameters=dict(post_result=True, scope='official_val', new_metric_calls=0,
            new_trials=0, new_gpu_hours=0, selects_configuration=False,
            reads_test_scores=False, adjusts_routes_or_normalizers=False))
    dest = OUT/'outer-validation-diagnostic'; dest.mkdir()
    put(dest/'intent.json', dict(utc=now(), inputs=pins, sources=sources, parameters=ctx['parameters']))
    groups = []
    for attr in ATTRIBUTES:
        subset = [r for r in rows if attr in r['attributes']]
        if not subset:
            groups.append(dict(attribute=attr, samples=0, sources=0, status='ABSENT'))
            continue
        summary = summarize_predictions(subset, include_clip=True)
        signed = [(r['candidate']['errors'][attr]-r['baseline']['errors'][attr])/
                  r['fitting_denominators'][attr] for r in subset]
        guard = next(x for x in summary['guard']['attributes'] if x['attribute']==attr)
        groups.append(dict(attribute=attr, samples=len(subset),
            sources=len({r['source_id'] for r in subset}), status='OBSERVED',
            summary=summary, target_guard=guard,
            signed_normalized_mean=statistics.mean(signed),
            worsened_samples=sum(x>0 for x in signed), improved_samples=sum(x<0 for x in signed),
            equal_samples=sum(x==0 for x in signed),
            branches=dict(Counter(r['branch'] for r in subset))))
    compression = []
    for fold in range(5):
        subset = [r for r in rows if r['fold']==fold and 'comp' in r['attributes']]
        signed = [(r['candidate']['errors']['comp']-r['baseline']['errors']['comp'])/
                  r['fitting_denominators']['comp'] for r in subset]
        compression.append(dict(fold=fold, samples=len(subset),
            sources=len({r['source_id'] for r in subset}),
            signed_normalized_mean=statistics.mean(signed),
            contribution_to_pooled_signed_mean=sum(signed)/sum('comp' in r['attributes'] for r in rows),
            mean_candidate_error=statistics.mean(r['candidate']['errors']['comp'] for r in subset),
            mean_baseline_error=statistics.mean(r['baseline']['errors']['comp'] for r in subset),
            fitting_denominators=sorted({r['fitting_denominators']['comp'] for r in subset}),
            worsened_samples=sum(x>0 for x in signed), improved_samples=sum(x<0 for x in signed),
            equal_samples=sum(x==0 for x in signed),
            branches=dict(Counter(r['branch'] for r in subset))))
    if abs(sum(x['contribution_to_pooled_signed_mean'] for x in compression) -
           next(g['signed_normalized_mean'] for g in groups if g['attribute']=='comp')) > 1e-12:
        raise RuntimeError('Compression contributions do not add to pooled value')
    if any(artifact(p['path']) != p for p in pins+sources):
        raise RuntimeError('Input changed during read-only diagnostic')
    summary = dict(utc=now(), scope='official_val', samples=len(rows),
        sources=len({r['source_id'] for r in rows}), groups=groups,
        compression_by_fold=compression, pooled=pooled,
        post_result_exploratory=True, new_metric_calls=0,new_trials=0,new_gpu_hours=0,
        no_selection_changed=True,
        limitations=['Fold choices and normalization were fitted on their own training sources.',
            'Fold and seed are confounded; fold differences do not isolate a parameter effect.',
            'Small label groups and previous pilot exposure limit external generalization.',
            'Raw signed deltas may cancel; the locked guard takes the positive part after each attribute mean.',
            'No subgroup determines a new route, threshold, candidate exclusion or stopping rule.'])
    put(dest/'summary.json',summary)
    text = '''# Outer-validation breakdowns — post-result diagnostic

This report uses all 72 completed outer predictions from 64 official-val
sources. It reads no test scores and makes no new model calls, trial allocations,
routes, normalizers or selection decisions. The full pooled summary reproduces
the earlier completed-validation report exactly. This is an exploratory
diagnosis of a five-fold selection procedure, not a fixed-method test result.

All 19 degradation labels are listed, including the seven absent labels.
Each sample retains its original fitting-only denominator. Signed normalized
error change can be negative; the locked guard takes the positive part only
after averaging within an attribute. Small groups do not establish reliable
generalization. Point estimates below have no new inferential significance claim.

| Label | Samples/sources | Δmel-SSIM | ΔPQ | KL ×1000: choice / S | Signed normalized error change | Locked attribute guard | Individual guard eligible |
|---|---:|---:|---:|---|---:|---:|---|
'''
    for g in groups:
        a=g['attribute']
        if g['status']=='ABSENT':
            text+=f'| {a} | 0/0 | — | — | — | — | — | NO: absent |\n'
        else:
            s=g['summary']; guard=g['target_guard']
            text+=(f"| {a} | {g['samples']}/{g['sources']} | {s['delta_ssim']:+.6f} | {s['delta_pq']:+.6f} | "
                   f"{s['kl']*1000:.6f} / {s['baseline_kl']*1000:.6f} | {g['signed_normalized_mean']:+.6f} | "
                   f"{guard['normalized_deterioration']:.6f} | {'YES' if guard['eligible'] else 'NO: sparse'} |\n")
    text+='''
## Compression accounting across every outer fold

The five signed contributions add to the pooled compression change. A negative
contribution offsets positive change under the original definition; the guard
is not the mean of per-sample or per-fold positive parts. No fold is removed.
These groups contain different sources and fold-specific choices, so this is
accounting, not causal evidence about alpha, smoothing or routing.

| Fold | Samples/sources | Choice branches | Mean target error: choice / S | Fitting denominator | Signed mean | Contribution to pooled mean | Worse/better/equal samples |
|---|---:|---|---|---:|---:|---:|---|
'''
    for g in compression:
        text+=(f"| {g['fold']} | {g['samples']}/{g['sources']} | {g['branches']} | "
               f"{g['mean_candidate_error']:.6f} / {g['mean_baseline_error']:.6f} | "
               f"{', '.join(f'{v:.6f}' for v in g['fitting_denominators'])} | "
               f"{g['signed_normalized_mean']:+.6f} | {g['contribution_to_pooled_signed_mean']:+.6f} | "
               f"{g['worsened_samples']}/{g['improved_samples']}/{g['equal_samples']} |\n")
    text+='''
The original pooled procedure still fails the compression guard, 0.084533 >
0.05, despite passing its mean guard and having positive fidelity/PQ deltas.
The final fixed-union validation comparison remains the only route to a final
configuration. This diagnostic neither overrides it nor authorizes a freeze.

Evidence: `outputs/v16_20261108T162135Z/outer-validation-diagnostic/` and
`WS5_COMPLETED_TRIAL_ANALYSIS.md`. All source hashes were checked before and
after calculation; the original controllers and journal were untouched.
'''
    doc=DOCS/'WS5_OUTER_BREAKDOWNS.md'
    with doc.open('x') as stream: stream.write(text)
    result=dict(utc=now(),status='COMPLETE_PENDING_SOURCE_REVIEW',
        outputs=[artifact(dest/'summary.json'),artifact(doc)],
        pooled_summary_exact=True,original_inputs_unchanged=True,
        new_metric_calls=0,new_trials=0,new_gpu_hours=0)
    put(dest/'result.json',result)
    record(ctx,'v16_outer_validation_diagnostic',[dest/'intent.json',dest/'result.json'],
        status=result['status'],split='official_val')
    print(json.dumps(result))


if __name__=='__main__': main()
