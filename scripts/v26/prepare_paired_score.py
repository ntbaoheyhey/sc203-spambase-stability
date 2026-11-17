"""Four native-owner CPU parts for a completed fresh K1+/K6 pilot."""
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
from prepare_t0 import unpack
from prepare_ear_pair import verified
from heldout_plan import scale_plan


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('item', choices=['k1plus', 'k6', 'k2', 'k3', 'k5'])
    parser.add_argument('--profile',choices=['decision','position'],default='decision')
    parser.add_argument('--parity-job',help='Explicit hash-verified PASS receipt required for decision profile')
    phases=parser.add_mutually_exclusive_group()
    phases.add_argument('--scale-part',type=int,choices=range(3))
    phases.add_argument('--deployable',action='store_true')
    args = parser.parse_args()
    if args.profile == 'decision' and not args.parity_job:
        parser.error('--profile decision requires an explicit --parity-job with a verified PASS')
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    cp = Path('outputs/v26/cohorts') / (args.item+'_train64.json')
    cohort = json.loads(cp.read_text())
    boundary = args.item in ['k2', 'k3']
    phase = 'oracle-pilot' if args.item == 'k6' else 'pilot'
    if args.deployable:
        assert args.item=='k6';phase='deployable-pilot'
    gate=None;heldout=None
    if args.scale_part is not None:
        gate_phase='deployable-pilot' if args.item=='k6' else 'pilot'
        gate_root='boundary-aggregate' if boundary else 'pilot-aggregate'
        gate,_,gr=verified(f'v26-{args.item}-aggregate-{gate_phase}-r1',gate_root+'/result.json')
        assert gr['cohort_sha256']==sha(cp) and gr['n_sources']==16
        if args.item=='k1plus':assert gr['next_action']=='SCALE_TO_64'
        else:heldout=scale_plan(cohort,gr,args.scale_part)
        phase=f'scale-p{args.scale_part}'
        source_ids=cohort['source_ids'][16+16*args.scale_part:32+16*args.scale_part]
    else:source_ids=cohort['pilot_source_ids']
    output_root = 'schedule-inference' if args.item=='k5' else ('boundary-inference' if boundary else ('k1plus-inference' if args.item == 'k1plus' else 'k6-oracle'))
    if args.deployable:output_root='k6-deployable'
    if heldout:output_root='heldout-inference'
    ip, im, inference = verified(f'v26-{args.item}-inference-{phase}-r1', output_root+'/result.json')
    stage_phase=phase if gate else 'pilot'
    sp, sm, stage = verified(f'v26-{args.item}-stage-{stage_phase}-r1', 'fresh-stage/result.json')
    assert inference['n_sources'] == stage['n_sources'] == 16
    assert inference['cohort_sha256'] == stage['cohort_sha256'] == sha(cp)
    assert set(inference['source_ids']) == set(source_ids)
    if gate:
        assert inference['status']==('COMPLETE_HELDOUT_SCALE_PART_INFERENCE' if heldout else 'COMPLETE_K1PLUS_SCALE_PART_INFERENCE')
        assert inference['scale_part']==args.scale_part
        if heldout:assert inference['plan']==heldout and inference['pilot_gate_sha256']==sha(gate)
        assert stage['pilot_gate_sha256']==sha(gate) and stage['scale_part']==args.scale_part
    owner='lquangnhtt' if args.item=='k5' else 'aajayagh'
    assert im['account'] == sm['account'] == owner
    if args.item in ['k6','k5'] or boundary:
        assert len(inference['identity_checks'])==2
        assert all(r['all_pass'] for r in inference['identity_checks'])
    if args.item == 'k3' and not heldout:
        assert len(inference['shape_checks'])==2 and all(r['all_pass'] for r in inference['shape_checks'])
    fixture, fm, fr = verified('v26-k4-tests-r1', 'k4-tests/result.json')
    assert fr['all_pass'] and fr['tests'] == 6
    for name, path in [('k4_contract.py', 'scripts/v26/k4_contract.py'), ('test_k4.py', 'tests/v26/test_k4.py')]:
        assert sha(path) == fm['source_hashes'][name]
    generated = {r['item_id']: r for r in inference['rows']}
    prior_generated={};prior_ref=None;prior_inputs=[]
    if args.deployable:
        op,om,prior=verified('v26-k6-inference-oracle-pilot-r1','k6-oracle/result.json')
        assert inference['status']=='COMPLETE_K6_DEPLOYABLE_PILOT_INFERENCE' and inference['oracle_sha256']==sha(op)
        assert prior['cohort_sha256']==sha(cp) and prior['source_ids']==source_ids
        prior_generated={r['item_id']:r for r in prior['rows']};prior_ref=om['kernel_ref'];prior_inputs=[op,Path('docs/v26/prereg/K6_DEPLOYABLE_IMPLEMENTATION.md')]
    model_arms = ['S_on', 'S_off', 'S_fix'] if args.item == 'k1plus' else ['zero_g1', 'zero_g2', 'oracle_g1', 'oracle_g2']
    if args.item == 'k2':model_arms = ['hard','peak','L1','L5','carry_hard','carry_peak','carry_L1','carry_L5']
    if args.item == 'k3':model_arms = ['B645','Z646','R646']
    if args.item == 'k5':model_arms = ['U10','T10','R10']
    if args.deployable:model_arms=['zero_g1','zero_g2','input_g1','input_g2','self_g1','self_g2']
    if heldout:model_arms=heldout['arms']
    entries = []
    for row in stage['rows']:
        assert row['official_split'] == 'train'
        sid = row['source_id']
        entry = dict(item_id=row['id'], id=row['id'], source_id=sid, official_split='train',
                     domain=row['vocal_class'], group=row['stratum'], input_group=row['group'], arms={})
        for arm in ['C', 'X']:
            entry['arms'][arm] = dict(path='fresh-stage/'+row[arm+'_file'], sha256=row[arm+'_sha256'],
                source_id=sid, frames=1323000, source_ref=sm['kernel_ref'])
        for arm in model_arms:
            reused=args.deployable and arm.startswith('zero_')
            pin = (prior_generated if reused else generated)[row['id']]['arms'][arm]
            entry['arms'][arm] = dict(path=('k6-oracle' if reused else output_root)+'/'+pin['file'], sha256=pin['sha256'],
                source_id=sid, frames=1323000, source_ref=prior_ref if reused else im['kernel_ref'])
        if args.item == 'k1plus':
            pin = generated[row['id']]['arms']['chunk2']
            entry['chunk2'] = dict(path=output_root+'/'+pin['file'], sha256=pin['sha256'],
                                   source_id=sid, frames=441000, source_ref=im['kernel_ref'])
        entries.append(entry)
    assert [r['source_id'] for r in entries] == source_ids
    old = unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    files = {k: v for k, v in old['files'].items() if k != 't0_score_worker.py'}
    paths = {'paired_score_worker.py': 'scripts/v26/paired_score_worker.py',
             'k4_contract.py': 'scripts/v26/k4_contract.py', 'test_k4.py': 'tests/v26/test_k4.py',
             'segments.py': 'src/v25/toolkit/segments.py', 'align.py': 'src/v25/toolkit/align.py'}
    if boundary:
        paths.update({'boundary_score_worker.py':'scripts/v26/boundary_score_worker.py',
                      'boundary_contract.py':'scripts/v26/boundary_contract.py',
                      'pilot_contract.py':'scripts/v26/pilot_contract.py',
                      'test_boundary_score.py':'tests/v26/test_boundary_score.py'})
    if args.item=='k5':
        paths.update({'schedule_score_worker.py':'scripts/v26/schedule_score_worker.py',
                      'schedule_contract.py':'scripts/v26/schedule_contract.py',
                      'pilot_contract.py':'scripts/v26/pilot_contract.py',
                      'test_schedule_decision.py':'tests/v26/test_schedule_decision.py'})
    diagnostic_inputs=([gate] if gate else [])+prior_inputs
    if heldout:diagnostic_inputs.append(Path('docs/v26/prereg/HELDOUT_SCALE_IMPLEMENTATION.md'))
    if args.item=='k2':
        paths['artifact_features.py']='src/v25/toolkit/artifact_features.py'
        for code in ['e3','e5']:
            old_manifest=Path('outputs/v25/jobs')/('ear-pair-'+code+'-full40-cont-p0-r1')/'manifest.json'
            old_pin=json.loads(old_manifest.read_text())
            assert old_pin['status']=='COMPLETE' and old_pin['source_hashes']['artifact_features.py']==sha(paths['artifact_features.py'])
            diagnostic_inputs.append(old_manifest)
        diagnostic_inputs.append(Path('docs/v26/prereg/K2_DIAGNOSTIC_FEATURES.md'))
    files.update({n: Path(p).read_text() for n, p in paths.items()})
    if args.profile=='decision':
        parity,_,checked=verified(args.parity_job,'decision-parity/result.json')
        assert checked['all_pass'] and checked['tests']==checked['fixture_sources']==1 and checked['tolerance']==0
        assert checked['decision_score_source_hashes']['paired_score_worker.py']==sha(paths['paired_score_worker.py'])
        diagnostic_inputs.extend([parity,Path('docs/v28/REQUEST_v28a.md')])
    for n, source in files.items():
        if n.endswith('.py'):
            ast.parse(source, filename=n)
    prereg = Path('docs/v26/prereg') / ('K1plus.md' if args.item == 'k1plus' else args.item.upper()+'.md')
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    for part in range(4):
        selected = entries[part::4]
        job = f'v26-{args.item}-score-{phase}-p{part}-r1'
        ref = owner+'/sc203-' + job
        folder = Path('outputs/v25/jobs')/job
        folder.mkdir(exist_ok=False)
        spec = dict(old['spec'], job=job, account=owner, kernel_ref=ref, code_commit=commit,
                    part=part, item=args.item, phase=phase, entries=selected,scoring_profile=args.profile,
                    source_ids=[r['source_id'] for r in selected], cohort_sha256=sha(cp),
                    arms=['C', 'X']+model_arms,
                    source_hashes={n: hashlib.sha256(s.encode()).hexdigest() for n, s in files.items()})
        spec['offline_bootstrap'] = dict(spec['offline_bootstrap'], account=owner)
        blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files, spec=spec)).encode(), 9)).decode()
        code = ('import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB="' + blob + '"\n'
                'if __name__=="__main__":\n'
                '    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
                '    for n,s in b["files"].items():\n'
                '        p=Path(n);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)\n'
                '    sys.path.insert(0,str(Path.cwd()))\n'
                '    from offline_bootstrap_worker import main as bootstrap\n    bootstrap(b["spec"]["offline_bootstrap"])\n'
                '    from stage_metric_cache import main as stage\n    stage(b["spec"])\n'
                '    from paired_score_worker import main\n    main(b["spec"])\n')
        if boundary:code=code.replace('from paired_score_worker import main','from boundary_score_worker import main')
        if args.item=='k5':code=code.replace('from paired_score_worker import main','from schedule_score_worker import main')
        ast.parse(code)
        (folder/'run.py').write_text(code)
        metadata = dict(id=ref, title='SC203 '+job, code_file='run.py', language='python',
                        kernel_type='script', is_private=True, enable_gpu=False, enable_internet=False,
                        dataset_sources=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'],
                        kernel_sources=[im['kernel_ref'], sm['kernel_ref'],
                                        'lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110'])
        if prior_ref:metadata['kernel_sources'].append(prior_ref)
        manifest = dict(account=owner, kernel_ref=ref, code_commit=commit,
                        inputs=[dict(ref=str(p), sha256=sha(p)) for p in [cp, ip, sp, prereg, fixture]+diagnostic_inputs],
                        source_hashes=spec['source_hashes'], script_sha256=sha(folder/'run.py'),
                        outputs=[], start_utc=None, end_utc=None, gpu_hours=0, cpu_hours=0,
                        status='PREPARED', failure_cause=None, timeout_s=43200, attempt=1,
                        created_utc=datetime.now(timezone.utc).isoformat(),
                        result_path=('boundary-score' if boundary else 'paired-score')+'/result.json', collect_roots=['boundary-score' if boundary else 'paired-score', 'runtime-lock.json'],
                        source_ids=spec['source_ids'], phase=phase,scoring_profile=args.profile)
        if args.item=='k5':manifest['collect_roots'].append('schedule-score-fixtures')
        for name, value in [('kernel-metadata.json', metadata), ('manifest.json', manifest)]:
            (folder/name).write_text(json.dumps(value, indent=2)+'\n')
    print(json.dumps(dict(item=args.item, parts=4, sources=16, submitted=False)))


if __name__ == '__main__':
    main()
