"""Package pilot inference only after exact TRAIN staging has been collected."""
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
from prepare_ear_pair import verified


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('item', choices=['k1plus', 'k6'])
    phase_args=parser.add_mutually_exclusive_group()
    phase_args.add_argument('--long-proxy', action='store_true')
    phase_args.add_argument('--scale-part',type=int,choices=range(3))
    args = parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    cp = Path('outputs/v26/cohorts') / (args.item + '_train64.json')
    cohort = json.loads(cp.read_text())
    assert not args.long_proxy or args.item == 'k1plus'
    gate=None
    if args.scale_part is not None:
        assert args.item=='k1plus','K6 requires its separate deployable-reference gate'
        gate,_,gr=verified('v26-k1plus-aggregate-pilot-r1','pilot-aggregate/result.json')
        assert gr['next_action']=='SCALE_TO_64' and gr['cohort_sha256']==sha(cp) and gr['n_sources']==16
        source_ids=cohort['source_ids'][16+16*args.scale_part:32+16*args.scale_part]
    else:source_ids=cohort['pilot_source_ids']
    stage_phase = f'scale-p{args.scale_part}' if gate else ('long-proxy' if args.long_proxy else 'pilot')
    sp, sm, staged = verified(f'v26-{args.item}-stage-{stage_phase}-r1', 'fresh-stage/result.json')
    assert staged['status'] == 'COMPLETE_FRESH_TRAIN_STAGING' and staged['cohort_sha256'] == sha(cp)
    assert staged['n_sources'] == 16 and staged['n_items'] == (48 if args.long_proxy else 16)
    assert staged['phase'] == ('scale' if gate else ('long_proxy' if args.long_proxy else 'pilot'))
    assert {r['source_id'] for r in staged['rows']} == set(source_ids)
    if gate:assert staged['scale_part']==args.scale_part and staged['pilot_gate_sha256']==sha(gate)
    runtime, rm, rr = verified('k0-stage-aajayagh-r1', 'k0-stage/result.json')
    assert rr['status'] == 'COMPLETE_K0_STAGING'
    old = unpack(Path('outputs/v25/jobs/t0-acceptance-r1/run.py'))
    files = {n: old['files'][n] for n in ['model.py', 'utils.py', 'configs/tangoflux_config.yaml', 'kaggle_runtime.py']}
    worker = ('k1plus_long_worker.py' if args.long_proxy else 'k1plus_inference_worker.py') if args.item == 'k1plus' else 'k6_oracle_worker.py'
    paths = {'core.py': 'src/v25/engine/core.py', 'runlog.py': 'src/v25/engine/runlog.py',
             'k0_regeneration_worker.py': 'scripts/v25/k0_regeneration_worker.py',
             worker: 'scripts/v26/' + worker}
    if args.item == 'k6':
        paths['k6_reference.py'] = 'scripts/v26/k6_reference.py'
    files.update({n: Path(p).read_text() for n, p in paths.items()})
    if gate:
        pilot=unpack(Path('outputs/v25/jobs/v26-k1plus-inference-pilot-r1/run.py'))
        for name,source in files.items():
            if name!='k1plus_inference_worker.py':assert source==pilot['files'][name]
        def worker_ast(source):
            return ast.dump(next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=='worker'),include_attributes=False)
        assert worker_ast(files[worker])==worker_ast(pilot['files'][worker]),'Inference function must remain identical to pilot'
    for n, source in files.items():
        if n.endswith('.py'):
            ast.parse(source, filename=n)
    phase = stage_phase if args.item == 'k1plus' else 'oracle-pilot'
    job = f'v26-{args.item}-inference-{phase}-r1'
    ref = 'aajayagh/sc203-' + job
    folder = Path('outputs/v25/jobs') / job
    folder.mkdir(exist_ok=False)
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    spec = dict(job=job, account='aajayagh', kernel_ref=ref, code_commit=commit,
                stage_sha256=sha(sp), cohort_sha256=sha(cp), runtime_sha256=sha(runtime),
                wheels=json.loads(old['files']['wheels-expected.json']),
                source_ids=source_ids, runtime_assets_only=True,phase=staged['phase'],
                stage_item=args.item, scientific_split='train')
    if gate:spec.update(scale_part=args.scale_part,pilot_gate_sha256=sha(gate))
    if args.long_proxy:
        spec['cohort'] = cohort
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files, spec=spec)).encode(), 9)).decode()
    code = ('import base64,json,os,sys,zlib\nfrom pathlib import Path\nBLOB="' + blob + '"\n'
            'if __name__=="__main__":\n'
            '    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
            '    for n,s in b["files"].items():\n'
            '        p=Path(n);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)\n'
            '    sys.path.insert(0,str(Path.cwd()))\n'
            '    from k0_regeneration_worker import sha\n'
            '    roots=[p.parent for p in Path("/kaggle/input").rglob("k0-stage/result.json") if sha(p)==b["spec"]["runtime_sha256"]]\n'
            '    assert len(roots)==1\n'
            '    for pin in b["spec"]["wheels"]["files"]:assert sha(roots[0]/"wheels"/pin["filename"])==pin["sha256"]\n'
            '    os.environ["PIP_NO_INDEX"]="1";os.environ["PIP_FIND_LINKS"]=str(roots[0]/"wheels")\n'
            '    from kaggle_runtime import configure\n    configure()\n'
            '    from ' + worker[:-3] + ' import main\n    main(b["spec"])\n')
    ast.parse(code)
    (folder/'run.py').write_text(code)
    prereg = Path('docs/v26/prereg') / ('K1plus.md' if args.item == 'k1plus' else 'K6.md')
    out = ('k1plus-long' if args.long_proxy else 'k1plus-inference') if args.item == 'k1plus' else 'k6-oracle'
    metadata = dict(id=ref, title='SC203 ' + job, code_file='run.py', language='python',
                    kernel_type='script', is_private=True, enable_gpu=True, enable_internet=False,
                    dataset_sources=[], kernel_sources=[sm['kernel_ref'], rm['kernel_ref']])
    manifest = dict(account='aajayagh', kernel_ref=ref, code_commit=commit,
                    inputs=[dict(ref=str(p), sha256=sha(p)) for p in [cp, sp, runtime, prereg]+([gate] if gate else [])],
                    source_hashes={n: hashlib.sha256(s.encode()).hexdigest() for n, s in files.items()},
                    script_sha256=sha(folder/'run.py'), outputs=[], start_utc=None, end_utc=None,
                    gpu_hours=0, cpu_hours=0, status='PREPARED', failure_cause=None,
                    timeout_s=7200, attempt=1, created_utc=datetime.now(timezone.utc).isoformat(),
                    result_path=out+'/result.json', collect_roots=[out, 'runtime-lock.json'],
                    source_ids=source_ids, phase=phase, runtime_assets_only=True)
    for name, value in [('kernel-metadata.json', metadata), ('manifest.json', manifest)]:
        (folder/name).write_text(json.dumps(value, indent=2) + '\n')
    print(json.dumps(dict(job=job, sources=16, submitted=False, scientific_compute_local=False)))


if __name__ == '__main__':
    main()
