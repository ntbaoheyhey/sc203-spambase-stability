"""Resolve only the diagnosed slot4 interruption; preserve both lost intents."""
import fcntl
import json
from common import OUT,artifact,launch,now,put,read,record,stop
from b1_val_protocol import ROOT,LOCAL
from b1_val_controller import prepare
from b1_val_trial_journal import TrialJournal


def main():
    stop();binding,_=prepare()
    if binding!=read(ROOT/'binding.json'):raise RuntimeError('Original study binding changed')
    lock=(ROOT/'.controller.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    prior=ROOT/'attempts/0002/result.json'
    if read(prior)['error']!='Model worker failed: Validation budget refused: RuntimeError':
        raise RuntimeError('Expected second capacity refusal required')
    old=read(OUT/'validation-budget-interruption-recovery/result.json')['pending_metric_preserved']
    if artifact(old['path'])!=old:raise RuntimeError('Original slot0 lost intent changed')
    metrics=LOCAL/'execution/metrics'
    unfinished=[p for p in metrics.glob('*/intent.json') if not(p.parent/'result.json').exists()]
    fresh=[p for p in unfinished if str(p)!=old['path']]
    if len(unfinished)!=2 or len(fresh)!=1:raise RuntimeError('Expected one new unresolved candidate invocation')
    lost=read(fresh[0]);render=lost['render']
    if artifact(render['path'])!=render:raise RuntimeError('New interrupted render changed')
    spec=read(render['path'])['specification']
    if spec['branch'] not in ('B1-0','B1-C'):raise RuntimeError('Cannot skip an unresolved shared baseline')
    events=LOCAL/'study/journal/events.jsonl';last=json.loads(events.read_text().splitlines()[-1])
    if (last['kind']!='TRIAL_INTENT' or last['details']['slot_id']!=4 or
            dict(last['details']['config'],transfer=spec['branch'])!=spec['config']):
        raise RuntimeError('Only the diagnosed original slot4 is eligible for resolution')
    dest=OUT/'validation-second-budget-recovery-v2';dest.mkdir()
    ctx=launch('validation-second-budget-recovery-v2',__file__,parameters=dict(new_metrics=0,new_trials=0,new_gpu_hours=0))
    retained=[artifact(p) for p in sorted(metrics.glob('*/result.json'))]
    put(dest/'intent.json',dict(utc=now(),journal=artifact(events),failure=artifact(prior),
        preserved_lost_intents=[artifact(p) for p in unfinished],retained_metrics=retained,
        action='Count original slot4 as FAIL; do not replay either ambiguous candidate call'))
    journal=TrialJournal(LOCAL/'study/journal',scope='official_val',specification_hash=last['spec']['specification_hash'])
    try:
        before=journal.counts()
        if before['allocated']!=5 or before['pending']!=1 or before['complete']!=3 or before['failed']!=1:
            raise RuntimeError('Unexpected original study accounting')
        pending=journal._pending(last['details']['fold'])
        if pending is None or pending['slot_id']!=4:
            raise RuntimeError('Expected pending slot4 in its original fold')
        journal.fail(last['details']['fold'],reason='Second capacity refusal; ambiguous candidate metric preserved, not repeated. '+artifact(dest/'intent.json')['sha256'])
        counts=journal.counts()
    finally:journal.close()
    if any(artifact(p['path'])!=p for p in retained):raise RuntimeError('Existing metric changed during recovery')
    result=dict(utc=now(),status='FAILURE_COUNTED_NO_REPLAY',counts=counts,preserved_metrics=len(retained),
        preserved_lost_intents=[artifact(p) for p in unfinished],new_metrics=0,new_trials=0,new_gpu_hours=0,
        total_trial_cap=150,remaining_slots=145)
    put(dest/'result.json',result)
    record(ctx,'v16_validation_second_budget_recovery_v2',[dest/'intent.json',dest/'result.json'],
        status='RECOVERED_WITH_FAILED_TRIAL',split='official_val')
    fcntl.flock(lock,fcntl.LOCK_UN);lock.close();print(json.dumps(result))


if __name__=='__main__':main()
