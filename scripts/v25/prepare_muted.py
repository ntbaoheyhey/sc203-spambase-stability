"""Package re-separation validation; leave already committed ear packages intact."""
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
    prior=unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    t5=unpack(Path('outputs/v25/jobs/t5-assets-r2/run.py'))
    scoring=unpack(Path('outputs/v25/jobs/w3-score-p0-r1/run.py'))
    files={name:prior['files'][name] for name in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json']}
    paths={'ear_pair_worker.py':'scripts/v25/ear_pair_worker.py','ear_transport.py':'src/v25/toolkit/ear_transport.py',
        'artifact_features.py':'src/v25/toolkit/artifact_features.py','detectors.py':'src/v25/toolkit/detectors.py',
        'align.py':'src/v25/toolkit/align.py','injections.py':'src/v25/toolkit/injections.py',
        'ear_validation.py':'src/v25/toolkit/ear_validation.py','runlog.py':'src/v25/engine/runlog.py',
        'muted_stems.py':'src/v25/toolkit/muted_stems.py','stems.py':'src/v25/toolkit/stems.py',
        'test_muted_stems.py':'tests/v25/test_muted_stems.py','test_ear_validation.py':'tests/v25/test_ear_validation.py'}
    files.update({name:Path(path).read_text() for name,path in paths.items()})
    for name,source in files.items():
        if name.endswith('.py'):ast.parse(source,filename=name)
    ids=[r['source_id'] for r in sorted(data['rows'],key=lambda r:hashlib.sha256(('20261115:ML-pilot:'+r['source_id']).encode()).hexdigest())[:4]]
    job='ear-pair-e2m-pilot-r1';account='lquangnhtt';ref=account+'/sc203-v25-'+job
    protocol=Path('docs/v25/learn/MUTED_INSTRUMENT.md')
    spec=dict(job=job,account=account,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        source_ids=ids,cohort_sha256=data['cohort_sha256'],assets_sha256=sha(assets),protocol_sha256=sha(protocol),
        code='E2m',phase='pilot',demucs_checkpoints=t5['spec']['demucs_checkpoints'],analysis_wheels=t5['spec']['analysis_wheels'],
        precision_policy=dict(separator='HTDemucs FP32, TF32 allowed as pinned T6', active_device='cuda:0',
            allocated_gpus=2, evaluator='ViSQOL pinned CPU', quota_unit='session-hour', gpu_hour_unit='allocated GPU-hour'),
        visqol=scoring['spec']['visqol'],bootstrap=prior['spec']['offline_bootstrap'],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    source='''import base64,json,zlib,sys,subprocess,tarfile,hashlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    bundle=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for name,source in bundle['files'].items():Path(name).write_text(source)
    sys.path.insert(0,str(Path.cwd()))
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(bundle['spec']['bootstrap'])
    def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
    pin=bundle['spec']['analysis_wheels']
    archives=[p for p in Path('/kaggle/input').rglob('analysis-wheels.bin') if sha(p)==pin['archive_sha256']]
    assert archives
    target=Path('analysis-wheels');target.mkdir()
    with tarfile.open(archives[0]) as tar:
        assert all(m.isfile() and Path(m.name).name==m.name for m in tar.getmembers())
        tar.extractall(target,filter='data')
    wheels=[]
    for item in pin['files']:
        path=target/item['filename'];assert sha(path)==item['sha256'];wheels.append(str(path))
    subprocess.run([sys.executable,'-m','pip','install','-q','--no-index','--no-deps',*wheels],check=True)
    import torch
    torch.backends.cuda.matmul.allow_tf32=True;torch.backends.cudnn.allow_tf32=True
    with Path('ear-gate-tests.log').open('w') as log:
        subprocess.run([sys.executable,'-m','unittest','test_muted_stems','test_ear_validation','-v'],stdout=log,stderr=log,check=True)
    from ear_pair_worker import main
    main(bundle['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(source);folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=True)
    if (folder/'manifest.json').exists():
        previous=json.loads((folder/'manifest.json').read_text())
        assert previous['status']=='PREPARED' and previous['start_utc'] is None, 'Never rebind a submitted package'
    (folder/'run.py').write_text(source)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=True,enable_internet=False,
        dataset_sources=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110','lquangnhtt/sc203-v25-analysis-wheels'],
        kernel_sources=[parent['kernel_ref'],'lquangnhtt/sc203-v25-t6-vocals-train198-r1',
            'lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110'])
    manifest=dict(account=account,kernel_ref=ref,code_commit=spec['code_commit'],
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in [assets,protocol,Path('outputs/v25/jobs/t5-assets-r2/run.py')]],
        source_hashes=spec['source_hashes'],script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,
        gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=3600,attempt=1,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path='ear-pair/result.json',
        collect_roots=['ear-pair','ear-gate-tests.log','runtime-lock.json'],source_ids=ids,
        phase='pilot',code='E2m',precision_policy=spec['precision_policy'],budget_scope='mentor diagnosis; separate from Phase A',
        scientific_claim='feasibility only; re-separated mixture candidates; no adopted ear')
    for name,row in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:
        (folder/name).write_text(json.dumps(row,indent=2)+'\n')
    print(json.dumps(dict(job=job,sources=ids,status='PREPARED')))


if __name__=='__main__':main()
