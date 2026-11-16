"""Package CPU acceptance and correction of an EOS interpretation bug."""
import ast,base64,hashlib,json,subprocess,zlib
from datetime import datetime,timezone
from pathlib import Path
from prepare_ear_pair import verified,sha


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    parent='ear-pair-intelligibility-pilot-r3'
    rp,manifest,result=verified(parent,'intelligibility/result.json')
    raw=rp.with_name('records.jsonl')
    assert sha(raw)==result['records_sha256']
    files={n:Path(p).read_text() for n,p in {
        'asr_cap.py':'scripts/v25/asr_cap.py',
        'asr_cap_analysis_worker.py':'scripts/v25/asr_cap_analysis_worker.py',
        'test_asr_cap.py':'tests/v25/test_asr_cap.py',
        'intelligibility.py':'src/v25/toolkit/intelligibility.py',
        'ear_validation.py':'src/v25/toolkit/ear_validation.py',
        'runlog.py':'src/v25/engine/runlog.py',
        'generation_whisper_v4_57_1.py':'.qa/v25j/generation_whisper_v4_57_1.py'}.items()}
    for n,s in files.items():ast.parse(s,filename=n)
    files['asr-raw-records.jsonl']=raw.read_bytes().decode('utf-8')
    owner='cementtttt';job='ear-pair-intelligibility-cap-analysis-r1'
    spec=dict(job=job,account=owner,kernel_ref=owner+'/sc203-v25-'+job,parent_job=parent,
        code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        records_sha256=sha(raw),source_ids=manifest['source_ids'],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    source='''import base64,json,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    assert Path('/kaggle/input').exists()
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from asr_cap_analysis_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(source);folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False)
    (folder/'run.py').write_text(source)
    meta=dict(id=spec['kernel_ref'],title='SC203 ASR cap metadata analysis r1',code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=[])
    m=dict(account=owner,kernel_ref=spec['kernel_ref'],code_commit=spec['code_commit'],
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in [rp,raw,Path('docs/v25/learn/INTELLIGIBILITY.md'),Path('docs/v25/HYPOTHESES.md')]],
        source_hashes=spec['source_hashes'],script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,
        gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=1200,attempt=1,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path='asr-cap-analysis/result.json',collect_roots=['asr-cap-analysis'],
        source_ids=manifest['source_ids'],phase='pilot_metadata_correction',code='EINT',
        scientific_claim='No inference retry; preserve original evidence; no adoption from four sources')
    for n,value in [('manifest.json',m),('kernel-metadata.json',meta)]:(folder/n).write_text(json.dumps(value,indent=2)+'\n')
    print(job,'PREPARED; 4 fixtures then 200-record metadata correction; no audio/model calls')


if __name__=='__main__':main()
