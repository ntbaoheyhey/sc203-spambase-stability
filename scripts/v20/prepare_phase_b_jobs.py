"""Package recovery and baseline-only calibration without reading B1 values."""
import argparse
import hashlib
import json
from pathlib import Path
from pack_job import pack,BASE

ROOT=BASE.parent
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def metric_bundle():
    files={p:('scripts/v20/'+p) for p in ['metric_runtime.py','kaggle_runtime.py']}
    files.update({p:'vendor/sonicmaster/evaluation/'+p for p in ['evaluate_control_multiple_degs_mass.py','extract_kl_ssim_mass.py']})
    files.update({'upstream_runtime.py':'scripts/v16/upstream_runtime.py','paired_metrics.py':'src/sonic_panel/metrics.py','refine_metrics.py':'src/sonic_refine/metrics.py'})
    pins=read('outputs/v5_panel_20261106T025157Z/accounts/offline-download/outputs/v5_panel_20261106T025157Z/b1/offline-assets/model-pins.json')
    spec=dict(metric_pins=[p for p in pins if 'sha256' in p],metric_sources=sorted(files))
    return files,spec

def recovery():
    for i,account in enumerate(('aajayagh','lquangnhtt'),1):
        old=BASE/('inputs-'+str(i));spec=read(old/'inputs.json')
        assert read(old/'collection.json')['status']=='ERROR'
        assert 'HTTP Error 502' in (old/'collected/kernel.redacted.log').read_text()
        previous=read(old/'submission.json')['ref'].removeprefix('/code/')
        spec['worker_timeout_s']=10000
        print(pack('inputs-'+str(i)+'-parquet',account,{'parquet_worker.py':'scripts/v20/parquet_worker.py'},
            'from parquet_worker import main\nmain(bundle["spec"])',spec,timeout=10800,kernels=[previous]))

def calibration():
    selected=read(ROOT/'step0/intent.json')['parity_ids'];assert len(selected)==50
    manifest={r['sample_id']:r for r in read(ROOT/'official-execution-preflight-v2/test_manifest.json')['rows']}
    local=ROOT/'local-only/b1-official-fixed'
    references={}
    for p in (local/'renders/references').glob('*/result.json'):
        r=read(p);references[r['specification']['source_sha256']]=r['audio']['sha256']
    for sid in selected:
        for pin in manifest[sid]['audio'].values():
            if pin['original_frames']==1320960:references[pin['sha256']]=pin['sha256']
    wanted={manifest[s]['audio'][b]['sha256'] for s in selected for b in ('input','vae','sonicmaster','clean')}
    assert wanted<=set(references)
    baseline_hashes={references[h] for h in wanted}
    # Inspect metadata intents only, then open numeric results ONLY for baseline hashes.
    cache={}
    for kind in ('scalar_pq','supplementary','embedding'):
        for p in (local/'scores'/kind).glob('*/intent.json'):
            intent=read(p);req=intent['request']
            if req['audio_sha256'] not in baseline_hashes:continue
            if req.get('clean_sha256') and req['clean_sha256'] not in baseline_hashes:continue
            key=(kind,req['audio_sha256'],req.get('clean_sha256'),tuple(req.get('attributes',[])))
            result=p.with_name('result.json');seal=read(p.with_name('complete.json'))
            assert sha(result)==seal['result_sha256']
            cache[key]=read(result)['value']
    rows=[]
    for sid in selected:
        original=manifest[sid];audio={b:dict(sha256=pin['sha256'],prefix_sha256=references[pin['sha256']]) for b,pin in original['audio'].items()}
        clean=audio['clean']['prefix_sha256'];attrs=original['attributes'];expected={}
        for b in ('input','vae','sonicmaster'):
            h=audio[b]['prefix_sha256']
            scalar=cache['scalar_pq',h,clean,tuple(attrs)]
            extra=cache['supplementary',h,clean,()]
            embedding=cache['embedding',h,None,()]
            expected[b]=dict(ssim=scalar['ssim'],kl_x1000=scalar['kl_x1000'],pq=scalar['pq'],**scalar['attributes'],**extra,embedding=embedding)
        rows.append(dict(sample_id=sid,source_id=original['source_id'],attributes=attrs,audio=audio,expected=expected))
    files,spec=metric_bundle();files['calibration_worker.py']='scripts/v20/calibration_worker.py';spec.update(rows=rows)
    print(pack('calibration50','aajayagh',files,
        'from kaggle_runtime import configure\nconfigure()\nfrom calibration_worker import main\nmain(bundle["spec"])',spec,
        timeout=21600,kernels=['aajayagh/sonicmaster-1400-infer-'+str(i) for i in range(1,5)]))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('step',choices=['recovery','calibration']);a=p.parse_args()
    (recovery if a.step=='recovery' else calibration)()
