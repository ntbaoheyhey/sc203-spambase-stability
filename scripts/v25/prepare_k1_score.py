"""Two pinned CPU scoring jobs; each keeps both variants of six sources."""
import argparse,ast,base64,hashlib,json,subprocess,zlib
from pathlib import Path
from datetime import datetime,timezone
from prepare_t0 import unpack


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser();p.add_argument('part',type=int,choices=[0,1]);a=p.parse_args()
    inf=Path('outputs/v25/jobs/k1-inference-r1');m=json.loads((inf/'manifest.json').read_text());r=inf/'collected/k1-inference/result.json'
    assert m['status']=='COMPLETE' and any(o['path']==str(r) and o['sha256']==sha(r) for o in m['outputs'])
    job=f'k1-score-p{a.part}-r1';ref='lquangnhtt/sc203-v25-'+job;folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False)
    old=unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'));files=old['files'];spec=old['spec']
    files.pop('t0_score_worker.py')
    for n,path in {'k1_score_worker.py':'scripts/v25/k1_score_worker.py','segments.py':'src/v25/toolkit/segments.py',
        'align.py':'src/v25/toolkit/align.py','detectors.py':'src/v25/toolkit/detectors.py','artifact_features.py':'src/v25/toolkit/artifact_features.py'}.items():files[n]=Path(path).read_text()
    for n,s in files.items():
        if n.endswith('.py'):ast.parse(s,filename=n)
    cp=Path('outputs/v25/cohorts/k1_train12.json');cohort=json.loads(cp.read_text())
    spec.update(job=job,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        part=a.part,source_ids=cohort['source_ids'][a.part::2],cohort_sha256=sha(cp),inference_sha256=sha(r),
        stage_sha256=sha('outputs/v25/jobs/k1-stage-r1/collected/k1-stage/result.json'))
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='''import base64,json,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():
        p=Path(n);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(b['spec']['offline_bootstrap'])
    from stage_metric_cache import main as stage
    stage(b['spec'])
    from k1_score_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(code);(folder/'run.py').write_text(code)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,
        enable_gpu=False,enable_internet=False,dataset_sources=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'],
        kernel_sources=[m['kernel_ref'],'lquangnhtt/sc203-v25-k1-stage-r1','lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110'])
    manifest=dict(account='lquangnhtt',kernel_ref=ref,code_commit=spec['code_commit'],inputs=[dict(ref=m['kernel_ref'],sha256=spec['inference_sha256'])],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,
        gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=43200,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='k1-score/result.json',collect_roots=['k1-score','runtime-lock.json'])
    for n,d in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:(folder/n).write_text(json.dumps(d,indent=2)+'\n')
    print(json.dumps(dict(job=job,n_sources=6,n_items=12)))


if __name__=='__main__':main()
