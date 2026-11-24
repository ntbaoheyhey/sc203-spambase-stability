"""Pin the 4-source machine-ear pilot only after verified TRAIN C/Cv assets."""
import argparse,ast,base64,hashlib,json,subprocess,zlib
from datetime import datetime,timezone
from pathlib import Path
from prepare_t0 import unpack


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def verified_result(job,rel):
    path=Path('outputs/v25/jobs')/job/'collected'/rel
    manifest=json.loads(path.parents[len(Path(rel).parts)].joinpath('manifest.json').read_text())
    assert manifest['status']=='COMPLETE' and any(o['path']==str(path) and o['sha256']==sha(path) for o in manifest['outputs'])
    return path,manifest


def main():
    p=argparse.ArgumentParser();p.add_argument('--assets-job',default='t5-assets-r2');a=p.parse_args()
    assets,am=verified_result(a.assets_job,'t5-assets/result.json')
    models,mm=verified_result('machine-assets-r1','machine-assets/result.json')
    wheel_receipt=Path('outputs/v25/provenance/machine_wheels_lquangnhtt.json');receipt=json.loads(wheel_receipt.read_text())
    assert receipt['private_verified'] and not receipt['error']
    protocol=Path('docs/v25/MACHINE_LISTENING_PROTOCOL.md');prompt=protocol.read_text().split('```text\n',1)[1].split('\n```',1)[0]
    old=unpack(Path('outputs/v25/jobs/t0-acceptance-r1/run.py'))
    files={'kaggle_runtime.py':old['files']['kaggle_runtime.py']}
    for name,path in {'injections.py':'src/v25/toolkit/injections.py','machine_ears.py':'src/v25/toolkit/machine_ears.py',
        'machine_listener_worker.py':'scripts/v25/machine_listener_worker.py','runlog.py':'src/v25/engine/runlog.py',
        'ear_validation.py':'src/v25/toolkit/ear_validation.py','test_ear_validation.py':'tests/v25/test_ear_validation.py',
        'test_machine_ears.py':'tests/v25/test_machine_ears.py','k0_regeneration_worker.py':'scripts/v25/k0_regeneration_worker.py'}.items():files[name]=Path(path).read_text()
    for name,source in files.items():ast.parse(source,filename=name)
    cohort=Path('outputs/v25/cohorts/t5_train40.json');rows=json.loads(assets.read_text())['rows']
    ids=[r['source_id'] for r in sorted(rows,key=lambda r:hashlib.sha256(('20261115:ML-pilot:'+r['source_id']).encode()).hexdigest())[:4]]
    job='machine-listener-pilot-r1';ref='lquangnhtt/sc203-v25-'+job
    spec=dict(job=job,account='lquangnhtt',kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        phase='pilot',source_ids=ids,cohort_sha256=sha(cohort),assets_sha256=sha(assets),models_sha256=sha(models),
        prompt=prompt,prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),protocol_sha256=sha(protocol),
        runtime_sha256=sha('outputs/v25/jobs/k0-stage-lquangnhtt-r1/collected/k0-stage/result.json'),
        wheels=json.loads(old['files']['wheels-expected.json']),machine_wheels=json.loads(models.read_text()))
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='''import base64,json,os,sys,zlib,subprocess,tarfile
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from k0_regeneration_worker import sha
    runtime=[p.parent for p in Path('/kaggle/input').rglob('k0-stage/result.json') if sha(p)==b['spec']['runtime_sha256']]
    assert len(runtime)==1
    for pin in b['spec']['wheels']['files']:assert sha(runtime[0]/'wheels'/pin['filename'])==pin['sha256']
    os.environ['PIP_NO_INDEX']='1';os.environ['PIP_FIND_LINKS']=str(runtime[0]/'wheels')
    from kaggle_runtime import configure
    configure()
    pin=b['spec']['machine_wheels']
    # Both the asset kernel and its private wheel mirror may expose this archive.
    # Every accepted match has the same full SHA256; choose deterministically.
    archives=sorted(p for p in Path('/kaggle/input').rglob('machine-wheels.bin') if sha(p)==pin['wheel_archive_sha256'])
    assert archives, 'Missing hash-verified machine wheel archive'
    print('IDENTICAL_MACHINE_WHEEL_MOUNTS',len(archives),flush=True)
    wheels=Path('ear-wheels');wheels.mkdir()
    with tarfile.open(archives[0]) as tar:
        assert all(m.isfile() and Path(m.name).name==m.name for m in tar.getmembers())
        tar.extractall(wheels,filter='data')
    for item in pin['wheels']:assert sha(wheels/item['filename'])==item['sha256']
    required=[str(wheels/item['filename']) for item in pin['wheels'] if item['filename'].startswith('pyworld-')]
    subprocess.run([sys.executable,'-m','pip','install','-q','--no-index','--no-deps',*required],check=True)
    with Path('machine-ear-tests.log').open('w') as log:
        subprocess.run([sys.executable,'test_machine_ears.py'],stdout=log,stderr=subprocess.STDOUT,check=True)
        subprocess.run([sys.executable,'test_ear_validation.py'],stdout=log,stderr=subprocess.STDOUT,check=True)
    from machine_listener_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(code);folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(code)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,
        enable_gpu=True,enable_internet=False,dataset_sources=[receipt['ref']],kernel_sources=[am['kernel_ref'],mm['kernel_ref'],'lquangnhtt/sc203-v25-k0-stage-lquangnhtt-r1'])
    manifest=dict(account='lquangnhtt',kernel_ref=ref,code_commit=spec['code_commit'],
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in [assets,models,protocol,cohort,wheel_receipt]],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},script_sha256=sha(folder/'run.py'),
        outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,
        timeout_s=3600,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='machine-listener/result.json',collect_roots=['machine-listener','machine-ear-tests.log','runtime-lock.json'],
        source_ids=ids,pilot_scope='4C sources; E1/E9 three strengths, sham, self, gain, 5s E9; feasibility only')
    for n,v in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:(folder/n).write_text(json.dumps(v,indent=2)+'\n')
    print(json.dumps(dict(job=job,sources=ids,max_calls=80,pilot_is_not_validation_gate=True)))


if __name__=='__main__':main()
