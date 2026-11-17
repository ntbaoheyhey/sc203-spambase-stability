"""Package the one-source, same-owner v28a parity fixture; no local metric execution."""
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zlib
sys.path[:0] = ['scripts/v25']
from prepare_t0 import unpack
from prepare_ear_pair import verified


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    name = 'v26-k1plus-score-pilot-p0-r1'
    prior = Path('outputs/v25/jobs')/name
    p, m, r = verified(name, 'paired-score/result.json')
    for pin in m['outputs']:
        assert sha(pin['path']) == pin['sha256']
    bundle = unpack(prior/'run.py')
    files, spec = bundle['files'], bundle['spec']
    assert spec['source_hashes'] == m['source_hashes']
    for filename, source in files.items():
        assert hashlib.sha256(source.encode()).hexdigest() == m['source_hashes'][filename]
    job = 'v26-k1plus-decision-parity-r1'
    ref = 'aajayagh/sc203-'+job
    for filename, path in [('paired_score_worker.py', 'scripts/v26/paired_score_worker.py'),
                           ('decision_profile_parity.py', 'scripts/v28/decision_profile_parity.py')]:
        files[filename] = Path(path).read_text()
    spec.update(job=job, kernel_ref=ref,
                code_commit=subprocess.check_output(['git','rev-parse','HEAD'], text=True).strip(),
                scoring_profile='decision', decision_parity=True, entries=spec['entries'][:1],
                source_ids=[spec['entries'][0]['source_id']],
                parity_baseline=dict(kernel_ref=m['kernel_ref'], result_sha256=sha(p),
                                     source_hashes=m['source_hashes']),
                source_hashes={n: hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
    for n,s in files.items():
        if n.endswith('.py'): ast.parse(s, filename=n)
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    old_code = (prior/'run.py').read_text()
    begin = old_code.index('BLOB="')+6
    end = old_code.index('"', begin)
    code = (old_code[:begin]+blob+old_code[end:]).replace(
        'from paired_score_worker import main', 'from decision_profile_parity import main')
    ast.parse(code)
    assert len(code.encode()) < 1_000_000
    metadata = json.loads((prior/'kernel-metadata.json').read_text())
    metadata.update(id=ref,title='SC203 '+job)
    metadata['kernel_sources'].append(m['kernel_ref'])
    assert metadata['is_private'] and not metadata['enable_gpu']
    inputs = [p, prior/'run.py', Path('docs/v28/REQUEST_v28a.md'), Path('docs/v28/DECISIONS.md'),
              Path('docs/v26/prereg/K1plus.md'), Path('scripts/v26/paired_score_worker.py'),
              Path('scripts/v28/decision_profile_parity.py')]
    manifest = dict(account='aajayagh',kernel_ref=ref,code_commit=spec['code_commit'],
                    inputs=[dict(ref=str(x),sha256=sha(x)) for x in inputs],
                    source_hashes=spec['source_hashes'],script_sha256=hashlib.sha256(code.encode()).hexdigest(),
                    outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,
                    status='PREPARED',failure_cause=None,timeout_s=43200,attempt=1,
                    created_utc=datetime.now(timezone.utc).isoformat(),
                    result_path='decision-parity/result.json',
                    collect_roots=['decision-parity','paired-score','runtime-lock.json'],
                    source_ids=spec['source_ids'],phase='v28a_single_source_parity')
    folder = Path('outputs/v25/jobs')/job; folder.mkdir(exist_ok=False)
    (folder/'run.py').write_text(code)
    for n,value in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:
        (folder/n).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps(dict(job=job,source_ids=spec['source_ids'],submitted=False)))


if __name__ == '__main__': main()
