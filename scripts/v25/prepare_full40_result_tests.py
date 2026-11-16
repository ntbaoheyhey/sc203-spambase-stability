"""Package metadata resolver acceptance on Kaggle; no local tests or science."""
import ast,base64,hashlib,json,subprocess,zlib
from datetime import datetime,timezone
from pathlib import Path
from prepare_full40_resume import context,TEST_RUNNER,sha,encoded


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    folder,bundle,resume,inputs=context('ear-pair-e1-v2-r1')
    plan_path=Path('outputs/v25/provenance/ear-pair-e1-v2-r1-continuation-plan.json')
    files={'runlog.py':bundle['files']['runlog.py'],'full40_result.py':Path('scripts/v25/full40_result.py').read_text(),
        'test_full40_result.py':Path('tests/v25/test_full40_result.py').read_text(),
        'full40-result-fixture.json':json.dumps(dict(origin=resume['origin'],plan=json.loads(plan_path.read_text())))}
    job='ear-pair-full40-result-tests-r1';owner='cementtttt';ref=owner+'/sc203-v25-'+job
    spec=dict(bundle['spec'],job=job,account=owner,kernel_ref=ref,
        code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),source_hashes={n:encoded(s) for n,s in files.items()})
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    source=TEST_RUNNER.replace('__BLOB__',blob).replace('test_full40_resume','test_full40_result').replace('full40-resume-tests','full40-result-tests').replace('FULL40_RESUME','FULL40_RESULT').replace('full40_resume_acceptance','full40_result_acceptance')
    for name,body in files.items():
        if name.endswith('.py'):ast.parse(body,filename=name)
    ast.parse(source);target=Path('outputs/v25/jobs')/job;target.mkdir(exist_ok=False);(target/'run.py').write_text(source)
    meta=dict(id=ref,title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=[])
    m=dict(account=owner,kernel_ref=ref,code_commit=spec['code_commit'],inputs=inputs+[dict(ref=str(plan_path),sha256=sha(plan_path))],
        source_hashes=spec['source_hashes'],script_sha256=sha(target/'run.py'),outputs=[],start_utc=None,end_utc=None,
        gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=600,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='full40-result-tests/result.json',collect_roots=['full40-result-tests'],phase='acceptance',code='E1')
    for name,value in [('manifest.json',m),('kernel-metadata.json',meta)]:
        (target/name).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps(dict(job=job,status='PREPARED',tests=9)))


if __name__=='__main__':main()
