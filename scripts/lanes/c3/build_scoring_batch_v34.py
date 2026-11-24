"""Batch missing DEV_FIT32 scores using the existing raw-support metric recipes."""
import argparse
import hashlib
import json
from pathlib import Path

from devfit32_inputs_v34 import FAST, OUT, cohort, load_scores, prior_reference_clap
from kaggle_v34 import program, submit
from recover_blend_scalars_v34 import REF as BLEND_RECOVERY, PLAN as BLEND_PLAN, TARGET as BLEND_SCALARS

KINDS = {'C': 'C.flac', 'X': 'X.flac', 'S': 'S.wav', 'Cv_FLOAT': 'Cv_FLOAT.wav'}
ASSETS = 'lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110'
WHEELS = 'lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'


def make_batch(mode, account, requests, components, resume=None, repair_refs=(), seconds=21600, noise_controls=False,
               include_reference_clap=False, run_components=(), requested_arms=()):
    lock, membership = cohort()
    if run_components and (not resume or not set(run_components)<=set(components)):
        raise ValueError('A component-only recovery needs the original resume plan and a subset of its components')
    selected_arms = set(requested_arms)
    if selected_arms and mode != 'requests':
        raise ValueError('Select target arms only from delivered scoring requests')
    saved = load_scores()
    have = {(k,a):v for k,a,v in saved['data']}
    kernels = {ASSETS}
    datasets = {WHEELS}
    candidates = {}
    arm_mounts = {}
    pcm_aliases = {}
    prior_vectors = set()
    if include_reference_clap:
        if mode != 'requests' or list(components) != ['clap'] or not requests:
            raise ValueError('Combine reference embeddings with a delivered CLAP-only request')
        prior_vectors = {(key,arm,digest) for group in prior_reference_clap().values()
                         for key,arm,_,digest in group['bindings']}
    repair_refs = set(repair_refs)
    if repair_refs and mode != 'blend':
        raise ValueError('Targeted mount recovery is supported for the blend grid')
    repair_rows = set()
    identified_refs = set()
    post_reference = {}
    def add(key, arm, pin, clean, x):
        if arm == 'POST' and key in saved['post_pins']:
            if saved['post_pins'][key] != (pin['sha256'], clean['sha256']):
                raise ValueError('Stored POST scores refer to different waveform files for '+key)
        value = {s: pin[s] for s in ('path','sha256')}
        row = candidates.setdefault(key, {'clean':clean, 'x':x, 'arms':{}})
        old = row['arms'].setdefault(arm,value)
        if old['sha256'] != value['sha256'] or row['clean']['sha256'] != clean['sha256']:
            raise ValueError(f'Different waveforms named {arm} for {key}')

    if mode == 'reference' or include_reference_clap:
        for job in ('latent-fit4-r1','latent-fit-p001-r2'):
            folder = OUT/'jobs'/('c3-v33-'+job)
            kernels.add(json.loads((folder/'manifest.json').read_text())['kernel_ref'])
            for p in folder.glob('collected/c3-v33-latents/items/*/record.json'):
                r = json.loads(p.read_text())
                key = r['row_id']
                if key not in membership:
                    continue
                assert r['split'] == 'DEV_FIT' and r['split_lock_sha256'] == lock
                files = {f['name']:f for f in r['files']}
                pins = {arm:dict(path=f'c3-v33-latents/items/{key}/{name}',sha256=files[name]['sha256'])
                        for arm,name in KINDS.items()}
                for arm, pin in pins.items():
                    add(key,arm,pin,pins['C'],pins['X'])
    if mode != 'reference':
        if mode == 'blend':
            base = OUT/'requests'
            requests = [base/'v33_blend_m1_p001_fast.json', *sorted(base.glob('c4_v33_blend_m1_p00[2-8]_fast.json'))]
            assert len(requests)==8
        if mode == 'post4':
            if requests or list(components) != ['pq','visqol']:
                raise ValueError('The four-source POST pilot uses its delivered requests and only PQ and ViSQOL')
            requests = [OUT/'requests'/f'v33_post_p{i:03}_full.json' for i in range(1,5)]
            if saved['post_pins'] and not resume:
                raise ValueError('Use the published POST scores or resume the original partial run')
            path = OUT/'jobs/c3-v33-reference28-full-r3/collected/c3-v33-devfit-scores/result.json'
            original = json.loads(path.read_text())
            assert original['split_lock_sha256'] == lock and original['status'] == 'COMPLETE'
            post_reference = {r['row_id']: r for r in original['rows'] if r['arm'] == 'S'}
        for p in requests:
            r = json.loads(p.read_text())
            assert r['split_lock_sha256'] == lock and r.get('split') == 'DEV_FIT'
            mounts = set(r.get('kernel_sources', []))
            eligible = not repair_refs or bool(mounts & repair_refs)
            if eligible:
                kernels.update(mounts)
                datasets.update(r.get('dataset_sources', []))
                identified_refs.update(mounts & repair_refs)
                repair_rows.update(item['row_id'] for item in r['items'])
            for item in r['items']:
                key=item['row_id']; assert key in membership and item['source_id']==membership[key]['source_id']
                pins=item['arms']
                if mode == 'post4':
                    s_row = post_reference[key]
                    assert s_row['source_id'] == item['source_id'] and s_row['score_support'] == [0,1320960]
                    assert all(s_row['audio_pins'][a]['sha256'] == pins[a]['sha256'] for a in ('C','S','X'))
                    assert have[key,'S']['pq'] == s_row['audiobox']['PQ']
                    assert have[key,'S']['visqol'] == s_row['visqol']['value']
                for arm in r['candidate_arms']:
                    if selected_arms and arm not in selected_arms:
                        continue
                    if mode == 'focus-eq' and arm != 'DEEPAFX_ST_EQ':
                        continue
                    if mode == 'post4' and arm != 'POST':
                        continue
                    if mode == 'blend' and arm in ('S','X'):
                        continue
                    add(key,arm,pins[arm],pins['C'],pins['X'])
                    if selected_arms:
                        arm_mounts[key,arm] = [pins[a].get('kernel_ref') for a in (arm,'C','X')]
                    matched = item.get('paired_correct_x', {}).get(arm)
                    candidate_pcm = pins[arm].get('pcm_float32_sha256')
                    if matched and candidate_pcm and candidate_pcm == matched.get('pcm_float32_sha256'):
                        original = r['requested_comparisons']['reference']['per_strength'][arm]
                        assert original.startswith('IAD_SONIC_w') and original != arm
                        pcm_aliases[key,arm] = original
    if repair_refs != identified_refs:
        raise ValueError('Unknown component source in recovery request')
    if mode == 'post4':
        pilot = set(post_reference)
        assert len(pilot) == 28 and set(candidates) == pilot
        membership = {key: membership[key] for key in sorted(pilot)}
    if mode == 'focus-eq':
        eligible = {k:r for k,r in membership.items()
                    if r['types'] in (['dark'],['xband']) and not r['hidden_clipping'][0]}
        assert len(eligible) == 17 and len({r['source_id'] for r in eligible.values()}) == 16
        if candidates.keys() != eligible.keys():
            raise ValueError('DeepAFx EQ must cover the exact locked single dark/xband variants')
        membership = eligible
    if set(candidates) != set(membership):
        raise ValueError('Merged render inputs must cover exactly 32 sources / 224 variants')
    if mode == 'requests':
        arm_set = {a for row in candidates.values() for a in row['arms']}
        if selected_arms - arm_set:
            raise ValueError('Missing requested target arms: ' + ', '.join(sorted(selected_arms - arm_set)))
        if any(set(row['arms']) != arm_set for row in candidates.values()):
            raise ValueError('Every delivered arm needs the same 224 row IDs')
    if noise_controls:
        # One prespecified S waveform per source, measured in a separate run from
        # the original reference batch. Keep these control rows out of the arm curve.
        if mode != 'requests':
            raise ValueError('Run repeat controls with a delivered independent arm batch')
        first = {}
        for key, info in membership.items():
            first.setdefault(info['source_id'], key)
        for job in ('latent-fit4-r1', 'latent-fit-p001-r2'):
            folder = OUT / 'jobs' / ('c3-v33-' + job)
            kernels.add(json.loads((folder / 'manifest.json').read_text())['kernel_ref'])
            for key in first.values():
                record = folder / 'collected/c3-v33-latents/items' / key / 'record.json'
                if not record.is_file():
                    continue
                old = json.loads(record.read_text())
                pin = next(x for x in old['files'] if x['name'] == 'S.wav')
                candidates[key]['arms']['C3_REPEAT_S'] = {
                    'path': f'c3-v33-latents/items/{key}/S.wav', 'sha256': pin['sha256']}
        assert sum('C3_REPEAT_S' in r['arms'] for r in candidates.values()) == 32
    for key, item in candidates.items():
        for arm, pin in item['arms'].items():
            if (repair_refs and key not in repair_rows) or (key,arm) in pcm_aliases:
                pin['components'] = []
                continue
            if arm == 'C3_REPEAT_S':
                pin['components'] = [c for c in ('pq', 'fast') if c in components]
                continue
            observed=have.get((key,arm),{})
            if mode == 'post4':
                # Keep the original plan when resuming. The remote worker skips saved slots.
                pin['components'] = list(components)
                continue
            pin['components']=[c for c in components if (c=='clap' and (key,arm,pin['sha256']) not in prior_vectors) or
                               (c=='fast' and any(m not in observed for m in FAST)) or
                               (c in ('pq','visqol') and c not in observed)]
    if selected_arms and not noise_controls and not include_reference_clap:
        needed = {ref for k,r in candidates.items() for a,pin in r['arms'].items() if pin['components']
                  for ref in arm_mounts[k,a]}
        if needed and None not in needed:
            if not needed.issubset(kernels):
                raise ValueError('A candidate file refers to a kernel outside its delivered request')
            kernels = {ASSETS, *needed}
    modules=['scorer_v33.py','manifest_v33.py','c1_runtime.py','c1_sources.json','c1_metric_pins.json',
             'msr.py','lsd.py','sonicmaster_types.py','vendor/msrkit/calculate_metrics.py']
    files=['src/lanes/c3/eval/'+name for name in modules]
    files+=['src/lanes/c3/vendor/sonicmaster/evaluation/evaluate_control_multiple_degs_mass.py']
    spec=dict(account=account, split_lock=lock, membership=membership, rows=candidates,
              asset_ref=ASSETS, components=components, repair_refs=sorted(repair_refs), files={p:Path(p).read_text() for p in files})
    if mode == 'focus-eq':
        spec['panel'] = 'FOCUS_EQ_DEV_FIT16'
    if mode == 'post4':
        spec['panel'] = 'POST_DEV_FIT_E2_4'
        spec['reference_s'] = {k: {m: have[k,'S'][m] for m in components} for k in membership}
        for path in ('src/lanes/c3/post4_summary_v34.py','src/lanes/c3/devfit32_tables_v34.py'):
            spec['files'][path] = Path(path).read_text()
    if pcm_aliases:
        spec['pcm_aliases'] = sorted([key, arm, original] for (key, arm), original in pcm_aliases.items())
    spec['plan_id']=hashlib.sha256(json.dumps(spec,sort_keys=True).encode()).hexdigest()
    if run_components:
        spec['run_components'] = list(run_components)
    spec['worker_seconds'] = max(60, seconds - 300)
    if resume:
        if not resume.startswith(account+'/sc203-c3-v34-'):
            raise ValueError('Resume must refer to an earlier C3 run on this account')
        spec['resume']=resume
        if resume == BLEND_RECOVERY and BLEND_SCALARS.is_file():
            if spec['plan_id'] != BLEND_PLAN:
                raise ValueError('Blend scalar checkpoint belongs to a different plan')
            spec['scalar_resume'] = BLEND_SCALARS.read_text()
        else:
            kernels.add(resume)
    source=program(Path('src/lanes/c3/devfit32_batch_v34.py'),spec,'batch_v34')
    return source,sorted(kernels),sorted(datasets)


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('owner')
    parser.add_argument('name')
    parser.add_argument('mode', choices=('reference','blend','requests','post4','focus-eq'))
    parser.add_argument('--request',type=Path,action='append',default=[])
    parser.add_argument('--arm',action='append',default=[],help='Score this delivered candidate on every row; repeat for multiple new arms')
    parser.add_argument('--components',nargs='+',choices=('pq','fast','visqol','clap'))
    parser.add_argument('--noise-controls',action='store_true')
    parser.add_argument('--include-reference-clap',action='store_true')
    parser.add_argument('--resume')
    parser.add_argument('--run-components',nargs='+',choices=('pq','fast','visqol','clap'),
                        help='Recover only these components of the original --resume plan')
    parser.add_argument('--repair-ref',action='append',default=[])
    parser.add_argument('--seconds',type=int,default=21600)
    args=parser.parse_args()
    components = args.components or (['pq','visqol'] if args.mode == 'post4' else ['pq','fast'])
    source, kernels, datasets=make_batch(args.mode,args.owner,args.request,components,args.resume,
                                         args.repair_ref,args.seconds,args.noise_controls,args.include_reference_clap,
                                         args.run_components,args.arm)
    submit(args.owner,args.name,source,kernels,datasets,timeout=args.seconds)
