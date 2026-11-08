"""Explicit synthetic-cache migration for a serialization-only row-order fix.

All original receipts remain unchanged. No model or metric is loaded/called.
The sole permitted wrapper change is sorting scalar row keys before publication.
"""
from common import *
import copy
import traceback
import torch
from threadpoolctl import threadpool_limits
from b1_streaming_render import StreamingFixedRender
from b1_streaming_scores import StreamingScores
from b1_score_cache import hash_value
from b1_frozen_test import atomic_json
from b1_analysis_contract import index_scores


class NeverPredict:
    def forward(self,*a,**k):raise AssertionError('Recovery must not call Audiobox')


def never_embed(*a,**k):raise AssertionError('Recovery must not call CLAP')


def main():
    ctx=launch('streaming-score-order-recovery',__file__,parameters=dict(
        source_phase='b1-streaming-score-controls',new_metric_calls=0,new_gpu_hours=0,
        official_audio_read=False,correction='Canonical scalar row order only'))
    dest=OUT/'streaming-score-order-recovery';dest.mkdir()
    local=OUT/'local-only/b1-streaming-score-order-recovery';local.mkdir()
    old=OUT/'local-only/b1-streaming-score-controls/scores'
    previous=OUT/'b1-streaming-score-controls'
    old_binding=read(old/'binding.json');fixture=read(previous/'fixture.json')
    checks=[];renderer=None;engine=None;result={}
    def check(name,value):checks.append(dict(name=name,passed=bool(value)))
    def reject(name,fn):
        try:fn();ok=False
        except (RuntimeError,ValueError,BlockingIOError,FileExistsError):ok=True
        check(name,ok)
    limits=threadpool_limits(limits=2);torch.set_num_threads(2)
    snapshot=previous/'scorer_at_failure.py';current=Path('scripts/v16/b1_streaming_scores.py')
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],
        previous_result=artifact(previous/'result.json'),source_before=artifact(snapshot),source_after=artifact(current),
        previous_binding=artifact(old/'binding.json')))
    try:
        assert sha(snapshot)==old_binding['sources'][str(current)]
        before=snapshot.read_text();fragment='for k,v in values.items())'
        assert before.count(fragment)==1
        assert before.replace(fragment,'for k,v in sorted(values.items()))')==current.read_text()
        check('sole_source_change_is_scalar_row_order',True)
        check('original_failure_retained',read(previous/'result.json')['status']=='FAIL')
        rows=fixture['rows'];frames=1320960
        render_args=dict(manifest=rows,support_frames=frames,scope='synthetic')
        render_dir=OUT/'local-only/b1-streaming-score-controls/renders'
        renderer=StreamingFixedRender(render_dir,**render_args)
        args=dict(renderer=renderer,predictor=NeverPredict(),pq_coverage=old_binding['pq'],
            clap=never_embed,clap_coverage=old_binding['clap'])
        engine=StreamingScores(local/'scores',**args)
        expected=copy.deepcopy(old_binding);expected['sources'][str(current)]=sha(current)
        assert engine.binding==expected
        check('every_other_runtime_and_source_pin_unchanged',True)
        migrations=[];timings={}
        for kind in ('scalar_pq','supplementary','embedding'):
            timings[kind]=[]
            for path in sorted((old/kind).glob('*/result.json')):
                prior=read(path);assert read(path.with_name('complete.json'))==dict(result_sha256=sha(path))
                assert prior['request']['runtime_sha256']==hash_value(old_binding)
                assert prior['request']['kind']==kind
                assert path.parent.name==hash_value(prior['request'])
                for field in ('audio','clean'):
                    if prior[field] is not None:assert artifact(prior[field]['path'])==prior[field]
                request=dict(prior['request'],runtime_sha256=hash_value(engine.binding))
                target=engine.directory/kind/hash_value(request);target.mkdir(parents=True)
                atomic_json(target/'intent.json',dict(utc=now(),request=request,
                    operation='Reuse durable actual score after reviewed serialization-only correction',parent=artifact(path)))
                derived=dict(prior,request=request,reused_from=artifact(path),migration=artifact(dest/'intent.json'))
                atomic_json(target/'result.json',derived)
                atomic_json(target/'complete.json',dict(result_sha256=sha(target/'result.json')))
                migrations.append(dict(parent=artifact(path),derived=artifact(target/'result.json'),values_unchanged=True))
                timings[kind].append(prior['seconds'])
        check('all_28_durable_evaluations_reused',len(migrations)==28)
        reject('competing_writer_refused',lambda:StreamingScores(local/'scores',**args))
        recovered=[engine.sample(r['sample_id']) for r in rows]
        old_samples=read(previous/'samples.json')
        check('all_original_scalar_values_unchanged',index_scores(rows,sum((x['scores'] for x in recovered),[]))==
            index_scores(rows,sum((x['scores'] for x in old_samples),[])))
        check('all_original_embeddings_unchanged',[x['embeddings'] for x in recovered]==[x['embeddings'] for x in old_samples])
        check('identical_audio_has_stable_scalar_order',
            [(r['branch'],r['metric'],r['value']) for r in recovered[0]['scores']]==
            [(r['branch'],r['metric'],r['value']) for r in recovered[1]['scores']])
        check('zero_metric_calls_after_import',all(v==0 for v in engine.calls.values()))
        check('zero_renders_after_import',renderer.renders==0)
        put(dest/'migrations.json',migrations);put(dest/'samples.json',recovered)
        score_path=Path(recovered[0]['receipts'][0]['scalar']['path']);seal=score_path.with_name('complete.json')
        seal.unlink();engine.close();renderer.close()
        renderer=StreamingFixedRender(render_dir,**render_args);args['renderer']=renderer
        engine=StreamingScores(local/'scores',**args)
        started=time.monotonic();reopened=[engine.sample(r['sample_id']) for r in rows]
        reopen_seconds=time.monotonic()-started
        check('full_reopen_now_bit_identical',reopened==recovered)
        check('durable_result_seal_recovered_without_call',read(seal)==dict(result_sha256=sha(score_path)))
        audio=reopened[0]['receipts'][0]['audio'];clean={k:rows[0]['audio']['clean'][k] for k in ('path','sha256')}
        raw=score_path.read_bytes();changed=read(score_path);changed['value']['pq']+=1
        score_path.write_text(json.dumps(changed))
        try:reject('completed_score_mutation_refused',lambda:engine.cached('scalar_pq',audio,clean,['dark']))
        finally:score_path.write_bytes(raw)
        p=Path(audio['path']);raw=p.read_bytes();p.write_bytes(raw+b'controlled-tamper')
        try:reject('changed_audio_refused_before_call',lambda:engine.cached('scalar_pq',audio,clean,['dark']))
        finally:p.write_bytes(raw)
        torch.set_num_threads(1)
        try:reject('thread_change_refuses_resume',engine.verify)
        finally:torch.set_num_threads(2)
        # Use an unchanged clean file in a deliberately different pending query;
        # no waveform generation is needed to simulate an unresolved call.
        request=dict(kind='scalar_pq',audio_sha256=clean['sha256'],clean_sha256=audio['sha256'],
            attributes=['dark'],runtime_sha256=hash_value(engine.binding))
        pending=engine.directory/'scalar_pq'/hash_value(request);pending.mkdir()
        atomic_json(pending/'intent.json',dict(utc=now(),request=request,controlled_interruption_fixture=True))
        reject('ambiguous_invocation_never_repeated',lambda:engine.cached('scalar_pq',clean,audio,['dark']))
        check('no_result_invented_for_pending_call',not (pending/'result.json').exists())
        check('all_reopen_and_negative_checks_zero_calls',all(v==0 for v in engine.calls.values()) and renderer.renders==0)
        engine.close()
        changed=dict(args,pq_coverage=dict(old_binding['pq'],device='deliberately-changed-fixture'))
        reject('model_provenance_change_refused',lambda:StreamingScores(local/'scores',**changed))
        real=read(OUT/'official-execution-preflight-v2/test_manifest.json')['rows']
        reject('official_gate_still_closed',lambda:StreamingFixedRender(local/'never-official',manifest=real,
            support_frames=frames,scope='official_test'))
        check('official_gate_creates_no_output',not (local/'never-official').exists())
        result=dict(status='PASS' if all(c['passed'] for c in checks) else 'FAIL',checks=checks,
            total=len(checks),passed=sum(c['passed'] for c in checks),migrated_evaluations=len(migrations),
            scalar_rows=108,embedding_vectors=20,source_original_wall_s=read(previous/'result.json')['wall_s'],
            original_call_seconds={k:sum(v) for k,v in timings.items()},original_actual_calls={k:len(v) for k,v in timings.items()},
            original_peak_process_rss_bytes=None,original_model_load_seconds=None,
            original_resource_limit='Failure occurred before peak RSS/model-load duration publication; unknown, not invented',
            reopen_two_identity_seconds=reopen_seconds,new_metric_calls=0,new_gpu_hours=0,official_audio_read=False,
            scope='generated_synthetic_only',method_evidence=False,
            initial_failure_is_only_order=True,old_receipts_unchanged=True)
    except BaseException as exc:
        result=dict(status='FAIL',checks=checks,total=len(checks),passed=sum(c['passed'] for c in checks),
            message=redact(str(exc)),traceback=redact(traceback.format_exc()),new_metric_calls=0,official_audio_read=False,new_gpu_hours=0)
    finally:
        if engine is not None:engine.close()
        if renderer is not None:renderer.close()
        result.update(utc=now(),wall_s=time.monotonic()-ctx['start'])
        put(dest/'result.json',result)
        record(ctx,'v16_streaming_score_order_recovery',[p for p in sorted(dest.iterdir()) if p.is_file()],
            status=result['status'],split='generated_synthetic_audio',seed=20261108)
    print(json.dumps({k:v for k,v in result.items() if k not in ('checks','traceback')}),flush=True)
    assert result['status']=='PASS'


if __name__=='__main__':main()
