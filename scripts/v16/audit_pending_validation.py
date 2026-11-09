"""Prove the interrupted slot can resume without replaying an ambiguous metric."""
from common import *
from b1_val_protocol import ROOT, LOCAL
from b1_val_controller import prepare
from b1_val_score_cache import hash_value


def main():
    stop()
    binding, folds = prepare()
    lock = (ROOT / '.controller.lock').open('a')
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    journal_lock = (LOCAL / 'study/journal/.lock').open('a')
    fcntl.flock(journal_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    dest = OUT / 'pending-slot7-preflight'
    dest.mkdir()
    ctx = launch('pending-slot7-preflight', __file__, device='metadata-audit',
                 parameters=dict(new_metrics=0, new_trials=0, new_gpu_hours=0))
    journal = LOCAL / 'study/journal/events.jsonl'
    jp = artifact(journal)
    events = [json.loads(x) for x in journal.read_text().splitlines()]
    last = events[-1]
    assert last['kind'] == 'TRIAL_INTENT' and last['details']['slot_id'] == 7
    slot = last['details']
    old = read(OUT / 'validation-second-budget-recovery-v2/result.json')['preserved_lost_intents']
    unfinished = [artifact(p) for p in (LOCAL / 'execution/metrics').glob('*/intent.json')
                  if not (p.parent / 'result.json').exists()]
    assert sorted(unfinished, key=lambda r: r['path']) == sorted(old, key=lambda r: r['path'])
    assert all(artifact(p['path']) == p for p in old)
    put(dest / 'intent.json', dict(utc=now(), journal=jp, binding=artifact(ROOT / 'binding.json'),
                                 previous_ambiguous_intents=old, slot_id=7))
    runtime = read(ROOT / 'runtime.json')['runtime']
    fitting = set(folds[slot['fold']]['fitting_sources'])
    rows = [r for r in binding['rows'] if r['source_id'] in fitting]
    records = []
    for row in rows:
        sid = row['sample_id']
        for branch in ('X', 'S', 'B1-0', 'B1-C'):
            resolved = 'S' if branch != 'X' and slot['config']['alpha'] == 0 else branch
            spec = dict(inputs={b: binding['input_pins'][sid][b] for b in ('X', 'V', 'S')},
                branch=resolved, runtime=hash_value(runtime),
                config=None if resolved in ('X', 'S') else dict(slot['config'], transfer=resolved))
            rp = LOCAL / 'execution/renders' / (hash_value(spec) + '.json')
            rec = dict(sample_id=sid, branch=branch)
            if not rp.exists():
                rec['status'] = 'NOT_RENDERED_NO_METRIC_LAUNCHED'
            else:
                rendered = read(rp)
                assert rendered['specification'] == spec
                request = dict(audio=rendered['pcm_sha256'], clean=binding['input_pins'][sid]['C'],
                               attributes=row['attributes'], runtime=hash_value(runtime))
                folder = LOCAL / 'execution/metrics' / hash_value(request)
                assert str(folder / 'intent.json') not in {p['path'] for p in old}
                result, done = folder / 'result.json', folder / 'complete.json'
                rec['render'] = artifact(rp)
                if result.exists():
                    saved = read(result)
                    assert saved['request'] == request and saved['render'] == artifact(rp)
                    if done.exists(): assert read(done) == dict(result_sha256=sha(result))
                    rec.update(status='REUSE_COMPLETED_RESULT', result=artifact(result), completion_seal=done.exists())
                else:
                    assert not (folder / 'intent.json').exists() and not done.exists()
                    rec['status'] = 'RENDERED_NO_METRIC_LAUNCHED'
            records.append(rec)
    assert artifact(journal) == jp
    result = dict(utc=now(), status='SAFE_PENDING_SLOT_RESUME', slot=slot, journal=jp,
        fitting_samples=len(rows), records=records, previous_ambiguous_intents=old,
        completed=sum(r['status'] == 'REUSE_COMPLETED_RESULT' for r in records),
        unlaunched=sum(r['status'] != 'REUSE_COMPLETED_RESULT' for r in records),
        new_metrics=0, new_trials=0, new_gpu_hours=0)
    put(dest / 'result.json', result)
    record(ctx, 'v16_pending_slot7_preflight', [dest / 'intent.json', dest / 'result.json'], status=result['status'])
    journal_lock.close(); lock.close()
    print(json.dumps({k:v for k,v in result.items() if k not in ('slot','records','previous_ambiguous_intents')}))


if __name__ == '__main__':
    main()
