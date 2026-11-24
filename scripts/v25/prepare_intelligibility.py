"""Package the first ASR pilot without model or audio access on the Mac."""
import ast
import base64
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib
from prepare_ear_pair import verified,sha
from prepare_t0 import unpack


def main():
    assets,parent,data=verified('t5-assets-r2','t5-assets/result.json')
    models,model_parent,_=verified('machine-assets-r1','machine-assets/result.json')
    prior=unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    scoring=unpack(Path('outputs/v25/jobs/w3-score-p0-r1/run.py'))
    files={name:prior['files'][name] for name in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json']}
    for name,path in {
        'intelligibility.py':'src/v25/toolkit/intelligibility.py',
        'intelligibility_worker.py':'scripts/v25/intelligibility_worker.py',
        'test_intelligibility.py':'tests/v25/test_intelligibility.py',
        'ear_transport.py':'src/v25/toolkit/ear_transport.py',
        'ear_validation.py':'src/v25/toolkit/ear_validation.py',
        'injections.py':'src/v25/toolkit/injections.py','runlog.py':'src/v25/engine/runlog.py'}.items():
        files[name]=Path(path).read_text()
    for name,source in files.items():
        if name.endswith('.py'):ast.parse(source,filename=name)
    ids=[r['source_id'] for r in sorted(data['rows'],key=lambda r:hashlib.sha256(('20261115:ML-pilot:'+r['source_id']).encode()).hexdigest())[:4]]
    job='ear-pair-intelligibility-pilot-r1';account='lquangnhtt';ref=account+'/sc203-v25-'+job
    protocol=Path('docs/v25/learn/INTELLIGIBILITY.md')
    spec=dict(job=job,account=account,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        source_ids=ids,cohort_sha256=data['cohort_sha256'],assets_sha256=sha(assets),models_sha256=sha(models),
        model_revision='973afd24965f72e36ca33b3055d56a652f456b4d',protocol_sha256=sha(protocol),
        phase='pilot',device='cuda:0',visqol=scoring['spec']['visqol'],bootstrap=prior['spec']['offline_bootstrap'],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    source='''import base64,json,zlib,sys,subprocess
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    bundle=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for name,source in bundle['files'].items():Path(name).write_text(source)
    sys.path.insert(0,str(Path.cwd()))
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(bundle['spec']['bootstrap'])
    with Path('asr-tests.log').open('w') as log:
        subprocess.run([sys.executable,'-m','unittest','test_intelligibility','-v'],stdout=log,stderr=log,check=True)
    from intelligibility_worker import main
    main(bundle['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(source);folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False)
    (folder/'run.py').write_text(source)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=True,enable_internet=False,
        dataset_sources=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'],
        kernel_sources=[parent['kernel_ref'],model_parent['kernel_ref'],'lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110'])
    manifest=dict(account=account,kernel_ref=ref,code_commit=spec['code_commit'],
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in [assets,models,protocol,Path('docs/v25/HYPOTHESES.md')]],
        source_hashes=spec['source_hashes'],script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,
        gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=3600,attempt=1,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path='intelligibility/result.json',
        collect_roots=['intelligibility','asr-tests.log','runtime-lock.json'],source_ids=ids,
        phase='pilot',code='EINT',scientific_claim='feasibility only; ASR instability is not human intelligibility',
        budget_scope='mentor diagnosis; separate from Phase A')
    for name,row in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:
        (folder/name).write_text(json.dumps(row,indent=2)+'\n')
    print(json.dumps(dict(job=job,sources=ids,cap_quota_hours=1,status='PREPARED')))


if __name__=='__main__':main()
