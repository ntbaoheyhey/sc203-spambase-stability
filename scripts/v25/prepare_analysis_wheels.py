"""Pin small analysis packages; compile source distributions only on Kaggle."""
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import urllib.request
import zlib

PINS = {'demucs':'4.0.1', 'dora-search':'0.1.12', 'julius':'0.2.7',
        'openunmix':'1.3.0', 'einops':'0.8.1', 'lameenc':'1.8.1',
        'omegaconf':'2.3.0', 'antlr4-python3-runtime':'4.9.3',
        'retrying':'1.4.2', 'treetable':'0.2.5'}


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    manifest_path = Path('outputs/v25/provenance/analysis_wheel_sources.json')
    if manifest_path.exists():
        packages=json.loads(manifest_path.read_text())
    else:
        packages=[]
        for name,version in PINS.items():
            with urllib.request.urlopen(f'https://pypi.org/pypi/{name}/{version}/json', timeout=30) as response:
                body=response.read(); metadata=json.loads(body)
            eligible=[r for r in metadata['urls'] if r['filename'].endswith('py3-none-any.whl')
                or ('cp313' in r['filename'] and 'manylinux' in r['filename'] and 'x86_64' in r['filename'])]
            if not eligible: eligible=[r for r in metadata['urls'] if r['packagetype']=='sdist']
            selected=sorted(eligible,key=lambda r:r['filename'])[0]
            packages.append(dict(package=name, version=version, filename=selected['filename'],
                url=selected['url'], bytes=selected['size'], sha256=selected['digests']['sha256'],
                metadata_sha256=hashlib.sha256(body).hexdigest()))
        manifest_path.write_text(json.dumps(packages,indent=2)+'\n')
    job='analysis-wheels-r1'; account='lquangnhtt'; ref=account+'/sc203-v25-'+job
    folder=Path('outputs/v25/jobs')/job; folder.mkdir(exist_ok=False)
    spec=dict(packages=packages, source_manifest_sha256=sha(manifest_path))
    worker=Path('scripts/v25/offline_analysis_wheels_worker.py').read_text(); ast.parse(worker)
    blob=base64.b64encode(zlib.compress(json.dumps(dict(worker=worker,spec=spec)).encode(),9)).decode()
    code='''import base64,json,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    Path('offline_analysis_wheels_worker.py').write_text(b['worker'])
    sys.path.insert(0,str(Path.cwd()))
    from offline_analysis_wheels_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(code); (folder/'run.py').write_text(code)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=True,dataset_sources=[],kernel_sources=[])
    manifest=dict(account=account,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        inputs=[dict(ref=str(manifest_path),sha256=sha(manifest_path))],script_sha256=sha(folder/'run.py'),
        source_hashes={'offline_analysis_wheels_worker.py':hashlib.sha256(worker.encode()).hexdigest()},
        outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,
        timeout_s=1800,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='analysis-wheels/result.json',collect_roots=['analysis-wheels'])
    for name,value in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:
        (folder/name).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps(dict(job=job,n_packages=len(packages))))


if __name__=='__main__': main()
