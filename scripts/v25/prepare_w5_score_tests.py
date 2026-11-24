"""Package W5 source/gate/input fixtures; no local test execution."""
import argparse,ast,base64,hashlib,json,subprocess,zlib
from datetime import datetime,timezone
from pathlib import Path
from prepare_ear_pair import sha


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--kind',choices=['inputs','cluster'],default='inputs')
    args=parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    files={name+'.py':Path(path).read_text() for name,path in {
        'w5_score_inputs':'scripts/v25/w5_score_inputs.py',
        'w5_score_worker':'scripts/v25/w5_score_worker.py',
        'w2_w4_stats':'scripts/v25/w2_w4_stats.py',
        'runlog':'src/v25/engine/runlog.py',
        'test_w5_score_inputs':'tests/v25/test_w5_score_inputs.py'}.items()}
    if args.kind=='cluster':
        files={name:Path(path).read_text() for name,path in {
            'w5_cluster_stats.py':'scripts/v25/w5_cluster_stats.py',
            'test_w5_cluster_stats.py':'tests/v25/test_w5_cluster_stats.py',
            'runlog.py':'src/v25/engine/runlog.py'}.items()}
    for name,source in files.items():ast.parse(source,filename=name)
    job='w5-score-tests-r1' if args.kind=='inputs' else 'w5-cluster-tests-r1'
    owner='tietietie';folder=Path('outputs/v25/jobs')/job
    spec=dict(job=job,account=owner,kernel_ref=owner+'/sc203-'+job,
        code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    source='''import base64,csv,hashlib,json,sys,time,unittest,zlib
from pathlib import Path
from types import SimpleNamespace
BLOB="__BLOB__"
if __name__=='__main__':
    assert Path('/kaggle/input').exists()
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)));spec=b['spec']
    for n,s in b['files'].items():
        assert hashlib.sha256(s.encode()).hexdigest()==spec['source_hashes'][n]
        Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from runlog import append_run,FIELDS
    start=time.monotonic();out=Path('w5-score-tests');out.mkdir()
    with (out/'tests.log').open('w') as stream:
        result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('test_w5_score_inputs'))
    wall=time.monotonic()-start
    cfg=SimpleNamespace(mode='W5_INPUT_FIXTURES',persistent=False,two_gpu=False,vae_fp16=False,amp=False,skip_redundant=True,steps=0,solver='none',guidance=1.,seed=20261116,vae_mode='none',prompt_mode='none',input_gain='none',clamp=False,stitch='none')
    append_run(out/'RUN_REGISTRY.csv',spec,cfg,dict(id='W5-input-fixtures',official_split='synthetic'),wall,dict(operation='W5_input_acceptance',dataset_audio_calls=0,model_calls=0,synthetic_waveform_io=True))
    with (out/'RUN_REGISTRY.csv').open() as stream:rows=list(csv.DictReader(stream))
    for row in rows:row['gpu_h']='0';row['metrics_ref']=spec['kernel_ref']+'/w5-score-tests/result.json'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=FIELDS);writer.writeheader();writer.writerows(rows)
    (out/'result.json').write_text(json.dumps(dict(status='COMPLETE_W5_INPUT_FIXTURES' if result.wasSuccessful() else 'ERROR_W5_INPUT_FIXTURES',all_pass=result.wasSuccessful(),tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),wall_s=wall,gpu_h=0,dataset_audio_calls=0,model_calls=0,synthetic_waveform_io=True),indent=2)+'\\n')
    assert result.wasSuccessful()
'''.replace('__BLOB__',blob)
    if args.kind=='cluster':
        source=source.replace('w5-score-tests','w5-cluster-tests').replace('test_w5_score_inputs','test_w5_cluster_stats')
        source=source.replace('W5_INPUT_FIXTURES','W5_CLUSTER_FIXTURES').replace('W5-input-fixtures','W5-cluster-fixtures')
        source=source.replace('W5_input_acceptance','W5_cluster_acceptance').replace('synthetic_waveform_io=True','synthetic_waveform_io=False')
    ast.parse(source);folder.mkdir(exist_ok=False);(folder/'run.py').write_text(source)
    meta=dict(id=spec['kernel_ref'],title='SC203 W5 '+args.kind+' acceptance',code_file='run.py',language='python',
        kernel_type='script',is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=[])
    inputs=[Path('docs/v25/learn/W5_SCORING.md' if args.kind=='inputs' else 'docs/v25/learn/W5_AGGREGATE.md'),Path('docs/v25/HYPOTHESES.md')]
    manifest=dict(account=owner,kernel_ref=spec['kernel_ref'],code_commit=spec['code_commit'],
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in inputs],source_hashes=spec['source_hashes'],
        script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,
        status='PREPARED',failure_cause=None,timeout_s=600,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path=('w5-score-tests' if args.kind=='inputs' else 'w5-cluster-tests')+'/result.json',
        collect_roots=['w5-score-tests' if args.kind=='inputs' else 'w5-cluster-tests'])
    for n,v in [('manifest.json',manifest),('kernel-metadata.json',meta)]:(folder/n).write_text(json.dumps(v,indent=2)+'\n')
    print(job,'PREPARED',len(source.encode()))


if __name__=='__main__':main()
