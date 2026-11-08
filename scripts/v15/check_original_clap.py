"""Verify the original paper CLAP path before any 474-source baseline scoring."""
from full_metric_runtime import *
from threadpoolctl import threadpool_limits
import traceback


def main():
    ctx=c.launch('original-clap-preflight','scripts/v15/check_original_clap.py')
    locks=[c.mutex('r2-alt-scoring'),c.mutex('heavy-cpu-slot-1')]
    limits=threadpool_limits(limits=1);torch.set_num_threads(2)
    c.os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_DATASETS_OFFLINE='1')
    dest=c.OUT/'original-clap-preflight';dest.mkdir()
    result={'utc':c.now(),'status':'running','new_cohort_scored':False,'test_scored':False}
    try:
        authorization()
        # Initialize the pinned HTSAT architecture using the already verified loader.
        pin=next(p for p in c.read(old.CONT/'metric-download-complete.json')['models'] if 'clap' in p['repo'])
        assert c.sha(pin['data']['path'])==pin['expected_sha256']
        base,_=old.load_clap(Path(pin['data']['path']));del base;gc.collect()
        scorer,coverage=load_original_clap()
        checks=[]
        rng=np.random.default_rng(15007)
        for length in [16000,480000,1437780]:
            mono=rng.normal(0,.1,length).astype(np.float32)
            actual,seed=scorer(mono,'synthetic-'+str(length))
            expected=scorer.upstream_hook(mono,'synthetic-'+str(length))
            error=float(np.max(np.abs(actual-expected)))
            checks.append({'kind':'synthetic','samples':length,'max_abs_error':error,'tolerance':1e-7,'pass':error<=1e-7})
            assert error<=1e-7
        validation=c.read(c.V12/'pilot-rows.json')
        rows=sorted(validation,key=lambda r:c.hashlib.sha256((str(r['source_id'])+'v13-device-audit').encode()).hexdigest())[:8]
        for row in rows:
            c.stop()
            inp,baseline,target=old.waves(row)
            mono=librosa.resample(baseline.mean(0),orig_sr=44100,target_sr=48000,res_type='soxr_hq')
            actual,seed=scorer(mono,row['id'])
            expected=scorer.upstream_hook(mono,row['id'])
            error=float(np.max(np.abs(actual-expected)))
            rp=dest/(row['id']+'.json')
            c.put(rp,{'utc':c.now(),'id':row['id'],'source_id':row['source_id'],'kind':'reused_validation64',
                      'seed':seed,'max_abs_error':error,'tolerance':1e-7,'pass':error<=1e-7,
                      'embedding':actual.tolist(),'waveform_pcm_sha256':c.hashlib.sha256(baseline.tobytes()).hexdigest()})
            checks.append(c.read(rp));assert error<=1e-7
            print('original CLAP hook equivalence',len(checks)-3,'/8',flush=True)
        result.update(status='PASS',coverage=coverage,checks=checks,validation_sources=len(rows),
                      caveat='Same upstream operators and weights; verifies hook/preprocessing compatibility, not an independent neural implementation')
    except BaseException as error:
        result.update(status='blocked',error_type=type(error).__name__,reason=c.redact(str(error)),traceback=c.redact(traceback.format_exc()))
    finally:
        result.update(utc_finished=c.now(),wall_s=c.time.monotonic()-ctx['start'])
        c.put(dest/'result.json',result);c.record(ctx,'v15_original_clap_preflight',[dest/'result.json'],status=result['status'])
    print(json.dumps({k:v for k,v in result.items() if k not in ['checks','coverage','traceback']}),flush=True)


if __name__=='__main__':main()
