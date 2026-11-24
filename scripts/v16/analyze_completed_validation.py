"""Analyze the resolved 150-slot snapshot without taking the live study lock.

This does not supply the official selection/importance files used by freezing.
The original controller still performs its complete final candidate comparison.
"""
from common import *
import statistics
import traceback


def load_index(study, name, specification_hash):
    path = study / name
    index = read(path)
    if index['specification_hash'] != specification_hash:
        raise RuntimeError('Outer evidence belongs to a different study')
    pin = index['artifact']
    if pin['name'] != pin['sha256'] + '.json':
        raise RuntimeError('Invalid content-addressed evidence name')
    target = study / 'artifacts' / pin['name']
    if sha(target) != pin['sha256']:
        raise RuntimeError('Outer evidence hash differs')
    return read(target), [artifact(path), artifact(target)]


def main():
    stop()
    from b1_val_protocol import LOCAL, ROOT
    from b1_val_controller import prepare
    from b1_official_controller import committed_source
    binding, folds = prepare()
    if binding != read(ROOT / 'binding.json'):
        raise RuntimeError('Original validation binding changed')
    study = LOCAL / 'study'
    journal_path = study / 'journal/events.jsonl'
    raw = journal_path.read_bytes()
    if not raw.endswith(b'\n'):
        raise RuntimeError('Incomplete journal line; no partial snapshot accepted')
    events = [json.loads(line) for line in raw.splitlines()]
    slots = {e['details']['slot_id']: e['details'] for e in events if 'slot_id' in e['details']}
    if (len(slots) != 150 or any(s['status'] not in ('COMPLETE', 'FAIL') for s in slots.values())
            or any(sum(s['fold'] == f for s in slots.values()) != 30 for f in range(5))):
        raise RuntimeError('All original 150 allocations must be resolved')
    latest = events[-1]
    snapshot = study / 'journal' / latest['snapshot']
    if snapshot.parent != study / 'journal' or sha(snapshot) != latest['snapshot_sha256']:
        raise RuntimeError('Invalid original snapshot hash or path')
    outer = [load_index(study, f'outer-{f}-result.json', latest['spec']['specification_hash'])
             for f in range(5)]
    pins = [artifact(journal_path), artifact(snapshot), artifact(ROOT / 'binding.json')]
    pins += [p for _, pair in outer for p in pair]
    sources = [committed_source('scripts/v16/' + name + '.py') for name in
               ('b1_val_trial_journal', 'b1_val_importance', 'b1_selection_cv')]
    dest = OUT / 'completed-validation-analysis'
    dest.mkdir()
    ctx = launch('completed-validation-analysis', __file__, device='cpu-statistics',
                 parameters=dict(new_trials=0, new_metric_calls=0, new_gpu_hours=0,
                     reads_test_scores=False, live_study_lock_acquired=False,
                     creates_official_selection=False, creates_freeze=False))
    put(dest / 'intent.json', dict(utc=now(), inputs=pins, sources=sources,
                                  parameters=ctx['parameters']))
    clone = OUT / 'local-only/completed-validation-analysis/journal'
    clone.mkdir(parents=True)
    # The existing constructor validates the entire chain and its final pickle.
    # Only this separate copy gets a lock; no live controller method is invoked.
    with (clone / 'events.jsonl').open('xb') as stream:
        stream.write(raw)
    with (clone / snapshot.name).open('xb') as stream:
        stream.write(snapshot.read_bytes())
    journal = None
    result = None
    try:
        from b1_val_trial_journal import TrialJournal
        from b1_val_importance import report_journal
        from b1_selection_cv import summarize_predictions
        journal = TrialJournal(clone, scope='official_val',
                               specification_hash=latest['spec']['specification_hash'])
        importance = report_journal(journal)
        if importance['counts'] != journal.counts() or importance['counts']['allocated'] != 150:
            raise RuntimeError('Importance snapshot counts differ')
        predictions = []
        summaries = []
        seen = set()
        for f, (value, _) in enumerate(outer):
            evaluation = value['evaluation']
            held = set(evaluation['held_out_sources'])
            if (value['scope'] != 'official_val' or value['choice']['fold'] != f
                    or held != set(folds[f]['held_out_sources']) or seen & held
                    or value['choice']['selection_uses_outer_scores']):
                raise RuntimeError('Outer procedure identity or source isolation differs')
            recomputed = summarize_predictions(evaluation['predictions'], include_clip=True)
            if recomputed != evaluation['summary']:
                raise RuntimeError('Stored outer summary differs from its predictions')
            seen |= held
            predictions += evaluation['predictions']
            summaries.append(dict(fold=f, seed=latest['spec']['seeds'][f],
                choice=value['choice'], summary=evaluation['summary']))
        if seen != {row['source_id'] for row in binding['rows']}:
            raise RuntimeError('Outer predictions do not cover the original validation sources')
        if {p['sample_id'] for p in predictions} != {row['sample_id'] for row in binding['rows']}:
            raise RuntimeError('Outer predictions do not cover the original validation samples')
        pooled = summarize_predictions(predictions, include_clip=True)
        variation = {k: dict(mean=statistics.mean(s['summary'][k] for s in summaries),
                             sample_variance=statistics.variance(s['summary'][k] for s in summaries),
                             sample_std=statistics.stdev(s['summary'][k] for s in summaries))
                     for k in ('ssim', 'delta_ssim', 'pq', 'delta_pq', 'kl')}
        if journal_path.read_bytes() != raw or (clone / 'events.jsonl').read_bytes() != raw:
            raise RuntimeError('Live or copied journal changed during read-only analysis')
        if any(artifact(p['path']) != p for p in pins + sources):
            raise RuntimeError('Bound input changed during analysis')
        put(dest / 'importance.json', importance)
        put(dest / 'outer-procedure.json', dict(scope='official_val', folds=summaries,
            pooled=pooled, across_fold_variation=variation,
            variation_confounds_seed_with_outer_fold=True,
            interpretation='Held-out selection-procedure evaluation, not a single fixed method',
            final_union_comparison_complete=False, independent_test_result=False))
        result = dict(utc=now(), status='PASS', counts=importance['counts'],
            outputs=[artifact(dest / name) for name in ('importance.json', 'outer-procedure.json')],
            journal_unchanged=True, original_journal=artifact(journal_path),
            original_controller_untouched=True, new_trials=0, new_metric_calls=0,
            new_gpu_hours=0, selected_configuration=None,
            limitation='Supplemental complete-trial analysis; official final selection still pending.')
    except BaseException as exc:
        result = dict(utc=now(), status='FAIL', error=redact(str(exc)),
                      traceback=redact(traceback.format_exc()), new_gpu_hours=0)
        raise
    finally:
        if journal is not None:
            journal.close()
        put(dest / 'result.json', result)
        record(ctx, 'v16_completed_validation_analysis',
               [dest / 'intent.json', dest / 'result.json'], status=result['status'], split='official_val')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
