"""Resolve the row-order assertion without any repeated metric/model call."""
from common import *
from b1_fixed_execution import FixedSyntheticExecution
from b1_analysis_contract import index_scores
from b1_complete_analysis import join_embeddings
import numpy as np
import traceback


def main():
    ctx=launch('b1-fixed-resume-audit',__file__,parameters=dict(
        scope='generated_synthetic_only',recompute_metrics=False,
        comparison='explicit sample/branch/metric identities; record order is not a score',
        prior_failure_retained=True,new_gpu_hours=0))
    dest=OUT/'b1-fixed-resume-audit'; dest.mkdir(); guard=mutex('b1-fixed-file-controls')
    prior=OUT/'b1-fixed-file-controls-repair1'
    original=read(prior/'result.json')
    assert original['passed']==36 and original['total']==37
    assert [c['name'] for c in original['checks'] if not c['passed']]==['resume_scores_embeddings_equal']
    data=read(prior/'tables.json'); binding=read(prior/'binding.json')
    directory=OUT/'local-only/b1-file-execution-controls/execution'
    base=read(directory/'binding.json'); engine=None; checks=[]; calls=[]
    def fail_callback(*args,**kwargs):
        calls.append(True)
        raise AssertionError('Resume must never invoke a metric model')
    class NeverPredict:
        forward=staticmethod(fail_callback)
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],
        inputs=[artifact(prior/p) for p in ('result.json','tables.json','binding.json')],
        implementation=artifact('scripts/v16/b1_fixed_execution.py'),
        assertion_defect='Initial supplementary dict insertion MR-STFT/LSD differs from sorted JSON LSD/MR-STFT. All consumers join by identity.'))
    try:
        engine=FixedSyntheticExecution(directory,manifest=data['manifest'],paths=base['paths'],
            input_pins=base['input_pins'],predictor=NeverPredict(),model_coverage=base['model_coverage'],
            clap=fail_callback,clap_coverage=binding['clap'],support_frames=base['runtime']['support_frames'],
            scope='synthetic')
        reopened=engine.tables()
        before=index_scores(data['manifest'],data['scores'])
        after=index_scores(reopened['manifest'],reopened['scores'])
        eb=join_embeddings(data['manifest'],data['embeddings'])
        ea=join_embeddings(reopened['manifest'],reopened['embeddings'])
        def check(name,value):checks.append(dict(name=name,passed=bool(value)))
        check('all108_metric_values_bitwise_equal_by_identity',before==after and len(before)==108)
        check('all20_512d_embeddings_equal',all(np.array_equal(eb[b],ea[b]) for b in eb))
        check('record_order_only_difference',data['scores']!=reopened['scores'] and before==after)
        check('no_model_or_metric_recomputation',not calls and engine.engine.metric_calls==0
            and engine.supplementary_calls==0 and engine.embedding_calls==0)
        check('all_receipt_artifacts_retained',all(artifact(r[k]['path'])==r[k]
            for r in data['receipts'] for k in ('render','metric','supplementary','embedding') if k in r))
        check('every_resume_call_uses_cache',all(not flag for r in reopened['receipts'] for flag in r['new_calls'].values()))
        key=lambda r:(r['sample_id'],r['branch'],r['metric'])
        canonical=sorted(reopened['scores'],key=key)
        check('canonical_export_equal',canonical==sorted(data['scores'],key=key))
        put(dest/'canonical-scores.json',canonical)
        put(dest/'resume-receipts.json',reopened['receipts'])
        result=dict(status='PASS' if all(c['passed'] for c in checks) else 'FAIL',
            checks=checks,total=len(checks),passed=sum(c['passed'] for c in checks),
            historical_controls='36/37 passed; one row-order assertion was invalid for an identity-joined table',
            corrected_contract='Same complete identity set and exactly equal values; no dependence on record order',
            new_metric_calls=0,official_audio_read=False,new_gpu_hours=0,external_parity_verified=False)
    except BaseException as exc:
        result=dict(status='FAIL',checks=checks,message=redact(str(exc)),traceback=redact(traceback.format_exc()))
    finally:
        if engine is not None:engine.close()
        result.update(utc=now(),wall_s=time.monotonic()-ctx['start'])
        put(dest/'result.json',result)
        record(ctx,'v16_b1_fixed_resume_audit',list(sorted(dest.glob('*.json'))),
            status=result['status'],split='generated_synthetic_audio')
    print(json.dumps({k:v for k,v in result.items() if k not in ('checks','traceback')}))
    assert result['status']=='PASS'


if __name__=='__main__':main()
