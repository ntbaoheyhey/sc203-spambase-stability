"""Metadata-only H1 package; fixed existing TRAIN inputs and private owner."""
import argparse
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zlib
sys.path[:0] = ['scripts/v25']
from prepare_t0 import unpack
from prepare_ear_pair import verified


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--part', type=int, choices=range(4), required=True)
    args = parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assert shutil.disk_usage('.').free >= 50_000_000_000
    cp = Path('outputs/v26/cohorts/k1plus_train64.json'); cohort = json.loads(cp.read_text())
    prereg = Path('docs/v30/prereg/H1.md'); worker = Path('scripts/v30/h1_inference_worker.py')
    phase = 'pilot' if args.part == 0 else f'scale-p{args.part - 1}'
    sp, sm, stage = verified(f'v26-k1plus-stage-{phase}-r1', 'fresh-stage/result.json')
    oldp, oldm, oldr = verified(f'v26-k1plus-inference-{phase}-r1', 'k1plus-inference/result.json')
    rp, rm, runtime = verified('k0-stage-aajayagh-r1', 'k0-stage/result.json')
    ids = cohort['source_ids'][16 * args.part:16 * (args.part + 1)]
    assert [r['source_id'] for r in stage['rows']] == oldr['source_ids'] == ids
    assert stage['cohort_sha256'] == oldr['cohort_sha256'] == sha(cp)
    assert sm['account'] == oldm['account'] == rm['account'] == 'aajayagh'
    template_path = Path('outputs/v25/jobs/v26-k1plus-inference-pilot-r1/run.py')
    template = unpack(template_path); files = template['files'].copy()
    files.pop('k1plus_inference_worker.py')
    helper = Path('outputs/v30/provenance/upstream_pr5/fullsong_chunking.py')
    files[worker.name] = worker.read_text(); files[helper.name] = helper.read_text()
    inputs = [cp, prereg, sp, oldp, rp, template_path, worker, helper,
        Path('scripts/v30/prepare_h1_inference.py'), Path('docs/v30/REQUEST_v30.md'),
        Path('outputs/v30/provenance/upstream_pr5/readback.json')]
    for path in inputs:
        assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), str(path)
    for name, source in files.items():
        if name.endswith('.py'): ast.parse(source, filename=name)
    job = f'v30-h1-infer-p{args.part}-r1'; ref = 'aajayagh/sc203-' + job
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    spec = dict(job=job, account='aajayagh', kernel_ref=ref, code_commit=commit, part=args.part,
        source_ids=ids, cohort_sha256=sha(cp), prereg_sha256=sha(prereg),
        stage_sha256=sha(sp), runtime_sha256=sha(rp), wheels=template['spec']['wheels'],
        pr5_head='cdf43061f2474e54ec91bd0b4903eb3e5d15a229',
        reused_inference=dict(kernel_ref=oldm['kernel_ref'], result_sha256=sha(oldp), arms=['S_off', 'S_on']),
        source_hashes={n: hashlib.sha256(s.encode()).hexdigest() for n, s in files.items()})
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files, spec=spec)).encode(), 9)).decode()
    code = ('import base64,json,os,sys,zlib\nfrom pathlib import Path\nBLOB=' + repr(blob) + '\n'
        'if __name__=="__main__":\n    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
        '    for n,s in b["files"].items():\n        p=Path(n);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)\n'
        '    sys.path.insert(0,str(Path.cwd()))\n    from k0_regeneration_worker import sha\n'
        '    roots=[p.parent for p in Path("/kaggle/input").rglob("k0-stage/result.json") if sha(p)==b["spec"]["runtime_sha256"]]\n'
        '    assert len(roots)==1\n'
        '    for pin in b["spec"]["wheels"]["files"]:assert sha(roots[0]/"wheels"/pin["filename"])==pin["sha256"]\n'
        '    os.environ["PIP_NO_INDEX"]="1";os.environ["PIP_FIND_LINKS"]=str(roots[0]/"wheels")\n'
        '    from kaggle_runtime import configure\n    configure()\n'
        '    from h1_inference_worker import main\n    main(b["spec"])\n')
    ast.parse(code)
    folder = Path('outputs/v25/jobs') / job; folder.mkdir(exist_ok=False)
    (folder / 'run.py').write_text(code)
    metadata = dict(id=ref, title='SC203 ' + job, code_file='run.py', language='python', kernel_type='script',
        is_private=True, enable_gpu=True, enable_internet=False, dataset_sources=[],
        kernel_sources=[sm['kernel_ref'], rm['kernel_ref']])
    manifest = dict(account='aajayagh', kernel_ref=ref, code_commit=commit,
        inputs=[dict(ref=str(p), sha256=sha(p)) for p in inputs], source_hashes=spec['source_hashes'],
        script_sha256=sha(folder / 'run.py'), outputs=[], start_utc=None, end_utc=None,
        gpu_hours=0, cpu_hours=0, status='PREPARED', failure_cause=None, timeout_s=7200,
        attempt=1, created_utc=datetime.now(timezone.utc).isoformat(), source_ids=ids,
        result_path='h1-inference/result.json', collect_roots=['h1-inference', 'runtime-lock.json'],
        study='H1', phase='inference', v30_authority=str(prereg), prereg_sha256=sha(prereg),
        cohort_sha256=sha(cp), new_test_compute=False, runtime_assets_only=True)
    for name, value in [('kernel-metadata.json', metadata), ('manifest.json', manifest)]:
        (folder / name).write_text(json.dumps(value, indent=2) + '\n')
    print(json.dumps(dict(job=job, source_ids=ids, submitted=False, repeated_baseline_calls=0)))


if __name__ == '__main__': main()
