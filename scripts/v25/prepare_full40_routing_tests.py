"""Package routing/provenance acceptance on Kaggle without executing tests locally."""
import ast, base64, json, subprocess, zlib
from datetime import datetime, timezone
from pathlib import Path
from prepare_t0 import unpack
from prepare_full40_resume import TEST_RUNNER, sha, encoded


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    origin = 'ear-pair-e3-v2-r1'; folder = Path('outputs/v25/jobs')/origin
    bundle = unpack(folder/'run.py'); original = json.loads((folder/'manifest.json').read_text())
    assert sha(folder/'run.py') == original['script_sha256']
    assets_path = Path('outputs/v25/jobs/t5-assets-r2/collected/t5-assets/result.json')
    assert sha(assets_path) == bundle['spec']['assets_sha256']
    # Mutable polling manifest is embedded and hash-bound inside the package.
    inputs = [folder/'run.py', assets_path]
    receipts = []
    for p in sorted(Path('outputs/v25/provenance').glob('mentor-*-r1.json')):
        transfer = json.loads(p.read_text())
        if transfer.get('kind') not in ['basic', 'muted']: continue
        w = Path('outputs/v25/provenance')/('wheels_'+transfer['owner']+'.json')
        receipts.append([transfer, json.loads(w.read_text())]); inputs.extend([p, w])
    paths = {'full40_routing.py':'scripts/v25/full40_routing.py',
             'prepare_ear_pair.py':'scripts/v25/prepare_ear_pair.py',
             'prepare_t0.py':'scripts/v25/prepare_t0.py',
             'ear_adoption.py':'scripts/v25/ear_adoption.py',
             'test_full40_routing.py':'tests/v25/test_full40_routing.py'}
    files = {name:Path(path).read_text() for name,path in paths.items()}
    files.update({'runlog.py':bundle['files']['runlog.py'],
        str(folder/'run.py'):(folder/'run.py').read_text(),
        str(folder/'manifest.json'):(folder/'manifest.json').read_text(),
        'full40-routing-fixture.json':json.dumps(dict(spec=bundle['spec'], assets=json.loads(assets_path.read_text()),
            receipts=receipts, origin=origin, origin_manifest=original))})
    job = 'ear-pair-full40-routing-tests-r1'; owner = 'cementtttt'; ref = owner+'/sc203-v25-'+job
    spec = dict(bundle['spec'], job=job, account=owner, kernel_ref=ref,
        code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        source_hashes={name:encoded(body) for name,body in files.items()})
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    source = TEST_RUNNER.replace('__BLOB__',blob).replace('test_full40_resume','test_full40_routing').replace(
        'full40-resume-tests','full40-routing-tests').replace('FULL40_RESUME','FULL40_ROUTING').replace(
        'full40_resume_acceptance','full40_routing_acceptance')
    source = source.replace("        Path(n).write_text(s)", "        Path(n).parent.mkdir(parents=True,exist_ok=True); Path(n).write_text(s)")
    for name,body in files.items():
        if name.endswith('.py'): ast.parse(body,filename=name)
    ast.parse(source); assert len(source.encode()) < 1_000_000
    target = Path('outputs/v25/jobs')/job; target.mkdir(exist_ok=False); (target/'run.py').write_text(source)
    meta = dict(id=ref,title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=[])
    manifest = dict(account=owner,kernel_ref=ref,code_commit=spec['code_commit'],
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in inputs],
        source_hashes=spec['source_hashes'],script_sha256=sha(target/'run.py'),outputs=[],start_utc=None,end_utc=None,
        gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=600,attempt=1,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path='full40-routing-tests/result.json',
        collect_roots=['full40-routing-tests'],phase='acceptance',code='E3')
    for name,value in [('manifest.json',manifest),('kernel-metadata.json',meta)]:
        (target/name).write_text(json.dumps(value,indent=2)+chr(10))
    print(json.dumps(dict(job=job,status='PREPARED',tests=13,scientific_calls=0)))


if __name__ == '__main__': main()
