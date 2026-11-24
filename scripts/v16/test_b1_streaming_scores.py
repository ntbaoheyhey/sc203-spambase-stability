"""Full-length generated audio checks for the bounded renderer/scorer connection.

No official waveform or model inference from SonicMaster is used. Audiobox and
CLAP are actually called, once per unique waveform. Interrupted completed scores
are recovered; uncertain in-flight invocations are never silently repeated.
"""
from common import *
import copy
import resource
import traceback
import numpy as np
import soundfile as sf
import torch
from threadpoolctl import threadpool_limits
from b1_execution import write_pcm
from b1_frozen_test import atomic_json
from b1_score_cache import hash_value
from b1_streaming_render import StreamingFixedRender
from b1_streaming_scores import StreamingScores
from b1_analysis_contract import BRANCHES,index_scores
from b1_clap_runtime import load_clap_v2
from pq_baseline_audit import prepare_model


def main():
    ctx=launch('b1-streaming-score-controls',__file__,parameters=dict(
        seed=20261108,frames=1320960,threads=2,sources=2,unique_audio_fixtures=1,
        scope='generated_synthetic_only',official_audio_read=False,new_gpu_hours=0,
        purpose='Full-length resource measurement and resume without repeated model calls'))
    dest=OUT/'b1-streaming-score-controls';dest.mkdir()
    local=OUT/'local-only/b1-streaming-score-controls';local.mkdir()
    guard=mutex('b1-streaming-score-controls');limits=threadpool_limits(limits=2)
    torch.set_num_threads(2);torch.manual_seed(20261108)
    os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1')
    checks=[];renderer=None;engine=None;result={}
    def check(name,value):checks.append(dict(name=name,passed=bool(value)))
    def reject(name,fn):
        try:fn();ok=False
        except (ValueError,RuntimeError,BlockingIOError,FileExistsError):ok=True
        check(name,ok)
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],
        sources=[artifact('scripts/v16/b1_streaming_render.py'),artifact('scripts/v16/b1_streaming_scores.py')],
        origin='Seeded tones, noise and envelopes, generated here; no official data'))
    try:
        rng=np.random.default_rng(20261108);frames=ctx['parameters']['frames']
        t=np.arange(frames)/44100
        env=.6+.3*np.sin(2*np.pi*2*t)
        x=np.stack([env*(.2*np.sin(2*np.pi*240*t+p)+.07*np.sin(2*np.pi*3000*t)) for p in (0.,.27)],axis=1)
        x+=rng.normal(0,.006,x.shape)
        v=.45*x+.1*np.roll(x,1,axis=0)
        s=.8*np.roll(v,3,axis=0)+.01*np.tanh(5*x)
        c=.9*x+np.stack([.025*np.sin(2*np.pi*6000*t+p) for p in (0.,.4)],axis=1)
        paths={}
        for branch,wave in dict(input=x,vae=v,sonicmaster=s,clean=c).items():
            path=local/'inputs'/(branch+'.wav');write_pcm(path,wave)
            paths[branch]=dict(path=str(path),sha256=sha(path),original_frames=frames)
        del x,v,s,c,t,env,wave
        rows=[dict(sample_id='synthetic-long-'+str(i),source_id='synthetic-long-source-'+str(i),
            scope='synthetic',group='Single',attributes=['dark'],audio=copy.deepcopy(paths)) for i in range(2)]
        put(dest/'fixture.json',dict(rows=rows,generator=artifact(__file__),shared_audio_is_deliberate=True))
        official=read(OUT/'official-execution-preflight-v2/test_manifest.json')['rows']
        reject('original_official_gate_still_closed',lambda:StreamingFixedRender(local/'never-official',
            manifest=official,support_frames=frames,scope='official_test'))
        check('official_rejection_creates_no_directory',not (local/'never-official').exists())
        render_args=dict(manifest=rows,support_frames=frames,scope='synthetic')
        renderer=StreamingFixedRender(local/'renders',**render_args)
        model_start=time.monotonic();predictor,pq_coverage=prepare_model();clap,clap_coverage=load_clap_v2()
        model_load_seconds=time.monotonic()-model_start
        args=dict(renderer=renderer,predictor=predictor,pq_coverage=pq_coverage,clap=clap,clap_coverage=clap_coverage)
        engine=StreamingScores(local/'scores',**args)
        reject('competing_score_writer_refused',lambda:StreamingScores(local/'scores',**args))
        first_start=time.monotonic();first=engine.sample(rows[0]['sample_id'])
        first_seconds=time.monotonic()-first_start
        first_calls=copy.deepcopy(engine.calls)
        check('one_full_length_source_all_metrics',len(first['scores'])==54)
        check('all_nine_branches_and_clean_CLAP',len(first['embeddings'])==10 and
            {r['branch'] for r in first['embeddings']}==set(BRANCHES)|{'clean'})
        check('unique_model_and_metric_counts',first_calls==dict(scalar_pq=9,supplementary=9,embedding=10))
        check('exactly_six_new_branch_renders',renderer.renders==6)
        check('synthetic_not_method_evidence',first['method_evidence'] is False and first['external_parity_verified'] is False)
        repeat_start=time.monotonic();second=engine.sample(rows[1]['sample_id'])
        shared_seconds=time.monotonic()-repeat_start
        check('identical_audio_reuses_all_scores',engine.calls==first_calls)
        check('identical_audio_reuses_all_transforms',renderer.renders==6)
        check('samples_keep_distinct_identities',first['sample_id']!=second['sample_id'] and first['source_id']!=second['source_id'])
        check('identical_audio_same_scalar_values',[(r['branch'],r['metric'],r['value']) for r in first['scores']]==
            [(r['branch'],r['metric'],r['value']) for r in second['scores']])
        index_scores(rows,first['scores']+second['scores'])
        put(dest/'samples.json',[first,second]);put(dest/'binding.json',engine.binding)
        records=[read(r[k]['path']) for r in first['receipts'] for k in ('scalar','supplementary','embedding') if k in r]
        family_seconds={kind:sum(r['seconds'] for r in records if r['request']['kind']==kind) for kind in first_calls}
        score_path=Path(first['receipts'][0]['scalar']['path']);complete=score_path.with_name('complete.json')
        complete.unlink();engine.close();renderer.close()
        renderer=StreamingFixedRender(local/'renders',**render_args);args['renderer']=renderer
        engine=StreamingScores(local/'scores',**args)
        resume_start=time.monotonic();recovered=[engine.sample(r['sample_id']) for r in rows]
        resume_seconds=time.monotonic()-resume_start
        check('reopen_receipts_bitwise_equivalent',recovered==[first,second])
        check('reopen_no_model_or_metric_calls',all(v==0 for v in engine.calls.values()))
        check('reopen_no_transforms',renderer.renders==0)
        check('durable_result_seal_recovered',read(complete)==dict(result_sha256=sha(score_path)))
        audio=first['receipts'][0]['audio'];clean=dict(path=paths['clean']['path'],sha256=paths['clean']['sha256'])
        original=score_path.read_bytes();corrupt=read(score_path);corrupt['value']['pq']+=1
        score_path.write_text(json.dumps(corrupt))
        try:reject('completed_metric_tamper_refused',lambda:engine.cached('scalar_pq',audio,clean,['dark']))
        finally:score_path.write_bytes(original)
        p=Path(audio['path']);raw=p.read_bytes();p.write_bytes(raw+b'controlled-fixture-corruption')
        try:reject('changed_PCM_refused_before_scorer',lambda:engine.cached('scalar_pq',audio,clean,['dark']))
        finally:p.write_bytes(raw)
        torch.set_num_threads(1)
        try:reject('thread_setting_change_refuses_cache',engine.verify)
        finally:torch.set_num_threads(2)
        # New content, with a deliberately unresolved invocation intent.
        pending_wave=np.zeros((frames,2),dtype=np.float64);pending_wave[100,0]=.125
        pending=local/'pending.wav';write_pcm(pending,pending_wave);pin=artifact(pending)
        request=dict(kind='embedding',audio_sha256=pin['sha256'],clean_sha256=None,attributes=[],runtime_sha256=hash_value(engine.binding))
        directory=engine.directory/'embedding'/hash_value(request);directory.mkdir()
        atomic_json(directory/'intent.json',dict(utc=now(),request=request,controlled_interruption_fixture=True))
        reject('unresolved_intent_refuses_repeat',lambda:engine.cached('embedding',pin))
        check('all_failure_checks_make_zero_calls',all(v==0 for v in engine.calls.values()))
        check('pending_invocation_has_no_fabricated_result',not (directory/'result.json').exists())
        engine.close()
        changed=dict(args,pq_coverage=dict(pq_coverage,device='deliberately-changed-fixture'))
        reject('model_provenance_change_refuses_resume',lambda:StreamingScores(local/'scores',**changed))
        result=dict(status='PASS' if all(r['passed'] for r in checks) else 'FAIL',checks=checks,
            total=len(checks),passed=sum(r['passed'] for r in checks),scope='generated_synthetic_only',
            audio_seconds=frames/44100,model_load_seconds=model_load_seconds,first_source_seconds=first_seconds,
            same_audio_second_identity_seconds=shared_seconds,reopen_two_identities_seconds=resume_seconds,
            actual_calls=first_calls,family_seconds=family_seconds,peak_process_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            stored_local_bytes=sum(p.stat().st_size for p in local.rglob('*') if p.is_file()),
            official_audio_read=False,new_gpu_hours=0,external_parity_verified=False,
            limitation='One generated long signal measures pipeline resources only. Not representative music throughput or a B1 result.')
    except BaseException as exc:
        result=dict(status='FAIL',checks=checks,total=len(checks),passed=sum(r['passed'] for r in checks),
            message=redact(str(exc)),traceback=redact(traceback.format_exc()),official_audio_read=False,new_gpu_hours=0)
    finally:
        if engine is not None:engine.close()
        if renderer is not None:renderer.close()
        result.update(utc=now(),wall_s=time.monotonic()-ctx['start'])
        put(dest/'result.json',result)
        record(ctx,'v16_b1_streaming_score_controls',[p for p in sorted(dest.iterdir()) if p.is_file()],
            status=result['status'],split='generated_synthetic_audio',seed=20261108)
    print(json.dumps({k:v for k,v in result.items() if k not in ('checks','traceback')}),flush=True)
    assert result['status']=='PASS'


if __name__=='__main__':main()
