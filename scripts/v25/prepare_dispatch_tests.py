"""Package infrastructure fixtures for Kaggle; do not execute tests on Mac."""
import argparse,ast,base64,hashlib,json,re,subprocess,zlib
from datetime import datetime,timezone
from pathlib import Path
from prepare_t0 import unpack


def main():
    p=argparse.ArgumentParser();p.add_argument('--attempt',type=int,choices=[1,2,3],default=1);args=p.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    base=Path('outputs/v25/jobs/a-stats-tests-r1/run.py');prior=unpack(base)
    files={'runlog.py':prior['files']['runlog.py'],
        'dispatch_io.py':Path('scripts/v25/dispatch_io.py').read_text(),
        'test_dispatch_io.py':Path('tests/v25/test_dispatch_io.py').read_text(),
        'ear_adoption.py':Path('scripts/v25/ear_adoption.py').read_text(),
        'test_ear_adoption.py':Path('tests/v25/test_ear_adoption.py').read_text(),
        'a_cutoff.py':Path('scripts/v25/a_cutoff.py').read_text(),
        'test_a_cutoff.py':Path('tests/v25/test_a_cutoff.py').read_text()}
    for name,text in files.items():ast.parse(text,filename=name)
    job='dispatch-io-tests-r'+str(args.attempt);owner='cementtttt';ref=owner+'/sc203-v25-'+job
    spec=dict(job=job,account=owner,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip())
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    source=re.sub(r'BLOB="[^"]+"',lambda _:'BLOB="'+blob+'"',base.read_text(),count=1)
    for old,new in [('test_a_chunk_stats','test_dispatch_io'),('a-stats-tests','dispatch-io-tests'),
        ('A_STATS_TESTS','DISPATCH_IO_TESTS'),('ANALYSIS_FIXTURES','DISPATCH_IO_FIXTURES'),
        ('A-statistics-fixtures','Dispatch-IO-fixtures'),('A_statistics_tests','Dispatch_IO_tests')]:
        source=source.replace(old,new)
    source=source.replace("loadTestsFromName('test_dispatch_io')","loadTestsFromNames(['test_dispatch_io','test_ear_adoption','test_a_cutoff'])")
    ast.parse(source);folder=Path('outputs/v25/jobs')/job;folder.mkdir()
    (folder/'run.py').write_text(source)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=[])
    notes=[Path('docs/v25/learn/QUEUE_A.md'),Path('docs/v25/learn/A_FINAL.md')]
    manifest=dict(account=owner,kernel_ref=ref,code_commit=spec['code_commit'],
        inputs=[dict(ref=str(note),sha256=hashlib.sha256(note.read_bytes()).hexdigest()) for note in notes],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},
        script_sha256=hashlib.sha256(source.encode()).hexdigest(),outputs=[],
        start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',
        failure_cause=None,timeout_s=300,attempt=args.attempt,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='dispatch-io-tests/result.json',collect_roots=['dispatch-io-tests'])
    for n,v in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:
        (folder/n).write_text(json.dumps(v,indent=2)+'\n')
    print(job,'PREPARED; dispatch and adoption fixtures; no local tests')


if __name__=='__main__':main()
