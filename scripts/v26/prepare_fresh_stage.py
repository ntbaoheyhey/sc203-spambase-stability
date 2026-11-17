"""Package a locked K1+/K6 pilot; audio and numerical work remain on Kaggle."""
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
sys.path.insert(0,'scripts/v25')
from prepare_ear_pair import verified


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('item', choices=['k1plus', 'k6', 'k2', 'k3', 'k5', 'k7'])
    phase_args=parser.add_mutually_exclusive_group()
    phase_args.add_argument('--long-proxy', action='store_true')
    phase_args.add_argument('--scale-part',type=int,choices=range(3))
    args = parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    cp = Path('outputs/v26/cohorts') / (args.item + '_train64.json')
    cohort = json.loads(cp.read_text())
    assert cohort['status'] == 'LOCKED_FRESH_TRAIN_PAIRED_COHORT'
    assert cohort['restoration_scores_read'] == cohort['metric_calls'] == 0
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(cp)]) == cp.read_bytes()
    assert not args.long_proxy or args.item in ['k1plus','k7']
    assert args.item!='k7' or args.long_proxy, 'K7 initial staging uses the locked 90 s proxy'
    phase = 'scale' if args.scale_part is not None else ('long_proxy' if args.long_proxy else 'pilot')
    gate=None
    if phase=='scale':
        assert args.item=='k1plus','Other items need their separate held-out/reference gate'
        gate,_,gr=verified('v26-k1plus-aggregate-pilot-r1','pilot-aggregate/result.json')
        assert gr['status']=='COMPLETE_FRESH_PILOT_AGGREGATE' and gr['cohort_sha256']==sha(cp)
        assert gr['next_action']=='SCALE_TO_64' and gr['n_sources']==16
        start=16+16*args.scale_part;rows=cohort['rows'][start:start+16]
        assert not {r['source_id'] for r in rows}.intersection(cohort['pilot_source_ids'])
    else:
        rows = [r for r in cohort['long_proxy_rows'] if r['source_id'] in cohort['pilot_source_ids']] if args.long_proxy else cohort['rows'][:16]
        assert {r['source_id'] for r in rows} == set(cohort['pilot_source_ids'])
    assert len({r['source_id'] for r in rows}) == 16
    clean_stages = sorted({(r['clean_stage_ref'], r['clean_stage_sha256']) for r in rows})
    owner='lquangnhtt' if args.item in ['k5','k7'] else 'aajayagh'
    assert all(ref.startswith(owner+'/sc203-') for ref,_ in clean_stages)
    prereg = Path('docs/v26/prereg') / ('K1plus.md' if args.item == 'k1plus' else args.item.upper()+'.md')
    files = {'fresh_stage_worker.py': Path('scripts/v26/fresh_stage_worker.py').read_text(),
             'train_stage_worker.py': Path('scripts/v25/train_stage_worker.py').read_text()}
    for name, source in files.items():
        ast.parse(source, filename=name)
    spec = dict(cohort=cohort, cohort_sha256=sha(cp), rows=rows, phase=phase,
                clean_stages=[dict(ref=ref, sha256=digest) for ref, digest in clean_stages],
                max_transfer_bytes=1_000_000_000)
    if phase=='scale':spec.update(scale_part=args.scale_part,pilot_gate=dict(sha256=sha(gate),next_action=gr['next_action']))
    phase_tag=f'scale-p{args.scale_part}' if phase=='scale' else ('long-proxy' if args.long_proxy else 'pilot')
    job = f'v26-{args.item}-stage-' + phase_tag + '-r1'
    ref = owner+'/sc203-' + job
    folder = Path('outputs/v25/jobs') / job
    folder.mkdir(exist_ok=False)
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files, spec=spec)).encode(), 9)).decode()
    code = ('import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB="' + blob + '"\n'
            'if __name__=="__main__":\n'
            '    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
            '    for n,s in b["files"].items():Path(n).write_text(s)\n'
            '    sys.path.insert(0,str(Path.cwd()))\n'
            '    from fresh_stage_worker import main\n    main(b["spec"])\n')
    ast.parse(code)
    (folder / 'run.py').write_text(code)
    metadata = dict(id=ref, title='SC203 ' + job, code_file='run.py', language='python',
                    kernel_type='script', is_private=True, enable_gpu=False,
                    enable_internet=True, dataset_sources=[],
                    kernel_sources=[ref for ref, _ in clean_stages])
    manifest = dict(account=owner, kernel_ref=ref,
                    code_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
                    inputs=[dict(ref=str(p), sha256=sha(p)) for p in [cp, prereg]+([gate] if gate else [])],
                    source_hashes={n: hashlib.sha256(s.encode()).hexdigest() for n, s in files.items()},
                    script_sha256=sha(folder/'run.py'), outputs=[], start_utc=None, end_utc=None,
                    gpu_hours=0, cpu_hours=0, status='PREPARED', failure_cause=None,
                    timeout_s=3600, attempt=1, created_utc=datetime.now(timezone.utc).isoformat(),
                    result_path='fresh-stage/result.json', collect_roots=['fresh-stage'],
                    source_ids=sorted({r['source_id'] for r in rows}),phase=phase)
    for name, value in [('kernel-metadata.json', metadata), ('manifest.json', manifest)]:
        (folder/name).write_text(json.dumps(value, indent=2) + '\n')
    print(json.dumps(dict(job=job, sources=16, phase=phase, submitted=False)))


if __name__ == '__main__':
    main()
