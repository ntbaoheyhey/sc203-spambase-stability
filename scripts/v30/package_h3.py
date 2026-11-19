"""Metadata-only private packaging for the locked H3 study."""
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

OWNERS = {'audiosr': 'mnhcutephoomaique', 'resemble': 'gianghuongtruong', 'apollo': 'khanhvyk'}


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def package(job, phase, model, files, spec, inputs, kernels, result_root, entrypoint,
            gpu=False, internet=False, datasets=()):
    assert phase in ['environment', 'inference', 'scoring', 'aggregate']
    assert model in OWNERS
    assert not Path('STOP').is_file() and not Path('../../STOP').is_file()
    assert shutil.disk_usage('.').free >= 50_000_000_000
    owner = OWNERS[model]
    cp = Path('outputs/v30/cohorts/h3_train16.json')
    prereg = Path('docs/v30/prereg/H3.md')
    pins = Path('outputs/v30/provenance/h3_source_pins.json')
    ids = spec['source_ids']; all_ids = json.loads(cp.read_text())['source_ids']
    assert len(ids) == len(set(ids)) and set(ids) <= set(all_ids)
    assert bool(ids) == (phase != 'environment')
    inputs = list(dict.fromkeys(Path(p) for p in [*inputs, cp, prereg, pins,
        'docs/v30/REQUEST_v30.md', 'scripts/v30/package_h3.py']))
    for path in inputs:
        assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), str(path)
    for name, source in files.items():
        if name.endswith('.py'): ast.parse(source, filename=name)
    sys.path[:0] = ['scripts/v25', 'scripts/v24']
    from account_pool import grant_inputs, metadata
    from kaggle_access import authenticate
    access = grant_inputs([owner], kernels=kernels, datasets=datasets) if kernels or datasets else []
    readback = [dict(kind=kind, recipient=owner, **metadata(authenticate(owner), kind, ref))
        for kind, refs in [('kernel', kernels), ('dataset', datasets)] for ref in refs]
    assert all(r['private'] for r in readback)
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    ref = owner + '/sc203-' + job
    spec = dict(spec, job=job, model=model, account=owner, kernel_ref=ref, code_commit=commit,
        cohort_sha256=sha(cp), prereg_sha256=sha(prereg), source_pin_sha256=sha(pins),
        source_hashes={n: hashlib.sha256(s.encode()).hexdigest() for n, s in files.items()})
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files, spec=spec)).encode(), 9)).decode()
    code = ('import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB=' + repr(blob) + '\n'
        'if __name__=="__main__":\n    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
        '    for n,s in b["files"].items():\n        p=Path(n);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)\n'
        '    sys.path.insert(0,str(Path.cwd()))\n    from ' + entrypoint + ' import main\n    main(b["spec"])\n')
    ast.parse(code)
    folder = Path('outputs/v25/jobs') / job; folder.mkdir(exist_ok=False)
    (folder / 'run.py').write_text(code)
    meta = dict(id=ref, title='SC203 ' + job, code_file='run.py', language='python', kernel_type='script',
        is_private=True, enable_gpu=gpu, enable_internet=internet,
        dataset_sources=list(datasets), kernel_sources=list(kernels))
    manifest = dict(account=owner, kernel_ref=ref, code_commit=commit,
        inputs=[dict(ref=str(p), sha256=sha(p)) for p in inputs], source_hashes=spec['source_hashes'],
        script_sha256=sha(folder/'run.py'), outputs=[], start_utc=None, end_utc=None,
        gpu_hours=0, cpu_hours=0, status='PREPARED', failure_cause=None, timeout_s=14400 if gpu else 43200,
        attempt=1, created_utc=datetime.now(timezone.utc).isoformat(), source_ids=ids,
        result_path=result_root+'/result.json', collect_roots=[result_root, 'runtime-lock.json'],
        study='H3', phase=phase, model=model, v30_authority=str(prereg), prereg_sha256=sha(prereg),
        cohort_sha256=sha(cp), new_test_compute=False,
        data_scope='no_audio_environment' if phase=='environment' else 'h3_reused_train16_28s',
        account_pool_input_access=readback, input_grant_receipts=access)
    for name, value in [('kernel-metadata.json', meta), ('manifest.json', manifest)]:
        (folder/name).write_text(json.dumps(value, indent=2)+'\n')
    print(json.dumps(dict(job=job, phase=phase, model=model, n_sources=len(ids), submitted=False)))
