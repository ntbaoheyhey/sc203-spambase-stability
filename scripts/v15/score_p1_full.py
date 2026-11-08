"""Locked scalar/band oracles on train+validation only, never on test83."""
from full_metric_runtime import *
from band_oracle import transform, synthetic_tests
from sonic_panel.metrics import paired_metrics
from threadpoolctl import threadpool_limits
import resource
import traceback

ALPHAS=[0,.25,.5,.75,1,1.25]
METHODS=['alpha_0','alpha_0.25','alpha_0.5','alpha_0.75','alpha_1','alpha_1.25','K4','K8','K16']


def main():
    ctx=c.launch('p1-full-cpu-score','scripts/v15/score_p1_full.py',
                 parameters={'scope':'p1_trainval329','alphas':ALPHAS,'K':[4,8,16],'seed':15007})
    locks=[c.mutex('r2-alt-scoring'),c.mutex('heavy-cpu-slot-1')]
    limits=threadpool_limits(limits=1);torch.set_num_threads(2)
    torch.manual_seed(15007);np.random.seed(15007)
    c.os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_DATASETS_OFFLINE='1')
    dest=c.OUT/'p1-full-cpu-metrics';dest.mkdir()
    result={'utc':c.now(),'status':'running','scope':'p1_trainval329','expected':329,'completed':0,
            'test_scored':False,'consumed_scored':False,'label':'DEVICE DEVIATION; target-dependent exploratory oracle'}
    try:
        authorization()
        # Filter the sealed roster before opening any audio or baseline metric.
        rows=load_roster('p1_trainval329')
        assert {r['v11_split'] for r in rows}=={'train','val'}
        independent=set(r['id'] for r in sorted(rows,key=lambda r:c.hashlib.sha256((str(r['source_id'])+'v15-full-independent').encode()).hexdigest())[:17])
        mapping,evidence=verified_shards()
        baseline_root=c.OUT/'r2-alt-cpu-metrics'
        assert c.read(baseline_root/'result.json')['status']=='complete'
        c.put(dest/'plan.json',{'utc':c.now(),'rows':rows,'scope':'p1_trainval329',
            'amendment':committed(c.DOCS/'PREREG_v15_R2_ALT_METRICS.md'),
            'shards':evidence,'independent_ids':sorted(independent),'methods':METHODS,
            'synthetic_tests':synthetic_tests(),'baseline':c.artifact(baseline_root/'result.json'),
            'metric_runtime':c.artifact('scripts/v15/full_metric_runtime.py'),
            'band_transform':c.artifact('scripts/v15/band_oracle.py'),'test83_opened':False})
        pq,clap,hf,coverage=load_metrics()
        c.put(dest/'model-coverage.json',coverage)
        receipts=[];checks=[]
        for i,row in enumerate(rows):
            c.stop();assert c.now()<'2026-11-09T00:00:00'
            assert row['v11_split'] in ('train','val')
            started=c.time.monotonic();inp,baseline,target,adapter=waves(row,mapping)
            for name in METHODS:
                c.stop()
                folder=dest/name;folder.mkdir(exist_ok=True)
                rp=folder/(row['id']+'.json')
                if name == 'alpha_0':
                    role='input'
                    source=baseline_root/'metrics'/role/(row['id']+'.json')
                    old_receipt=c.read(source);ep=source.with_suffix('.npy')
                    assert old_receipt['id']==row['id'] and old_receipt['v11_split']==row['v11_split']
                    assert c.sha(ep)==old_receipt['embedding_sha256']
                    c.put(rp,{'utc':c.now(),'id':row['id'],'source_id':row['source_id'],
                        'v11_split':row['v11_split'],'scope':'p1_trainval329','method':name,
                        'metrics':{m:old_receipt['metrics'][m] for m in ['mel_ssim','mr_stft','lsd','si_sdr','pq']},
                        'embedding':c.artifact(ep),'waveform_pcm_sha256':old_receipt['waveform_pcm_sha256'],
                        'reused_baseline':c.artifact(source),'test_scored':False})
                else:
                    c.put(folder/(row['id']+'-intent.json'),{'utc':c.now(),'id':row['id'],
                        'method':name,'v11_split':row['v11_split'],'scope':'p1_trainval329','no_retry':True})
                    if name.startswith('alpha_'):
                        alpha=float(name.removeprefix('alpha_'))
                        wave=(inp+np.float32(alpha)*(baseline-inp)).astype(np.float32)
                        audits=[]
                    else:
                        wave,audits,choice=transform(inp,baseline,target,int(name[1:]),True)
                    assert wave.shape==target.shape and np.isfinite(wave).all()
                    metrics=paired_metrics(wave,target)
                    mono=librosa.resample(wave.mean(0),orig_sr=44100,target_sr=48000,res_type='soxr_hq')
                    metrics['pq']=pq(mono);emb=clap(mono)
                    check=None
                    if row['id'] in independent:
                        other=scalar_independent.paired(wave,target)
                        errors={m:abs(other[m]-metrics[m]) for m in ['mel_ssim','mr_stft','lsd','si_sdr']}
                        clap_error=float(np.max(np.abs(hf(wave)-emb)))
                        check={'metric_errors':errors,'metric_tolerance':1e-7,'clap_error':clap_error,
                               'clap_tolerance':1e-4,'pass':max(errors.values())<=1e-7 and clap_error<=1e-4}
                        checks.append({'id':row['id'],'method':name,**check})
                    ep=folder/(row['id']+'.npy')
                    with ep.open('xb') as stream:np.save(stream,emb,allow_pickle=False)
                    c.put(rp,{'utc':c.now(),'id':row['id'],'source_id':row['source_id'],
                        'v11_split':row['v11_split'],'scope':'p1_trainval329','method':name,'metrics':metrics,
                        'embedding':c.artifact(ep),'waveform_pcm_sha256':c.hashlib.sha256(wave.tobytes()).hexdigest(),
                        'scalar_loss_checks':len(audits),'max_scalar_loss_excess':max((a['loss_excess'] for a in audits),default=None),
                        'independent':check,'test_scored':False,'label':'target-dependent oracle' if name.startswith('K') else 'fixed scalar blend'})
                    if check:assert check['pass'],'Independent P1 check failed; no tolerance adjustment'
                receipts.append(c.artifact(rp))
            result['completed']=i+1
            print(json.dumps({'utc':c.now(),'stage':'p1-full','completed':i+1,'expected':329,'id':row['id'],'seconds':c.time.monotonic()-started}),flush=True)
        result.update(status='complete',receipts=receipts,independent_checks=checks,independent_sources=len(independent))
    except BaseException as error:
        result.update(status='blocked',error_type=type(error).__name__,reason=c.redact(str(error)),traceback=c.redact(traceback.format_exc()))
    finally:
        result.update(utc_finished=c.now(),wall_s=c.time.monotonic()-ctx['start'],cpu_s=c.time.process_time()-ctx['cpu_start'],
                      peak_ram_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        c.put(dest/'result.json',result);c.record(ctx,'v15_p1_full_cpu_metrics',[dest/'result.json'],status=result['status'])
    print(json.dumps({k:v for k,v in result.items() if k not in ['receipts','independent_checks','traceback']}),flush=True)


if __name__=='__main__':main()
