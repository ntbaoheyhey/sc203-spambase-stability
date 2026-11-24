"""Package new K7b invariants on an available CPU account, without audio/model mounts."""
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
from prepare_t0 import unpack


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--decision', action='store_true', help='Only the new fixed-contrast gate tests; do not rerun adapter fixtures')
    group.add_argument('--scale-plan', action='store_true', help='Only new disjoint proxy-scale routing fixtures')
    args = parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    prior = unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    files = {n: prior['files'][n] for n in
             ['offline_bootstrap_worker.py', 'kaggle_runtime.py', 'wheels-expected.json']}
    sources = {'k7_latent_adapter.py': 'scripts/v28/k7_latent_adapter.py',
               'test_k7_latent_adapter.py': 'tests/v28/test_k7_latent_adapter.py',
               'official_model_source.txt': 'outputs/v25/provenance/upstream/official_model.py'}
    if args.decision:
        sources = {n: 'scripts/v26/'+n for n in
                   ['stitch_aggregate.py', 'stitch_contract.py', 'pilot_contract.py', 'k4_contract.py']}
        sources.update({'k7_latent_aggregate.py': 'scripts/v28/k7_latent_aggregate.py',
                        'test_k7_latent_decision.py': 'tests/v28/test_k7_latent_decision.py'})
    if args.scale_plan:
        sources = {'k7_scale_plan.py': 'scripts/v28/k7_scale_plan.py',
                   'test_k7_scale_plan.py': 'tests/v28/test_k7_scale_plan.py'}
    files.update({n: Path(p).read_text() for n, p in sources.items()})
    for name, content in files.items():
        if name.endswith('.py'): ast.parse(content, filename=name)
    owner = 'sirvesta128'; job = 'v26-k7-latent-tests-r1'; ref = owner+'/sc203-'+job
    if args.decision:
        job = 'v26-k7-latent-decision-tests-r1'; ref = owner+'/sc203-'+job
    if args.scale_plan:
        job = 'v26-k7-scale-plan-tests-r1'; ref = owner+'/sc203-'+job
    spec = dict(offline_bootstrap=dict(prior['spec']['offline_bootstrap'], account=owner))
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files, spec=spec)).encode(), 9)).decode()
    code = ('import base64,json,sys,time,unittest,zlib\nfrom pathlib import Path\nBLOB="'+blob+'"\n'
        'if __name__=="__main__":\n'
        '    assert Path("/kaggle/input").exists()\n'
        '    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
        '    for n,s in b["files"].items():Path(n).write_text(s)\n'
        '    sys.path.insert(0,str(Path.cwd()))\n'
        '    from offline_bootstrap_worker import main as bootstrap\n    bootstrap(b["spec"]["offline_bootstrap"])\n'
        '    out=Path("latent-tests");out.mkdir();start=time.perf_counter()\n'
        '    with (out/"tests.log").open("w") as log:\n'
        '        r=unittest.TextTestRunner(stream=log,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName("test_k7_latent_adapter"))\n'
        '    result=dict(status="COMPLETE_K7_LATENT_FIXTURES",all_pass=r.wasSuccessful(),tests=r.testsRun,failures=len(r.failures),errors=len(r.errors),wall_s=time.perf_counter()-start,gpu_h=0,project_audio_accessed=False,model_weights_loaded=False)\n'
        '    (out/"result.json").write_text(json.dumps(result,indent=2)+"\\n")\n'
        '    assert r.wasSuccessful() and r.testsRun==10\n')
    if args.decision:
        code = code.replace('latent-tests', 'latent-decision-tests').replace(
            'COMPLETE_K7_LATENT_FIXTURES', 'COMPLETE_K7_LATENT_DECISION_FIXTURES').replace(
            'test_k7_latent_adapter', 'test_k7_latent_decision').replace('r.testsRun==10', 'r.testsRun==6')
    if args.scale_plan:
        code = code.replace('latent-tests', 'scale-plan-tests').replace(
            'COMPLETE_K7_LATENT_FIXTURES', 'COMPLETE_K7_SCALE_PLAN_FIXTURES').replace(
            'test_k7_latent_adapter', 'test_k7_scale_plan').replace('r.testsRun==10', 'r.testsRun==8')
    ast.parse(code)
    wheel_path = Path('outputs/v25/provenance/wheels_'+owner+'.json')
    wheels = json.loads(wheel_path.read_text())
    assert wheels['owner'] == owner and wheels['private_verified'] and not wheels['error']
    inputs = [Path('docs/v26/prereg/K7.md'), Path('docs/v26/prereg/K7_LATENT_IMPLEMENTATION.md'),
              Path('docs/v26/learn/K7.md'), wheel_path, *map(Path, sources.values())]
    if args.scale_plan: inputs.append(Path('docs/v26/prereg/K7_SCALE_IMPLEMENTATION.md'))
    metadata = dict(id=ref, title='SC203 '+job, code_file='run.py', language='python', kernel_type='script',
                    is_private=True, enable_gpu=False, enable_internet=False,
                    dataset_sources=[wheels['ref']], kernel_sources=[])
    manifest = dict(account=owner, kernel_ref=ref,
        code_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        inputs=[dict(ref=str(p), sha256=sha(p)) for p in inputs],
        source_hashes={n: hashlib.sha256(s.encode()).hexdigest() for n, s in files.items()},
        script_sha256=hashlib.sha256(code.encode()).hexdigest(), status='PREPARED', outputs=[],
        start_utc=None, end_utc=None, gpu_hours=0, cpu_hours=0, failure_cause=None,
        timeout_s=1800, attempt=1, created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='latent-tests/result.json', collect_roots=['latent-tests', 'runtime-lock.json'])
    if args.decision:
        manifest.update(result_path='latent-decision-tests/result.json',
                        collect_roots=['latent-decision-tests', 'runtime-lock.json'])
    if args.scale_plan:
        manifest.update(result_path='scale-plan-tests/result.json',
                        collect_roots=['scale-plan-tests', 'runtime-lock.json'])
    folder = Path('outputs/v25/jobs')/job; folder.mkdir(exist_ok=False)
    (folder/'run.py').write_text(code)
    for name, value in [('manifest.json', manifest), ('kernel-metadata.json', metadata)]:
        (folder/name).write_text(json.dumps(value, indent=2)+'\n')
    print(json.dumps(dict(job=job, tests=8 if args.scale_plan else (6 if args.decision else 10),
                          submitted=False, local_numerical_execution=False)))


if __name__ == '__main__': main()
