"""Package only hash-verified long-proxy geometry on its native owner."""
import ast,base64,hashlib,json,subprocess,sys,zlib
from datetime import datetime,timezone
from pathlib import Path
sys.path.insert(0,'scripts/v25')
from prepare_t0 import unpack
from prepare_ear_pair import verified

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    cp=Path('outputs/v26/cohorts/k1plus_train64.json');cohort=json.loads(cp.read_text())
    ip,im,ir=verified('v26-k1plus-inference-long-proxy-r1','k1plus-long/result.json')
    assert ir['status']=='COMPLETE_K1PLUS_LONG_PROXY' and ir['cohort_sha256']==sha(cp) and ir['n_sources']==16
    assert set(ir['source_ids'])==set(cohort['pilot_source_ids'])
    for pin in im['outputs']:assert sha(pin['path'])==pin['sha256']
    test,tm,tr=verified('v26-pilot-tests-r1','pilot-tests/result.json')
    assert tr['all_pass'] and tr['tests']==7 and sha('scripts/v26/pilot_contract.py')==tm['source_hashes']['pilot_contract.py']
    prior=unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    files={n:prior['files'][n] for n in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json']}
    for n,p in {'k1plus_long_score.py':'scripts/v26/k1plus_long_score.py','pilot_contract.py':'scripts/v26/pilot_contract.py',
                'align.py':'src/v25/toolkit/align.py','detectors.py':'src/v25/toolkit/detectors.py','runlog.py':'src/v25/engine/runlog.py'}.items():files[n]=Path(p).read_text()
    for n,s in files.items():
        if n.endswith('.py'):ast.parse(s,filename=n)
    wp=Path('outputs/v25/provenance/wheels_aajayagh.json');w=json.loads(wp.read_text())
    assert w['private_verified'] and w['owner']=='aajayagh' and not w['error']
    job='v26-k1plus-score-long-proxy-r1';ref='aajayagh/sc203-'+job;commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    spec=dict(job=job,kernel_ref=ref,account='aajayagh',code_commit=commit,inference_sha256=sha(ip),cohort_sha256=sha(cp),source_ids=cohort['pilot_source_ids'],offline_bootstrap=dict(prior['spec']['offline_bootstrap'],account='aajayagh'))
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB="'+blob+'"\nif __name__=="__main__":\n    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n    for n,s in b["files"].items():Path(n).write_text(s)\n    sys.path.insert(0,str(Path.cwd()))\n    from offline_bootstrap_worker import main as bootstrap\n    bootstrap(b["spec"]["offline_bootstrap"])\n    from k1plus_long_score import main\n    main(b["spec"])\n'
    ast.parse(code);folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(code)
    meta=dict(id=ref,title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[w['ref']],kernel_sources=[im['kernel_ref']])
    inputs=[cp,ip,wp,test,Path('docs/v26/prereg/K1plus.md')]
    manifest=dict(account='aajayagh',kernel_ref=ref,code_commit=commit,inputs=[dict(ref=str(p),sha256=sha(p)) for p in inputs],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},script_sha256=sha(folder/'run.py'),outputs=[],
        start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=3600,attempt=1,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path='long-score/result.json',collect_roots=['long-score','runtime-lock.json'],
        collect_extra_paths=['long-score/lag-profile.png'],source_ids=cohort['pilot_source_ids'])
    for n,r in [('kernel-metadata.json',meta),('manifest.json',manifest)]:(folder/n).write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(dict(job=job,sources=16,submitted=False)))

if __name__=='__main__':main()
