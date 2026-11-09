"""Count the interrupted first trial as failed; never repeat its lost score."""
import fcntl
import json
from common import OUT, artifact, launch, now, put, read, record, stop
from b1_val_protocol import ROOT, LOCAL
from b1_val_controller import prepare
from b1_val_trial_journal import TrialJournal


def main():
    stop()
    binding, _ = prepare()
    if binding != read(ROOT/'binding.json'):
        raise RuntimeError('Original study binding changed')
    lock = (ROOT/'.controller.lock').open('a')
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    ctx = launch('validation-budget-interruption-recovery', __file__, parameters=dict(
        new_trials=0, new_metrics=0, preserve_failed_slot=True, new_gpu_hours=0))
    dest = OUT/'validation-budget-interruption-recovery'
    dest.mkdir()
    prior = ROOT/'attempts/0001/result.json'
    if read(prior)['error'] != 'Model worker failed: Validation budget refused: RuntimeError':
        raise RuntimeError('Expected diagnosed budget refusal required')
    metrics = LOCAL/'execution/metrics'
    unfinished = [p for p in metrics.glob('*/intent.json') if not (p.parent/'result.json').exists()]
    if len(unfinished) != 1:
        raise RuntimeError('Expected exactly one ambiguous metric invocation')
    lost = read(unfinished[0])
    if artifact(lost['render']['path']) != lost['render']:
        raise RuntimeError('Lost invocation render changed')
    spec = read(lost['render']['path'])['specification']
    if spec['branch'] not in ('B1-0', 'B1-C'):
        raise RuntimeError('Cannot proceed with an unresolved shared baseline')
    events = LOCAL/'study/journal/events.jsonl'
    last = json.loads(events.read_text().splitlines()[-1])
    if last['kind'] != 'TRIAL_INTENT' or last['details']['slot_id'] != 0:
        raise RuntimeError('Only diagnosed first trial may be failed by this recovery')
    cfg = dict(last['details']['config'], transfer=spec['branch'])
    if cfg != spec['config']:
        raise RuntimeError('Lost metric belongs to a different configuration')
    retained = [artifact(p) for p in sorted(metrics.glob('*/result.json'))]
    put(dest/'intent.json', dict(utc=now(), original_journal=artifact(events),
        failed_attempt=artifact(prior), ambiguous_metric=artifact(unfinished[0]),
        retained_metric_results=retained, before=last['details'],
        repair='Fail original slot 0; preserve every original score and intent; no replay'))
    journal = TrialJournal(LOCAL/'study/journal', scope='official_val',
        specification_hash=last['spec']['specification_hash'])
    try:
        if journal.counts()['allocated'] != 1 or journal.counts()['pending'] != 1:
            raise RuntimeError('Unexpected trial accounting')
        journal.fail(0, reason='Storage budget interruption with unpersisted candidate metric; '
            'no automatic retry. Evidence '+artifact(dest/'intent.json')['sha256'])
        counts = journal.counts()
    finally:
        journal.close()
    if any(artifact(p['path']) != p for p in retained):
        raise RuntimeError('Existing metric changed during recovery')
    result = dict(utc=now(), status='FAILURE_COUNTED_NO_REPLAY', counts=counts,
        preserved_metrics=len(retained), pending_metric_preserved=artifact(unfinished[0]),
        new_metrics=0, new_trials=0, total_trial_cap=150, available_slots=149, new_gpu_hours=0)
    put(dest/'result.json',result)
    record(ctx,'v16_validation_budget_interruption_recovery',[dest/'intent.json',dest/'result.json'],
        status='RECOVERED_WITH_FAILED_TRIAL',split='official_val')
    print(json.dumps(result))
    fcntl.flock(lock, fcntl.LOCK_UN)
    lock.close()


if __name__ == '__main__':
    main()
