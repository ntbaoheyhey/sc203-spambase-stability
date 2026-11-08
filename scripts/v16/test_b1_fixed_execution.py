"""Real file/encoder/metric integration on the existing generated fixture only."""
from common import *
import copy
import gc
import functools
import sys
import traceback
import numpy as np
import soundfile as sf
import torch
from threadpoolctl import threadpool_limits
from b1_fixed_execution import FixedSyntheticExecution
from b1_execution import write_pcm
from b1_analysis_contract import BRANCHES, required_keys
from b1_complete_analysis import complete_analysis
from b1_transfer import transfer
from b1_score_cache import hash_value
from pq_baseline_audit import prepare_model
from sonic_panel.metrics import paired_metrics, frechet_distance, mono_48k


def main():
    ctx=launch('b1-fixed-file-controls',__file__,parameters=dict(
        seed=20261108,threads=2,sources=2,registered_branches=9,scope='generated_synthetic_only',
        reuse='Existing generated fixture and identical scalar/PQ cache; no repeat of completed calls',
        new_official_audio=False,new_gpu_hours=0,bootstrap_resamples=1000))
    dest=OUT/'b1-fixed-file-controls'; dest.mkdir()
    guard=mutex('b1-fixed-file-controls'); limits=threadpool_limits(limits=2)
    torch.set_num_threads(2); torch.manual_seed(20261108)
    os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1')
    fixture=read(OUT/'b1-file-execution-controls/fixture.json')
    assert artifact(fixture['generator']['path'])==fixture['generator']
    assert read(OUT/'b1-file-execution-controls/result.json')['status']=='PASS'
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],
        fixture=artifact(OUT/'b1-file-execution-controls/fixture.json'),
        implementation=artifact('scripts/v16/b1_fixed_execution.py'),
        analysis=artifact('scripts/v16/b1_complete_analysis.py'),
        supplementary=artifact('src/sonic_panel/metrics.py')))
    checks=[]; engine=None; result={}
    def check(name,value): checks.append(dict(name=name,passed=bool(value)))
    def reject(name,fn):
        try: fn(); ok=False
        except (ValueError,RuntimeError,BlockingIOError): ok=True
        check(name,ok)
    try:
        predictor,pq_coverage=prepare_model()
        sys.path.insert(0,str(Path('scripts/v12').resolve()))
        import independent_learned as old
        pin=next(p for p in read(old.CONT/'metric-download-complete.json')['models'] if 'clap' in p['repo'])
        assert sha(pin['data']['path'])==pin['expected_sha256']
        clap,coverage=old.load_clap(Path(pin['data']['path']))
        coverage.update(checkpoint=artifact(pin['data']['path']),
            wheels=[artifact(old.wheel(n)) for n in ('laion_clap','torchlibrosa')],
            recipe_source=artifact('scripts/v15/clap_core_repair1.py'),
            mean='3 normalized 10s crop vectors; float64 normalization/mean; no renormalization afterwards')
        manifest=[dict(sample_id=r['sample_id'],source_id=r['source_id'],scope='synthetic',
            group='Single',attributes=r['attributes']) for r in fixture['rows']]
        directory=OUT/'local-only/b1-file-execution-controls/execution'
        kwargs=dict(manifest=manifest,paths=fixture['paths'],input_pins=fixture['input_pins'],
            predictor=predictor,model_coverage=pq_coverage,clap=clap,clap_coverage=coverage,
            support_frames=131072,scope='synthetic')
        reject('official_scope_rejected',lambda:FixedSyntheticExecution(directory/'never-official',
            **dict(kwargs,scope='official_test')))
        check('official_scope_creates_no_directory',not (directory/'never-official').exists())
        engine=FixedSyntheticExecution(directory,**kwargs)
        reject('competing_writer_rejected',lambda:FixedSyntheticExecution(directory,**kwargs))
        data=engine.tables()
        check('exact_nine_branch_table',len(data['scores'])==len(required_keys(manifest))==108)
        check('all_branch_and_clean_embeddings',len(data['embeddings'])==20 and
            all(len(r['embedding'])==512 for r in data['embeddings']))
        check('four_existing_scalar_calls_reused',engine.engine.metric_calls==14)
        check('supplementary_and_CLAP_calls_count',engine.supplementary_calls==18 and engine.embedding_calls==20)
        check('no_external_equivalence_claim',data['external_parity_verified'] is False and data['method_evidence'] is False)
        sid=manifest[0]['sample_id']
        x,v,s=[engine.engine.load(sid,b) for b in ('X','V','S')]
        expected={'input':x,'vae':v,'sonicmaster':s,'blend_0p5':(x+s)/2,
            'blend_alpha_0p1':.9*s+.1*x,'vrg_residual_0p25':s+(x-v)/4,'vrg_residual_1':s+x-v}
        expected.update({b:transfer(x,v,s,b)[0] for b in ('B1-0','B1-C')})
        for branch,wave in expected.items():
            wav,rp=engine.waveform(sid,branch)
            independent=OUT/'local-only/b1-file-execution-controls'/('independent-fixed-'+branch+'.wav')
            sf.write(independent,np.clip(wave,-1,1),44100,subtype='PCM_16')
            check('PCM_matches_declared_formula_'+branch,sha(wav)==sha(independent))
            receipt=read(rp)
            check('float_values_preserved_'+branch,np.allclose(np.load(receipt['float_audio']['path']),wave,rtol=0,atol=1e-15))
        # The spectrum metrics must use the exported PCM, including quantization.
        wav,_=engine.waveform(sid,'B1-C'); clean=Path(fixture['paths'][sid]['C'])
        a,_=sf.read(wav,always_2d=True); c,_=sf.read(clean,always_2d=True)
        direct=paired_metrics(a.T,c.T)
        actual={r['metric']:r['value'] for r in data['scores'] if r['sample_id']==sid and r['branch']=='B1-C'}
        check('supplementary_matches_exported_PCM',all(actual[k]==direct[k] for k in ('mr_stft','lsd')))
        direct_emb=clap(mono_48k(a.T))
        saved=next(r['embedding'] for r in data['embeddings'] if r['sample_id']==sid and r['branch']=='B1-C')
        check('CLAP_repeat_matches_file_receipt',np.array_equal(direct_emb,saved))
        # Only memoize identical embedding arrays, not approximate covariances.
        @functools.lru_cache(maxsize=256)
        def cached_fad(shape,a,b):
            return frechet_distance(np.frombuffer(a,dtype=np.float64).reshape(shape),
                np.frombuffer(b,dtype=np.float64).reshape(shape))
        def fad(a,b):
            return cached_fad(a.shape,np.asarray(a,dtype=np.float64).tobytes(),np.asarray(b,dtype=np.float64).tobytes())
        report=complete_analysis(manifest,data['scores'],data['embeddings'],fad,
            scope='synthetic',include_clip=True,checkpoint=stop)
        check('complete_table_integration',report['samples']==2 and report['family_size']==4600
            and len(report['fad_groups'])==23 and len(report['guard_groups'])==23)
        check('missing_degradation_groups_retained',next(r for r in report['fad_groups'] if r['group']=='Triple')['status']=='NO_REGISTERED_SAMPLES')
        check('analysis_no_method_win',report['success_criteria_evaluated'] is False)
        put(dest/'tables.json',data)
        put(dest/'analysis.json',report)
        put(dest/'binding.json',engine.binding)
        counts=dict(scalar_PQ=engine.engine.metric_calls,supplementary=engine.supplementary_calls,
            embeddings=engine.embedding_calls,additional_CLAP_repeat=1)
        # Check durable CLAP recovery, then reopen the full execution.
        ep=Path(data['receipts'][-1]['embedding']['path']); completion=ep.with_name('complete.json')
        completion.unlink(); engine.close(); engine=FixedSyntheticExecution(directory,**kwargs)
        reopened=engine.tables()
        check('resume_scores_embeddings_equal',reopened['scores']==data['scores'] and reopened['embeddings']==data['embeddings'])
        check('resume_performs_zero_metric_calls',engine.engine.metric_calls==0 and engine.embedding_calls==0 and engine.supplementary_calls==0)
        check('durable_embedding_completion_recovered',completion.exists())
        raw=ep.read_bytes(); changed=read(ep); changed['value'][0]+=.01; ep.write_text(json.dumps(changed))
        reject('embedding_tamper_rejected',lambda:engine.embedding(clean)) if ep==Path(data['receipts'][9]['embedding']['path']) else None
        # The last receipt belongs to the second source's clean waveform.
        last_clean=Path(fixture['paths'][manifest[-1]['sample_id']]['C'])
        reject('changed_completed_embedding_rejected',lambda:engine.embedding(last_clean))
        ep.write_bytes(raw)
        # Inject an interruption for an unscored generated waveform only.
        pending=directory/'fixed'/'interrupted-fixture.wav'; write_pcm(pending,x*.321)
        request=dict(audio=sha(pending),binding_sha256=hash_value(engine.binding))
        place=engine.root/'embeddings'/hash_value(request); place.mkdir()
        put(place/'intent.json',dict(utc=now(),request=request,interruption_fixture=True))
        reject('ambiguous_embedding_refuses_retry',lambda:engine.embedding(pending))
        check('ambiguous_embedding_never_calls_encoder',engine.embedding_calls==0 and not (place/'result.json').exists())
        result=dict(status='PASS' if all(c['passed'] for c in checks) else 'FAIL',
            checks=checks,total=len(checks),passed=sum(c['passed'] for c in checks),
            new_calls=counts,reused_scalar_PQ_calls=4,synthetic_sources=2,real_trials=0,
            official_audio_read=False,new_gpu_hours=0,external_parity_verified=False,
            fad_unique_array_evaluations=cached_fad.cache_info().misses,
            limitation='Short generated signals validate pipeline execution only; no method/benchmark evidence.')
    except BaseException as exc:
        result=dict(status='FAIL',checks=checks,total=len(checks),passed=sum(c['passed'] for c in checks),
            message=redact(str(exc)),traceback=redact(traceback.format_exc()),
            official_audio_read=False,new_gpu_hours=0)
    finally:
        if engine is not None: engine.close()
        result.update(utc=now(),wall_s=time.monotonic()-ctx['start'])
        put(dest/'result.json',result)
        record(ctx,'v16_b1_fixed_file_controls',[p for p in sorted(dest.iterdir()) if p.is_file()],
            status=result['status'],split='generated_synthetic_audio',seed=20261108)
    print(json.dumps({k:v for k,v in result.items() if k not in ('checks','traceback')}),flush=True)
    assert result['status']=='PASS'


if __name__=='__main__': main()
