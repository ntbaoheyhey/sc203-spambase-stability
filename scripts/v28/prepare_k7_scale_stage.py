"""Gate a shared K7 scale proxy block on one completed favorable pilot."""
import argparse
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zlib
sys.path.insert(0, 'scripts/v25')
from prepare_ear_pair import verified
from k7_scale_plan import scale_plan


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('part', type=int, choices=range(3))
    parser.add_argument('--latent', action='store_true'); args = parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    cp = Path('outputs/v26/cohorts/k7_train64.json'); cohort = json.loads(cp.read_text())
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(cp)]) == cp.read_bytes()
    assert cohort['recruitment_owner'] == 'lquangnhtt'
    prefix = 'v26-k7-latent' if args.latent else 'v26-k7'
    gate, gm, gr = verified(prefix+'-aggregate-pilot-r1',
        ('latent-aggregate' if args.latent else 'stitch-aggregate')+'/result.json')
    assert gr['cohort_sha256'] == sha(cp)
    plan = scale_plan(cohort, gr, args.part)
    proof, pm, pr = verified('v26-k7-scale-plan-tests-r1', 'scale-plan-tests/result.json')
    assert pr['all_pass'] and pr['tests'] == 8
    assert sha('scripts/v28/k7_scale_plan.py') == pm['source_hashes']['k7_scale_plan.py']
    rows = [r for r in cohort['long_proxy_rows'] if r['source_id'] in plan['source_ids']]
    clean_stages = sorted({(r['clean_stage_ref'], r['clean_stage_sha256']) for r in rows})
    owner = 'lquangnhtt'; job = f'v26-k7-stage-scale-p{args.part}-r1'; ref = owner+'/sc203-'+job
    assert all(r.startswith(owner+'/sc203-') for r, _ in clean_stages)
    folder = Path('outputs/v25/jobs')/job
    assert not folder.exists(), 'Reuse existing shared staging; never replace or relaunch it'
    sources = {'fresh_stage_worker.py': 'scripts/v26/fresh_stage_worker.py',
               'train_stage_worker.py': 'scripts/v25/train_stage_worker.py',
               'k7_scale_plan.py': 'scripts/v28/k7_scale_plan.py'}
    files = {n: Path(p).read_text() for n, p in sources.items()}
    for n, s in files.items(): ast.parse(s, filename=n)
    spec = dict(cohort=cohort, cohort_sha256=sha(cp), rows=rows, phase='scale_proxy',
        scale_part=args.part, k7_scale_plan=plan, pilot_gate_result=gr,
        pilot_gate=dict(sha256=sha(gate), next_action=gr['next_action']),
        clean_stages=[dict(ref=r, sha256=h) for r, h in clean_stages], max_transfer_bytes=1_000_000_000)
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files, spec=spec)).encode(), 9)).decode()
    code = ('import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB="'+blob+'"\n'
        'if __name__=="__main__":\n'
        '    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
        '    for n,s in b["files"].items():Path(n).write_text(s)\n'
        '    sys.path.insert(0,str(Path.cwd()))\n'
        '    from fresh_stage_worker import main\n    main(b["spec"])\n')
    ast.parse(code)
    inputs = [cp, gate, proof, Path('docs/v26/prereg/K7_SCALE_IMPLEMENTATION.md'),
              *map(Path, sources.values())]
    metadata = dict(id=ref, title='SC203 '+job, code_file='run.py', language='python',
        kernel_type='script', is_private=True, enable_gpu=False, enable_internet=True,
        dataset_sources=[], kernel_sources=[r for r, _ in clean_stages])
    manifest = dict(account=owner, kernel_ref=ref,
        code_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        inputs=[dict(ref=str(p), sha256=sha(p)) for p in inputs],
        source_hashes={n: hashlib.sha256(s.encode()).hexdigest() for n, s in files.items()},
        script_sha256=hashlib.sha256(code.encode()).hexdigest(), outputs=[], start_utc=None,
        end_utc=None, gpu_hours=0, cpu_hours=0, status='PREPARED', failure_cause=None,
        timeout_s=3600, attempt=1, created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='fresh-stage/result.json', collect_roots=['fresh-stage'],
        source_ids=plan['source_ids'], phase='scale_proxy', scale_part=args.part)
    folder.mkdir(); (folder/'run.py').write_text(code)
    for n, obj in [('manifest.json', manifest), ('kernel-metadata.json', metadata)]:
        (folder/n).write_text(json.dumps(obj, indent=2)+'\n')
    print(json.dumps(dict(job=job, sources=16, inputs=48, submitted=False, local_scientific_compute=False)))


if __name__ == '__main__': main()
