"""Join completed E3 waveforms into one full-profile DEV_FIT32 scoring request."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from dispatch_io_c2 import read_json, write_json
from package_v34 import BASE_RENDER, C3_PIN, JOBS, OUT, ROOT, WAVES, cohort_release


def build(jobs, *, include_original):
    release, _ = cohort_release(WAVES, 'c3-v33-waveforms')
    cohort = release['rows'][:224]
    records = {r['row_id']: r for r in cohort}
    expected = list(records)
    if len(expected) != 224 or set(Counter(r['source_id'] for r in cohort).values()) != {7}:
        raise ValueError('Expected seven variants of each of the 32 canonical DEV_FIT sources')
    parts = []
    if include_original:
        parts.append((BASE_RENDER, BASE_RENDER/'collected/iad-render/scoring_request.json'))
    for job in jobs:
        folder = JOBS / job
        progress = read_json(folder/'collected/iad-render-runtime/progress.json')
        parts.extend((folder, folder/'collected'/seg['scoring_request']) for seg in progress['segments'])
    if not parts:
        raise ValueError('No completed render segments')
    joined, pins, sources = {}, [], [WAVES]
    first = read_json(parts[0][1])
    arms = first['candidate_arms']
    if len(arms) != 5:
        raise ValueError('Expected exactly five operating points')
    checkpoint = first['renderer_provenance']['checkpoint_sha256']
    for folder, path in parts:
        request = read_json(path)
        provenance = request['renderer_provenance']
        if (request['candidate_arms'] != arms or request['split_lock_sha256'] != release['split_lock_sha256']
                or request['gate_eligible'] or request['split'] != 'DEV_FIT'
                or request['scorer_commit'] != first['scorer_commit'] or provenance['checkpoint_sha256'] != checkpoint):
            raise ValueError('Incompatible scoring shards')
        renderer = read_json(folder/'manifest.json')['kernel_ref']
        sources.append(renderer)
        pins.append(dict(kernel_ref=renderer, request=path.relative_to(ROOT).as_posix(),
                         request_sha256=sha256(path.read_bytes()).hexdigest(), **provenance))
        for item in request['items']:
            key = item['row_id']
            if key in joined or key not in records or set(item['arms']) != {'C','X',*arms}:
                raise ValueError('Unexpected or repeated variant or missing arm: ' + key)
            canonical = records[key]
            if (item['source_id'] != canonical['source_id'] or item['types'] != canonical['types']
                    or item['split'] != 'DEV_FIT' or item['inner_split'] != 'train'):
                raise ValueError('Variant metadata differs from the selected DEV_FIT cohort')
            for role in ('C','X'):
                pin = item['arms'][role]
                if (pin['sha256'] != canonical[role + '_flac_sha256']
                        or pin['pcm_float32_sha256'] != canonical[role + '_pcm_float32_sha256']):
                    raise ValueError('C/X differ between the original and full waveform stage for ' + key)
            condition = item.get('conditioning', {})
            if condition.get('x_source') == 'shuffled':
                donor = records[condition['row_id']]
                if (donor['source_id'] == canonical['source_id'] or donor['source_id'] != condition['source_id']
                        or donor['frames'] != canonical['frames'] or donor['X_flac_sha256'] != condition['sha256']):
                    raise ValueError('Invalid different-source donor for ' + key)
                condition['donor_x'] = dict(path='c3-v33-waveforms/items/'+donor['row_id']+'/X.flac',
                                            sha256=condition['sha256'],pcm_float32_sha256=donor['X_pcm_float32_sha256'])
            if folder == BASE_RENDER:
                # Mount only the full stage: an additional fit4 mount makes identical C/X ambiguous.
                rel = item['reference_record']['path']
                blob = 'outputs/lanes/c3/jobs/c3-v33-stage-fit-r3/collected/' + rel
                record = subprocess.check_output(['git','show',C3_PIN+':'+blob], cwd=ROOT)
                if json.loads(record) != canonical:
                    raise ValueError('Wrong staged reference record for '+key)
                item['reference_record'] = dict(path=rel, sha256=sha256(record).hexdigest())
            joined[key] = item
    if set(joined) != set(expected):
        raise ValueError(f'Incomplete DEV_FIT32 coverage: {len(joined)} of 224 pairs')
    x_source = joined[expected[0]].get('conditioning', {}).get('x_source', 'x')
    comparisons = dict(unit='source', intervals='paired source bootstrap, retain support failures',
                       fidelity=['Mel-SSIM','Multi-Mel-SNR','ViSQOL','LSD'], quality=['Audiobox PQ','FAD-CLAP','KL'],
                       panels=['all 32','locked FOCUS','17 upstream vocal sources','every degradation type'])
    if x_source == 'x':
        comparisons['baselines'] = ['S','X','Cv_FLOAT','DFT0_SONIC','M1','BLEND at matched PQ']
    else:
        reference_path = OUT/'requests/v34_e3_iad_devfit32_full.json'
        reference = read_json(reference_path)
        correct_items = {row['row_id']:row for row in reference['items']}
        correct_arms = {arm.rsplit('_w',1)[1]:arm for arm in reference['candidate_arms']}
        pairing = {arm:correct_arms[arm.rsplit('_w',1)[1]] for arm in arms}
        if set(correct_items) != set(joined) or reference['split_lock_sha256'] != release['split_lock_sha256']:
            raise ValueError('Correct-X request differs from the control cohort')
        if x_source == 'shuffled' and reference['renderer_provenance']['checkpoint_sha256'] != checkpoint:
            raise ValueError('Shuffled and correct-X rendering must use the same weights')
        for key,item in joined.items():
            correct = correct_items[key]
            if correct['arms']['C'] != item['arms']['C'] or correct['arms']['X'] != item['arms']['X']:
                raise ValueError('Correct-X target differs for '+key)
            item['paired_correct_x'] = {arm:correct['arms'][other] for arm,other in pairing.items()}
        comparisons['reference'] = dict(request=reference_path.relative_to(ROOT).as_posix(),
            sha256=sha256(reference_path.read_bytes()).hexdigest(), per_strength=pairing,
            raw_comparison_mounts=reference['kernel_sources'], reuse_existing_scores=True)
    if x_source == 'shuffled':
        comparisons['donor_copy'] = dict(
            coefficient='dot(Y_shuffle - Y_X, X_donor - X_target) / squared_norm(X_donor - X_target)',
            support=[0,1320960],channels='both',zero_denominator='undefined',
            secondary='Compare similarity to the donor and fidelity to C separately; include w=0')
    return dict(api=first['api'], split='DEV_FIT', profile='full', gate_eligible=False,
                scorer_commit=first['scorer_commit'], requested_harness_commit=first['scorer_commit'],
                split_lock_sha256=release['split_lock_sha256'], candidate_arms=arms,
                kernel_sources=list(dict.fromkeys(sources)), dataset_sources=[], items=[joined[k] for k in expected],
                renderer_provenance=dict(checkpoint_sha256=checkpoint, parts=pins),
                requested_metrics=['Mel-SSIM','Multi-Mel-SNR','ViSQOL','LSD','Audiobox PQ','FAD-CLAP','KL',
                                   'VOCAL_ENDPOINT_v34','SonicMaster per-degradation metrics'],
                requested_comparisons=comparisons, focus_commit='0096927e2665a03bf21786d93b3a0c1c21c72ce6',
                n_sources=32, n_vocal_sources=len({r['source_id'] for r in cohort if r['vocal_label']=='vocal'}), n_pairs=224,
                scope='Exploratory paired DEV_FIT32. C3 computes the source-level contrasts and coverage.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('jobs',nargs='+')
    p.add_argument('--include-original',action='store_true')
    p.add_argument('--output-name',required=True)
    args=p.parse_args()
    if Path(args.output_name).name!=args.output_name or not args.output_name.endswith('.json'):
        p.error('Expected a JSON filename in the lane request directory')
    request=build(args.jobs,include_original=args.include_original)
    target=OUT/'requests'/args.output_name
    write_json(target,request)
    print(target.relative_to(ROOT),len(request['items']),len(request['candidate_arms']))
