"""Build complete W3 test/analysis packages; no local statistics."""
import argparse
import ast
import base64
import csv
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib
from prepare_t0 import unpack
from prepare_ear_pair import resolve_job


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser();p.add_argument('phase',choices=['tests','full'])
    p.add_argument('--attempt',type=int,choices=[1,2,3],default=1)
    p.add_argument('--tests-job',default='w3-aggregate-tests-r2')
    p.add_argument('--metadata-receipt');a=p.parse_args()
    old=unpack(Path('outputs/v25/jobs/a-stats-tests-r1/run.py'))
    files={n:old['files'][n] for n in ['pinned_fad.py','method_v25i_stats.py','runlog.py']}
    files.update({n:Path(path).read_text() for n,path in {
        'w3_aggregate_stats.py':'scripts/v25/w3_aggregate_stats.py',
        'w3_aggregate_worker.py':'scripts/v25/w3_aggregate_worker.py',
        'test_w3_aggregate.py':'tests/v25/test_w3_aggregate.py'}.items()})
    for n,s in files.items():ast.parse(s,filename=n)
    job=f'w3-aggregate-{a.phase}-r{a.attempt}';owner='sirvesta128' if a.phase=='tests' else 'aajayagh'
    transported=json.loads(Path(a.metadata_receipt).read_text()) if a.metadata_receipt else None
    if transported:
        assert a.phase=='full' and transported['private_verified'] and not transported['sharing_changes']
        assert transported['audio_files']==transported['model_files']==0
        owner=transported['owner']
    ref=owner+'/sc203-v25-'+job;refs=[];inputs=[]
    spec=dict(job=job,account=owner,kernel_ref=ref,phase=a.phase,
        code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
    if a.phase=='full':
        proof=Path('outputs/v25/jobs')/a.tests_job/'collected/w3-aggregate-tests/result.json'
        pm=json.loads(proof.parents[2].joinpath('manifest.json').read_text());data=json.loads(proof.read_text())
        assert pm['status']=='COMPLETE' and data['all_pass'] and data['tests']==8
        assert any(o['path']==str(proof) and o['sha256']==sha(proof) for o in pm['outputs'])
        assert pm['source_hashes']['w3_aggregate_stats.py']==spec['source_hashes']['w3_aggregate_stats.py']
        probe=Path('outputs/v25/jobs/w3-aggregate-fad-probe-r1/collected/w3-fad-probe/result.json')
        probe_manifest=json.loads(probe.parents[2].joinpath('manifest.json').read_text())
        timing=json.loads(probe.read_text())
        assert probe_manifest['status']=='COMPLETE' and timing['fits_platform_12h'] and timing['known_answer_pass']
        assert any(o['path']==str(probe) and o['sha256']==sha(probe) for o in probe_manifest['outputs'])
        assert timing['pinned_fad_sha256']==spec['source_hashes']['pinned_fad.py']
        inputs.extend(dict(ref=str(q),sha256=sha(q)) for q in [proof,probe])
        spec['pins']=[]
        jobs=[resolve_job(f'w3-score-p{i}-r1') for i in range(8)]
        if transported:
            assert transported['jobs']==sorted(jobs)
            inputs.append(dict(ref=a.metadata_receipt,sha256=sha(a.metadata_receipt)))
        for i in range(8):
            folder=Path('outputs/v25/jobs')/jobs[i];m=json.loads((folder/'manifest.json').read_text())
            assert m['status']=='COMPLETE'
            if not transported:
                assert m['account']==owner
                refs.append(m['kernel_ref'])
            pin={}
            for name in ['result.json','per_item.jsonl','per_5s.jsonl','local_1s.jsonl']:
                candidates=[o for o in m['outputs']+m.get('remote_only_outputs',[]) if o['path'].endswith('/w3-score/'+name) or o['path']=='w3-score/'+name]
                assert len(candidates)==1;pin[name]=candidates[0]['sha256']
                inputs.append(dict(ref=m['kernel_ref']+'/w3-score/'+name,sha256=pin[name]))
            if transported:
                record=next(r for r in transported['pins'] if r['job']==jobs[i])
                assert record['source_ref']==m['kernel_ref'] and record['source_account']==m['account']
                pin['filenames']={}
                for name in ['result.json','per_item.jsonl','per_5s.jsonl','local_1s.jsonl']:
                    file=next(f for f in record['files'] if f['filename']==jobs[i]+'--'+name)
                    assert file['sha256']==pin[name]
                    pin['filenames'][name]=file['filename']
            spec['pins'].append(pin)
        for key,name in [('sample','sample_192.csv'),('repeats','repeats_16.csv')]:
            path=Path('outputs/v25')/name
            with path.open() as f:spec[key]=list(csv.DictReader(f))
            spec[key+'_sha256']=sha(path);inputs.append(dict(ref=str(path),sha256=sha(path)))
        spec['binding']='5084447f83e7c298bac97d0e425b90513f1f8c03c2bede18cc7315d7f4b62690'
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code=r'''import base64,csv,json,sys,time,unittest,zlib
from pathlib import Path
from types import SimpleNamespace
BLOB="__BLOB__"
if __name__=='__main__':
    assert Path('/kaggle/input').exists()
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    if b['spec']['phase']=='full':
        from w3_aggregate_worker import main
        main(b['spec'])
    else:
        from runlog import append_run,FIELDS
        from threadpoolctl import threadpool_limits
        start=time.monotonic();out=Path('w3-aggregate-tests');out.mkdir()
        with threadpool_limits(limits=2),(out/'tests.log').open('w') as log:
            result=unittest.TextTestRunner(stream=log,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('test_w3_aggregate'))
        wall=time.monotonic()-start
        cfg=SimpleNamespace(mode='W3_AGGREGATE_FIXTURES',persistent=False,two_gpu=False,vae_fp16=False,amp=False,skip_redundant=True,steps=0,solver='none',guidance=1.,seed=20261116,vae_mode='none',prompt_mode='none',input_gain='none',clamp=False,stitch='none')
        append_run(out/'RUN_REGISTRY.csv',b['spec'],cfg,dict(id='W3-statistics-fixtures',official_split='synthetic'),wall,dict(operation='W3_aggregation_tests',audio_calls=0,model_calls=0))
        with (out/'RUN_REGISTRY.csv').open() as f:rows=list(csv.DictReader(f))
        for r in rows:r['gpu_h']='0';r['metrics_ref']=b['spec']['kernel_ref']+'/w3-aggregate-tests/result.json'
        with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(rows)
        (out/'result.json').write_text(json.dumps(dict(status='COMPLETE_W3_AGGREGATE_TESTS' if result.wasSuccessful() else 'ERROR_W3_AGGREGATE_TESTS',tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),all_pass=result.wasSuccessful(),wall_s=wall,gpu_h=0),indent=2)+'\n')
        assert result.wasSuccessful()
'''.replace('__BLOB__',blob)
    ast.parse(code);folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(code)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=False,
        dataset_sources=[transported['ref']] if transported else [],kernel_sources=refs)
    result_root='w3-aggregate-tests' if a.phase=='tests' else 'w3-aggregate'
    manifest=dict(account=owner,kernel_ref=ref,code_commit=spec['code_commit'],inputs=inputs,
        source_hashes=spec['source_hashes'],script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,
        gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=300 if a.phase=='tests' else 14400,
        attempt=a.attempt,created_utc=datetime.now(timezone.utc).isoformat(),result_path=result_root+'/result.json',collect_roots=[result_root])
    for n,v in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:(folder/n).write_text(json.dumps(v,indent=2)+'\n')
    print(job,'PREPARED')


if __name__=='__main__':main()
