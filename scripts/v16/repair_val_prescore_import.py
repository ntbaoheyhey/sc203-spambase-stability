"""One explicit pre-score worker-import repair; preserves the failed binding."""
from common import *
from b1_val_controller import prepare
from b1_official_controller import atomic_document


def main():
    ctx=launch('validation-prescore-import-repair',__file__,parameters=dict(real_trials=0,metrics=0,new_gpu_hours=0))
    root=OUT/'b1-official-validation';local=OUT/'local-only/b1-official-validation'
    dest=OUT/'validation-worker-import-repair'
    # This repair is deliberately unavailable after any scientific execution.
    assert all(not (local/name).exists() for name in ('execution','provider-lineage','study'))
    assert not (root/'runtime.json').exists() and not (root/'memory-control-intent.json').exists()
    assert not (root/'memory-runtime-control.json').exists()
    attempts=list((root/'attempts').iterdir());assert len(attempts)==1
    failed=read(attempts[0]/'result.json')
    assert failed['status']=='FAIL' and failed['error']=='Worker disconnected; no automatic score retry'
    old=read(root/'binding.json');new,folds=prepare()
    old_sources={p['path']:p for p in old['sources']};new_sources={p['path']:p for p in new['sources']}
    changed=[p for p in old_sources if old_sources[p]!=new_sources[p]]
    assert changed==['scripts/v16/b1_val_worker.py'] and set(old_sources)==set(new_sources)
    assert {k:v for k,v in old.items() if k!='sources'}=={k:v for k,v in new.items() if k!='sources'}
    put(dest/'rebind-intent.json',dict(utc=now(),old_binding=artifact(root/'binding.json'),
        changed_sources=changed,trial_and_metric_execution_absent=True))
    (root/'binding.json').rename(dest/'binding-before.json')
    atomic_document(root/'binding.json',new)
    result=dict(utc=now(),status='PRE_SCORE_BINDING_REPAIRED',old_binding=artifact(dest/'binding-before.json'),
        new_binding=artifact(root/'binding.json'),prior_failure=artifact(attempts[0]/'result.json'),
        real_trials=0,metric_calls=0,new_gpu_hours=0,scientific_policy_changed=False)
    put(dest/'rebind-result.json',result)
    record(ctx,'v16_validation_prescore_import_repair',[dest/'rebind-intent.json',dest/'rebind-result.json'],status='PASS')
    print(json.dumps(result))


if __name__=='__main__':main()
