"""Record the original capacity refusal and immutable realized-space audit."""
import json
import subprocess
from common import OUT,artifact,launch,now,put,read,record,stop
from b1_realized_storage import RealizedSavings


def main():
    stop()
    ctx=launch('realized-storage-audit',__file__,parameters=dict(new_metrics=0,new_trials=0,
        unchanged_headroom=True,no_output_deletion=True,future_compression_assumed=False,new_gpu_hours=0))
    dest=OUT/'realized-storage-audit';dest.mkdir()
    put(dest/'intent.json',dict(utc=now(),sources=[artifact('scripts/v16/'+n+'.py') for n in
        ('b1_realized_storage','test_b1_realized_storage','audit_realized_storage')],
        inherited_bound=artifact(OUT/'streaming-capacity-audit/result.json'),
        fixed_stop=artifact(OUT/'b1-official-fixed/attempts/0001/result.json'),
        validation_stop=artifact(OUT/'b1-official-validation/attempts/0002/result.json')))
    controls=subprocess.run(['.qa/v16-metrics311/bin/python','-m','unittest','-v','test_b1_realized_storage'],
        capture_output=True,text=True,env=dict(__import__('os').environ,PYTHONPATH='scripts/v16:src'))
    (dest/'tests.log').write_text(controls.stdout+controls.stderr)
    if controls.returncode:raise RuntimeError('Storage regression failed')
    audit=RealizedSavings();storage=audit.capacity()
    put(dest/'verified-credit.json',dict(branches=audit.branches,completed_samples=audit.completed,
        evidence=list(audit.reader.pins.values())))
    result=dict(utc=now(),status='PASS',storage=storage,tests_passed=7,
        scope='storage_only_no_test_score_selection',new_metrics=0,new_trials=0,new_gpu_hours=0)
    put(dest/'result.json',result)
    record(ctx,'v16_realized_storage_audit',[dest/'intent.json',dest/'verified-credit.json',
        dest/'tests.log',dest/'result.json'],status='PASS')
    print(json.dumps(result))


if __name__=='__main__':main()
