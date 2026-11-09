"""Inspect the two diagnosed disk stops without replaying any numerical call."""
from common import *
from collections import Counter
import traceback


def snapshot():
    fixed = OUT/'local-only/b1-official-fixed'
    val = OUT/'local-only/b1-official-validation'
    unresolved_fixed = [artifact(p) for name in ('scores','renders')
        for p in (fixed/name).rglob('intent.json') if not (p.parent/'result.json').exists()]
    old = read(OUT/'validation-second-budget-recovery-v2/result.json')['preserved_lost_intents']
    unfinished = [artifact(p) for p in (val/'execution/metrics').glob('*/intent.json')
                  if not (p.parent/'result.json').exists()]
    if unresolved_fixed or sorted(unfinished,key=lambda p:p['path']) != sorted(old,key=lambda p:p['path']):
        raise RuntimeError('A new unresolved numerical invocation requires separate diagnosis')
    events_path = val/'study/journal/events.jsonl'
    events = [json.loads(line) for line in events_path.read_text().splitlines()]
    slots = {e['details']['slot_id']:e['details'] for e in events if 'slot_id' in e['details']}
    pending = [v for v in slots.values() if v['status']=='INTENT']
    if (len(slots)!=51 or len(pending)!=1 or pending[0]['slot_id']!=50 or pending[0]['fold']!=1 or
            dict(Counter(v['status'] for v in slots.values())) != dict(FAIL=2,COMPLETE=48,INTENT=1)):
        raise RuntimeError('Only the diagnosed original pending slot50 is eligible')
    complete = [artifact(p) for p in sorted((val/'execution/metrics').glob('*/result.json'))]
    completed_fixed = sorted((fixed/'campaign/samples').glob('*.json'))
    if len(completed_fixed)!=559:
        raise RuntimeError('Expected original 559 durable fixed samples')
    return dict(fixed_completed=559, validation_allocated=51, validation_complete=48,
        validation_failed=2, pending_slot=50, pending_fold=1,
        per_fold=[sum(v['fold']==f for v in slots.values()) for f in range(5)],
        journal=artifact(events_path), pending_configuration=pending[0],
        preserved_ambiguous_intents=unfinished, new_ambiguous_intents=0,
        validation_metric_results=len(complete),
        validation_metric_manifest_sha256=hashlib.sha256(json.dumps(complete,sort_keys=True).encode()).hexdigest(),
        fixed_completion_manifest_sha256=hashlib.sha256(json.dumps([artifact(p) for p in completed_fixed],sort_keys=True).encode()).hexdigest())


def main():
    stop();locks=[]
    for name in ('b1-official-fixed','b1-official-validation'):
        stream=(OUT/name/'.controller.lock').open('a')
        fcntl.flock(stream,fcntl.LOCK_EX|fcntl.LOCK_NB);locks.append(stream)
    dest=OUT/'rolling-storage-preflight-v2';dest.mkdir()
    ctx=launch('rolling-storage-preflight-v2',__file__,device='resource-audit',parameters=dict(
        new_metrics=0,new_trials=0,new_gpu_hours=0,no_output_deletion=True,
        original_category_ceilings=True,headroom_gib=15,fixed_window_gib=8,
        whole_campaign_space_guaranteed=False))
    result=None
    try:
        from b1_official_controller import prepare as fixed_prepare
        from b1_val_controller import prepare as val_prepare
        from b1_rolling_budget import fixed_capacity
        if fixed_prepare()!=read(OUT/'b1-official-fixed/binding.json') or val_prepare()[0]!=read(OUT/'b1-official-validation/binding.json'):
            raise RuntimeError('Original scientific/controller identity changed')
        failures=[OUT/'b1-official-fixed/attempts/0002/result.json',OUT/'b1-official-validation/attempts/0006/result.json']
        if (read(failures[0])['error']!='Remaining incompressible outputs and headroom do not fit' or
                read(failures[1])['error']!='Model worker failed: Validation budget refused: RuntimeError'):
            raise RuntimeError('Expected diagnosed storage failures required')
        before=snapshot()
        put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],before=before,
            failures=[artifact(p) for p in failures],sources=[artifact('scripts/v16/'+n+'.py') for n in
                ('b1_rolling_budget','test_b1_rolling_budget','prepare_rolling_recovery')]))
        tests=subprocess.run(['.qa/v16-metrics311/bin/python','-m','unittest','-v','test_b1_rolling_budget'],
            capture_output=True,text=True,env=dict(os.environ,PYTHONPATH='scripts/v16:src'))
        (dest/'tests.log').write_text(redact(tests.stdout+'\n'+tests.stderr))
        if tests.returncode:raise RuntimeError('Resource-boundary controls failed')
        if snapshot()!=before:raise RuntimeError('Existing receipts changed during read-only preflight')
        storage=fixed_capacity()
        result=dict(utc=now(),status='PASS',snapshot=before,storage=storage,tests_passed=8,
            maximum_new_validation_slots=99,original_bindings_unchanged=True,
            scores_replayed=0,new_metrics=0,new_gpu_hours=0)
    except BaseException as exc:
        result=dict(utc=now(),status='FAIL',error=redact(str(exc)),traceback=redact(traceback.format_exc()),new_gpu_hours=0)
        raise
    finally:
        put(dest/'result.json',result)
        record(ctx,'v16_rolling_storage_preflight',[dest/'intent.json',dest/'tests.log',dest/'result.json'],status=result['status'])
        for stream in locks:fcntl.flock(stream,fcntl.LOCK_UN);stream.close()
    print(json.dumps({k:v for k,v in result.items() if k!='snapshot'}))


if __name__=='__main__':main()
