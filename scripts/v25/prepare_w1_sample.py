"""Package metadata-only W1 selection; execute the sampling on Kaggle."""
import ast,base64,hashlib,json,subprocess,zlib
from datetime import datetime,timezone
from pathlib import Path


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def main():
    job='w1-sample-r1';ref='sirvesta128/sc203-v25-'+job
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=True)
    assert not (folder/'manifest.json').exists()
    inputs={'test_items_7000.csv':'outputs/v24/test_items_7000.csv','source_audio_1000.json':'outputs/v24/source_audio_1000.json','vocal_labels.csv':'outputs/v25/vocal_labels.csv'}
    files={name:Path(path).read_text() for name,path in inputs.items()};files['w1_sample_worker.py']=Path('scripts/v25/w1_sample_worker.py').read_text();ast.parse(files['w1_sample_worker.py'])
    spec=dict(inputs={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items() if n in inputs})
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='''import base64,json,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from w1_sample_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob);ast.parse(code);(folder/'run.py').write_text(code)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=[])
    manifest=dict(account='sirvesta128',kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),inputs=[dict(ref=p,sha256=sha(p)) for p in inputs.values()],source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=600,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),result_path='w1-sample/result.json',collect_roots=['w1-sample'])
    for n,d in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:(folder/n).write_text(json.dumps(d,indent=2)+'\n')
    print(job)
if __name__=='__main__':main()
