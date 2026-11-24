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
sys.path[:0]=['scripts/v25','scripts/v26']
from prepare_ear_pair import verified
from heldout_plan import scale_plan


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('item', choices=['k1plus', 'k6', 'k2', 'k3', 'k5', 'k7'])
    parser.add_argument('--owner', choices=['aajayagh', 'lquangnhtt', 'tietietie'])
    parser.add_argument('--attempt', type=int, choices=[1, 2, 3], default=1)
    phase_args=parser.add_mutually_exclusive_group()
    phase_args.add_argument('--long-proxy', action='store_true')
    phase_args.add_argument('--scale-part',type=int,choices=range(3))
    args = parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    cp = Path('outputs/v26/cohorts') / (args.item + '_train64.json')
    cohort = json.loads(cp.read_text())
    extra_inputs = []
    if args.item == 'k7':
        sys.path.insert(0, 'scripts/v28')
        from k7_prerequisites import scale_prerequisite
        extra_inputs, _ = scale_prerequisite()
        extra_inputs.extend([Path('docs/v29/K7_OWNER_ROUTING.md'),
                             Path('outputs/v29/provenance/k7_owner_quota_readback.json')])
    if args.attempt != 1:
        assert args.item == 'k7' and args.long_proxy
        prior = Path(f'outputs/v25/jobs/v26-k7-stage-long-proxy-r{args.attempt-1}/manifest.json')
        failed = json.loads(prior.read_text())
        assert failed['status'] == 'ERROR' and failed['end_utc']
        extra_inputs.append(prior)
    assert cohort['status'] == 'LOCKED_FRESH_TRAIN_PAIRED_COHORT'
    assert cohort['restoration_scores_read'] == cohort['metric_calls'] == 0
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(cp)]) == cp.read_bytes()
    assert not args.long_proxy or args.item in ['k1plus','k7']
    assert args.item!='k7' or args.long_proxy, 'K7 initial staging uses the locked 90 s proxy'
    phase = 'scale' if args.scale_part is not None else ('long_proxy' if args.long_proxy else 'pilot')
    gate=None;fixture=None
    heldout=None
    if phase=='scale':
        assert args.item!='k7', 'K7 scale needs its long-proxy executor'
        phase_tag='deployable-pilot' if args.item=='k6' else 'pilot'
        root='boundary-aggregate' if args.item in ['k2','k3'] else 'pilot-aggregate'
        gate,_,gr=verified(f'v26-{args.item}-aggregate-{phase_tag}-r1',root+'/result.json')
        assert gr['cohort_sha256']==sha(cp) and gr['n_sources']==16
        if args.item=='k1plus':
            assert gr['status']=='COMPLETE_FRESH_PILOT_AGGREGATE' and gr['next_action']=='SCALE_TO_64'
        else:
            heldout=scale_plan(cohort,gr,args.scale_part)
            fixture,fm,fr=verified('v26-heldout-scale-tests-r1','heldout-tests/result.json')
            assert fr['all_pass'] and fr['tests']==8
            assert sha('scripts/v26/heldout_plan.py')==fm['source_hashes']['heldout_plan.py']
        start=16+16*args.scale_part;rows=cohort['rows'][start:start+16]
        assert not {r['source_id'] for r in rows}.intersection(cohort['pilot_source_ids'])
    else:
        rows = [r for r in cohort['long_proxy_rows'] if r['source_id'] in cohort['pilot_source_ids']] if args.long_proxy else cohort['rows'][:16]
        assert {r['source_id'] for r in rows} == set(cohort['pilot_source_ids'])
    assert len({r['source_id'] for r in rows}) == 16
    clean_stages = sorted({(r['clean_stage_ref'], r['clean_stage_sha256']) for r in rows})
    owner='lquangnhtt' if args.item in ['k5','k7'] else 'aajayagh'
    recruitment_owner = owner
    if args.owner:
        assert args.item == 'k7', 'Owner routing is scoped to the unsubmitted K7 cohort'
        owner = args.owner
    assert all(ref.startswith(recruitment_owner+'/sc203-') for ref,_ in clean_stages)
    prereg = Path('docs/v26/prereg') / ('K1plus.md' if args.item == 'k1plus' else args.item.upper()+'.md')
    files = {'fresh_stage_worker.py': Path('scripts/v26/fresh_stage_worker.py').read_text(),
             'train_stage_worker.py': Path('scripts/v25/train_stage_worker.py').read_text()}
    if heldout:files['heldout_plan.py']=Path('scripts/v26/heldout_plan.py').read_text()
    for name, source in files.items():
        ast.parse(source, filename=name)
    spec = dict(cohort=cohort, cohort_sha256=sha(cp), rows=rows, phase=phase,
                clean_stages=[dict(ref=ref, sha256=digest) for ref, digest in clean_stages],
                max_transfer_bytes=1_000_000_000)
    if owner != recruitment_owner:
        # Reuse the existing pinned Hugging Face C-staging route. No sharing or
        # cross-owner transport is introduced; every C hash must match on Kaggle.
        original = {}
        timestamp_bounds = {}
        for ref, digest in clean_stages:
            path, old_manifest, result = verified(ref.split('/sc203-')[1], 'train-stage/result.json')
            assert sha(path) == digest
            extra_inputs.append(path)
            original.update({r['source_id']: r for r in result['rows'] if r['eligible_for_cohort']})
            start = int(datetime.fromisoformat(old_manifest['start_utc']).timestamp()) - 5
            stop = int(datetime.fromisoformat(old_manifest['end_utc']).timestamp()) + 6
            assert 0 < stop-start <= 1800
            timestamp_bounds.update({r['source_id']: [start, stop] for r in result['rows'] if r['eligible_for_cohort']})
            if args.attempt > 1:
                extra_inputs.append(path.parents[2]/'manifest.json')
        ids = list(dict.fromkeys(r['source_id'] for r in rows))
        spec['native_clean_restage'] = dict(items=[original[s] for s in ids],
            dataset_revision=cohort['dataset_revision'], pool_sha256=cohort['sampling_frame_sha256'],
            max_transfer_bytes=1_000_000_000)
        if args.attempt > 1:
            spec['restore_peak_timestamps'] = {sid: timestamp_bounds[sid] for sid in ids}
            helper = Path('scripts/v29/restore_wav_container.py')
            files[helper.name] = helper.read_text()
            ast.parse(files[helper.name], filename=helper.name)
            extra_inputs.extend([helper, Path('docs/v29/K7_STAGE_REMEDY.md')])
    if phase=='scale':spec.update(scale_part=args.scale_part,pilot_gate=dict(sha256=sha(gate),next_action=gr['next_action']))
    if heldout:spec.update(heldout_plan=heldout,pilot_gate_result=gr)
    phase_tag=f'scale-p{args.scale_part}' if phase=='scale' else ('long-proxy' if args.long_proxy else 'pilot')
    job = f'v26-{args.item}-stage-' + phase_tag + f'-r{args.attempt}'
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
    if 'native_clean_restage' in spec:
        code = code.replace('    from fresh_stage_worker import main',
            '    from train_stage_worker import main as stage_clean\n'
            '    stage_clean(b["spec"]["native_clean_restage"])\n'
            '    from fresh_stage_worker import main')
        ast.parse(code)
    (folder / 'run.py').write_text(code)
    metadata = dict(id=ref, title='SC203 ' + job, code_file='run.py', language='python',
                    kernel_type='script', is_private=True, enable_gpu=False,
                    enable_internet=True, dataset_sources=[],
                    kernel_sources=[] if 'native_clean_restage' in spec else [ref for ref, _ in clean_stages])
    manifest = dict(account=owner, kernel_ref=ref,
                    code_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
                    inputs=[dict(ref=str(p), sha256=sha(p)) for p in [cp, prereg]+extra_inputs+([gate] if gate else [])+
                            ([fixture,Path('docs/v26/prereg/HELDOUT_SCALE_IMPLEMENTATION.md')] if fixture else [])],
                    source_hashes={n: hashlib.sha256(s.encode()).hexdigest() for n, s in files.items()},
                    script_sha256=sha(folder/'run.py'), outputs=[], start_utc=None, end_utc=None,
                    gpu_hours=0, cpu_hours=0, status='PREPARED', failure_cause=None,
                    timeout_s=3600, attempt=args.attempt, created_utc=datetime.now(timezone.utc).isoformat(),
                    result_path='fresh-stage/result.json', collect_roots=['fresh-stage'],
                    source_ids=sorted({r['source_id'] for r in rows}),phase=phase,
                    native_clean_restage=owner != recruitment_owner)
    if 'native_clean_restage' in spec:
        manifest['collect_roots'].append('train-stage')
    for name, value in [('kernel-metadata.json', metadata), ('manifest.json', manifest)]:
        (folder/name).write_text(json.dumps(value, indent=2) + '\n')
    print(json.dumps(dict(job=job, sources=16, phase=phase, submitted=False)))


if __name__ == '__main__':
    main()
