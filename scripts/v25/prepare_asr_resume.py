"""Resume only missing pilot measurements; no local audio/model execution."""
import argparse
import ast
import base64
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib
from prepare_ear_pair import sha,verified
from prepare_t0 import unpack


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--attempt',type=int,choices=[2,3],default=2)
    parser.add_argument('--tests',action='store_true');args=parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    origin='ear-pair-intelligibility-pilot-r1';old=Path('outputs/v25/jobs')/origin
    manifest=json.loads((old/'manifest.json').read_text())
    assert manifest['status']=='CANCEL_ACKNOWLEDGED' and manifest['failure_class']=='runtime_forecast'
    bundle=unpack(old/'run.py');spec=bundle['spec'];files=bundle['files']
    for name,source in files.items():assert hashlib.sha256(source.encode()).hexdigest()==manifest['source_hashes'][name]
    resume_files={};hashes={};inputs=[]
    for name in ['records.jsonl','checkpoint.json','RUN_REGISTRY.csv']:
        path=old/'collected/intelligibility'/name
        assert any(o['path']==str(path) and o['sha256']==sha(path) for o in manifest['outputs'])
        resume_files[name]=path.read_bytes().decode('utf-8');hashes[name]=sha(path);inputs.append(dict(ref=str(path),sha256=sha(path)))
    rows=[json.loads(line) for line in resume_files['records.jsonl'].splitlines()]
    assert len(rows)==121
    contract={key:spec[key] for key in ['cohort_sha256','assets_sha256','models_sha256','model_revision','protocol_sha256','device','visqol']}
    contract['measurement_source_hashes']={k:v for k,v in spec['source_hashes'].items() if k!='intelligibility_worker.py'}
    contract_sha=hashlib.sha256(json.dumps(contract,sort_keys=True).encode()).hexdigest()
    for name,path in [('intelligibility_worker.py','scripts/v25/intelligibility_worker.py'),('asr_resume.py','scripts/v25/asr_resume.py'),
                      ('test_asr_resume.py','tests/v25/test_asr_resume.py')]:
        files[name]=Path(path).read_text();ast.parse(files[name])
    job='ear-pair-intelligibility-resume-tests-r1' if args.tests else 'ear-pair-intelligibility-pilot-r'+str(args.attempt)
    account='cementtttt' if args.tests else manifest['account']
    spec.update(job=job,account=account,kernel_ref=account+'/sc203-v25-'+job,
        code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},
        resume=dict(origin_job=origin,origin_script_sha256=sha(old/'run.py'),expected_rows=121,expected_new_rows=79,
                    measurement_contract_sha256=contract_sha,measurement_contract=contract,
                    file_hashes=hashes,files=resume_files,partial_registry_import_pending=True))
    files['asr-resume-fixture.json']=json.dumps(dict(source_ids=spec['source_ids'],resume=spec['resume']))
    spec['source_hashes']={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()}
    if not args.tests and args.attempt==3:
        proof,pm,tested=verified('ear-pair-intelligibility-resume-tests-r1','asr-resume-tests/result.json')
        assert tested['all_pass'] and tested['tests']==6
        for name in ['asr_resume.py','test_asr_resume.py','intelligibility_worker.py','asr-resume-fixture.json']:
            assert tested['source_hashes'][name]==spec['source_hashes'][name]
        inputs.append(dict(ref=str(proof),sha256=sha(proof)))
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    source=(old/'run.py').read_text();begin=source.index('BLOB="')+6;end=source.index('"',begin)
    source=source[:begin]+blob+source[end:]
    source=source.replace("'test_intelligibility','-v'","'test_intelligibility','test_asr_resume','-v'")
    if args.tests:
        marker="    with Path('asr-tests.log').open('w') as log:"
        source=source[:source.index(marker)]+'''    import time,unittest
    start=time.monotonic();out=Path('asr-resume-tests');out.mkdir()
    with (out/'tests.log').open('w') as log:
        result=unittest.TextTestRunner(stream=log,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(['test_intelligibility','test_asr_resume']))
    payload=dict(status='COMPLETE_ASR_RESUME_TESTS' if result.wasSuccessful() else 'ERROR_ASR_RESUME_TESTS',
        all_pass=result.wasSuccessful(),tests=result.testsRun,wall_s=time.monotonic()-start,gpu_h=0,
        source_hashes=bundle['spec']['source_hashes'],audio_model_calls=0)
    (out/'result.json').write_text(json.dumps(payload,indent=2)+'\\n')
    assert result.wasSuccessful()
'''
    ast.parse(source)
    folder=Path('outputs/v25/jobs')/job
    if folder.exists():assert json.loads((folder/'manifest.json').read_text())['status']=='PREPARED'
    folder.mkdir(exist_ok=True);(folder/'run.py').write_text(source)
    metadata=json.loads((old/'kernel-metadata.json').read_text());metadata.update(id=spec['kernel_ref'],title='SC203 v25 '+job)
    if args.tests:
        receipt=json.loads(Path('outputs/v25/provenance/wheels_cementtttt.json').read_text());assert receipt['private_verified']
        metadata.update(enable_gpu=False,dataset_sources=[receipt['ref']],kernel_sources=[])
    record=dict(account=account,kernel_ref=spec['kernel_ref'],code_commit=spec['code_commit'],
        inputs=inputs+[dict(ref=str(old/'run.py'),sha256=sha(old/'run.py'))],source_hashes=spec['source_hashes'],script_sha256=sha(folder/'run.py'),
        outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,
        timeout_s=1200 if args.tests else 7200,attempt=1 if args.tests else args.attempt,created_utc=datetime.now(timezone.utc).isoformat(),result_path='intelligibility/result.json',
        collect_roots=['intelligibility','asr-tests.log','runtime-lock.json'],source_ids=spec['source_ids'],phase='pilot',code='EINT',
        budget_scope='mentor diagnosis; separate from Phase A',resume_origin=origin,retained_pairs=121,expected_new_pairs=79,
        measurement_contract_sha256=contract_sha,scientific_claim='feasibility only; preserve pseudo-reference caveat')
    if args.tests:record.update(result_path='asr-resume-tests/result.json',collect_roots=['asr-resume-tests','runtime-lock.json'])
    for name,row in [('manifest.json',record),('kernel-metadata.json',metadata)]:
        (folder/name).write_text(json.dumps(row,indent=2)+'\n')
    print(job,'PREPARED; retains 121 measurements; 79 missing; cap 7200s')


if __name__=='__main__':main()
