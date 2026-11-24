"""Check explicit protocol binding and immutable-metadata recovery without scoring."""
from common import *
import copy
import subprocess
import traceback


def main():
    ctx=launch('authorized-adapter-audit',__file__,parameters=dict(model_calls=0,new_B1_scores=0,new_gpu_hours=0))
    dest=OUT/'authorized-adapter-audit';dest.mkdir()
    checks=[];result={}
    def check(name,passed):
        checks.append(dict(name=name,passed=bool(passed)))
        if not passed:raise AssertionError(name)
    def reject(name,fn):
        try:fn()
        except (RuntimeError,ValueError):check(name,True)
        else:check(name,False)
    try:
        from b1_streaming_render import StreamingFixedRender
        from b1_official_plan import original_gate_report
        from b1_authorized_protocol import authorization,execution_gate_report
        original=original_gate_report();approved=authorization()
        check('original_failures_remain_blocked',original['status']=='BLOCKED' and len(original['failures'])==3)
        check('authorization_pins_original_failures',approved['original']==original)
        for n in ('b1_transfer','upstream_runtime','b1_streaming_scores','pq_baseline_audit','b1_clap_runtime'):
            check('unchanged_numerical_source_'+n,Path('scripts/v16/'+n+'.py').read_bytes()==
                subprocess.check_output(['git','show','f5d79321:scripts/v16/'+n+'.py']))
        renderer=object.__new__(StreamingFixedRender);renderer.verified_files={}
        path=dest/'metadata-control.json';put(path,dict(value=1));pin=artifact(path)
        renderer.verify_file(pin);renderer.verify_file(pin)
        check('same_metadata_reused',len(renderer.verified_files)==1)
        raw=path.read_bytes();path.write_text('{"value":2}')
        reject('changed_metadata_refused',lambda:renderer.verify_file(pin))
        path.write_bytes(raw);renderer.verify_file(pin)
        check('restored_bytes_reverified',artifact(path)==pin)
        wrong=dict(pin,sha256='0'*64)
        reject('conflicting_hash_refused',lambda:renderer.verify_file(wrong))
        check('no_official_campaign_created',not (OUT/'b1-official-fixed').exists())
        result=dict(status='PASS',original_gates=original,authorization=approved['authorization'],
            metadata_payload_reads=0,model_calls=0,new_B1_scores=0,new_gpu_hours=0,
            limitation='Official numerical path is verified separately by a fixed-order first batch')
    except BaseException as exc:
        result=dict(status='FAIL',error=redact(str(exc)),traceback=redact(traceback.format_exc()),new_gpu_hours=0)
    finally:
        result.update(utc=now(),checks=checks,passed=sum(c['passed'] for c in checks),total=len(checks))
        put(dest/'result.json',result)
        record(ctx,'v16_authorized_adapter_audit',[dest/'result.json'],status=result['status'])
    print(json.dumps(result))
    if result['status']!='PASS':raise RuntimeError('Authorized adapter audit failed')


if __name__=='__main__':main()
