"""Fixed baseline R2 474-source CPU scoring, separate from any method selection."""
from full_metric_runtime import *
import resource
import traceback
from threadpoolctl import threadpool_limits


def main():
    ctx=c.launch('r2-alt-cpu-score','scripts/v15/score_r2_alt.py',parameters={'scope':'fixed_baseline474','inference_device':'MPS','metric_device':'CPU'})
    locks=[c.mutex('r2-alt-scoring'),c.mutex('heavy-cpu-slot-1')]
    limits=threadpool_limits(limits=1);torch.set_num_threads(2)
    torch.manual_seed(15007);np.random.seed(15007)
    c.os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_DATASETS_OFFLINE='1')
    dest=c.OUT/'r2-alt-cpu-metrics';dest.mkdir(exist_ok=False)
    result={'utc':c.now(),'status':'running','scope':'fixed_baseline474','expected':474,'completed':0,
            'inference_device':'mps','metric_device':'cpu','label':'DEVICE DEVIATION',
            'baseline_test83_scoring_authorized':True,'new_method_test_scored':False,'selection_on_test':False}
    try:
        approval=authorization();mapping,evidence=verified_shards()
        preflight=c.OUT/'original-clap-preflight/result.json'
        assert c.read(preflight)['status']=='PASS','Original CLAP must pass upstream validation first'
        rows=load_roster('fixed_baseline474',True)
        independent=set(r['id'] for r in sorted(rows,key=lambda r:c.hashlib.sha256((str(r['source_id'])+'v15-full-independent').encode()).hexdigest())[:48])
        c.put(dest/'plan.json',{'utc':c.now(),'rows':rows,'scope':'fixed_baseline474','authorization':approval,
            'amendment':committed(c.DOCS/'PREREG_v15_R2_BASELINE_AUTHORIZED.md'),'shards':evidence,
            'independent_ids':sorted(independent),'metric_runtime':c.artifact('scripts/v15/full_metric_runtime.py'),
            'r1_lock':c.artifact(c.V8/'r1-lock.json'),'original_clap_preflight':c.artifact(preflight),
            'original_fad_device':'cpu','v5_fad_version':'CPU_v2',
            'test83_policy':'Fixed baselines only; no selection or new method scoring','seed':15007})
        pq,clap,hf,coverage=load_metrics()
        original,original_coverage=load_original_clap()
        c.put(dest/'model-coverage.json',{'current':coverage,'original':original_coverage})
        receipts=[];checks=[]
        for i,row in enumerate(rows):
            c.stop();start=c.time.monotonic()
            assert c.now()<'2026-11-09T00:00:00'
            inp,baseline,target,adapter=waves(row,mapping)
            for role,wave in [('input',inp),('baseline',baseline),('target',target)]:
                folder=dest/'metrics'/role;folder.mkdir(parents=True,exist_ok=True)
                rp=folder/(row['id']+'.json')
                c.put(folder/(row['id']+'-intent.json'),{'utc':c.now(),'id':row['id'],'source_id':row['source_id'],
                    'role':role,'scope':'fixed_baseline474','v11_split':row['v11_split'],'no_retry':True})
                metrics,intermediate=score(wave,target,row['specifics'])
                mono=librosa.resample(wave.mean(0),orig_sr=44100,target_sr=48000,res_type='soxr_hq')
                metrics['pq']=pq(mono);embedding=clap(mono)
                tiny,seed=original(mono,row['id'])
                assert embedding.shape==(512,) and np.isfinite(embedding).all()
                ep=folder/(row['id']+'.npy')
                with ep.open('xb') as f:np.save(f,embedding,allow_pickle=False)
                origdir=dest/'original_clap'/role;origdir.mkdir(parents=True,exist_ok=True)
                op=origdir/(row['id']+'.npy')
                with op.open('xb') as f:np.save(f,tiny,allow_pickle=False)
                c.put(op.with_suffix('.json'),{'utc':c.now(),'id':row['id'],'role':role,'embedding_sha256':c.sha(op),
                    'seed':seed,'device':'cpu','checkpoint_sha256':original_coverage['checkpoint']['sha256']})
                check=None
                if row['id'] in independent:
                    check=metric_check(wave,target,row,metrics)
                    error=float(np.max(np.abs(hf(wave)-embedding)))
                    check.update(clap_max_abs_error=error,clap_tolerance=1e-4,clap_pass=error<=1e-4)
                    checks.append({'id':row['id'],'role':role,**check})
                c.put(rp,{'utc':c.now(),'id':row['id'],'source_id':row['source_id'],'role':role,
                    'v11_split':row['v11_split'],'scope':'fixed_baseline474','metrics':metrics,'intermediate':intermediate,
                    'embedding_sha256':c.sha(ep),'waveform_pcm_sha256':c.hashlib.sha256(wave.tobytes()).hexdigest(),
                    'inference_receipt':mapping[row['id']]['outputs']['audio'] if role=='baseline' else None,
                    'device':{'inference':'mps','metrics':'cpu'},'adapter':adapter,'independent':check})
                receipts.append(c.artifact(rp))
                if check:
                    assert check['pass'] and check['clap_pass'],'Independent metric check failed; do not change tolerance'
            result['completed']=i+1
            print(json.dumps({'utc':c.now(),'stage':'r2-alt-cpu-score','completed':i+1,'expected':474,'id':row['id'],'seconds':c.time.monotonic()-start}),flush=True)
        result.update(status='complete',receipts=receipts,independent_checks=checks,
            independent_sources=len(independent),rows=[r['id'] for r in rows])
    except BaseException as error:
        result.update(status='blocked',error_type=type(error).__name__,reason=c.redact(str(error)),traceback=c.redact(traceback.format_exc()))
    finally:
        result.update(utc_finished=c.now(),wall_s=c.time.monotonic()-ctx['start'],cpu_s=c.time.process_time()-ctx['cpu_start'],peak_ram_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        c.put(dest/'result.json',result);c.record(ctx,'v15_r2_alt_cpu_metrics',[dest/'result.json'],status=result['status'])
    print(json.dumps({k:v for k,v in result.items() if k not in ['receipts','independent_checks','rows','traceback']}),flush=True)


if __name__=='__main__':main()
