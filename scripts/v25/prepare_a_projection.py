"""Package timing-only projection after the pilot is complete; no quality reads."""
import ast,base64,hashlib,json,subprocess,sys,zlib
from datetime import datetime,timezone
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'v24'))
from kaggle_access import authenticate,quota


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    root=Path('outputs/v25/jobs/a-pilot-lquangnhtt-r1')
    manifest=json.loads((root/'manifest.json').read_text());path=root/'collected/a-inference/result.json'
    assert manifest['status']=='COMPLETE' and any(o['path']==str(path) and o['sha256']==sha(path) for o in manifest['outputs'])
    pilot=json.loads(path.read_text());assert pilot['n_items']==116 and pilot['status']=='COMPLETE_A_PILOT'
    matrix=Path('outputs/v25/cohorts/a_configs_requested.json');cohort=Path('outputs/v25/cohorts/a_train64.json')
    assert pilot['matrix_sha256']==sha(matrix) and pilot['cohort_sha256']==sha(cohort)
    assert manifest.get('quota_before') and manifest.get('quota_after')
    snapshots={}
    for owner in ['aajayagh','lquangnhtt']:
        snapshots[owner]=dict(observed_utc=datetime.now(timezone.utc).isoformat(),**quota(authenticate(owner)))
    job='a-projection-r1';ref='lquangnhtt/sc203-v25-'+job
    spec=dict(job=job,account='lquangnhtt',kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        matrix=json.loads(matrix.read_text()),cohort_rows=json.loads(cohort.read_text())['rows'],
        pilot_timing_rows=dict(rows=[dict(params=r['params'],item_id=r['item_id'],file=r['file'],sha256=r['sha256'],
            record=dict(wall_s=r['record']['wall_s']),export_s=r['export_s']) for r in pilot['rows']]),
        pilot_wall_s=pilot['wall_s'],pilot_account_quota_delta=manifest['account_quota_used_delta_hours'],
        available_quota={owner:q['available_hours'] for owner,q in snapshots.items()},quota_snapshots=snapshots,
        pilot_result_sha256=sha(path),matrix_sha256=sha(matrix),cohort_sha256=sha(cohort))
    files={n:Path(p).read_text() for n,p in {'a_projection_worker.py':'scripts/v25/a_projection_worker.py',
        'test_a_projection.py':'tests/v25/test_a_projection.py','runlog.py':'src/v25/engine/runlog.py'}.items()}
    for name,source in files.items():ast.parse(source,filename=name)
    files['projection-fixture.json']=json.dumps(dict(matrix=spec['matrix'],cohort_rows=spec['cohort_rows']))
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='''import base64,json,sys,zlib,subprocess
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    with Path('projection-tests.log').open('w') as log:
        subprocess.run([sys.executable,'test_a_projection.py'],stdout=log,stderr=subprocess.STDOUT,check=True)
    from a_projection_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(code);folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(code)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=[])
    m=dict(account=spec['account'],kernel_ref=ref,code_commit=spec['code_commit'],
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in [path,matrix,cohort]],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},script_sha256=sha(folder/'run.py'),
        outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,
        timeout_s=600,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),result_path='a-projection/result.json',
        collect_roots=['a-projection','projection-tests.log'],quality_numbers_read=0)
    for n,v in [('manifest.json',m),('kernel-metadata.json',metadata)]:(folder/n).write_text(json.dumps(v,indent=2)+'\n')
    print(json.dumps(dict(job=job,phase_a_budget_quota_hours=32,quality_numbers_read=0)))


if __name__=='__main__':main()
