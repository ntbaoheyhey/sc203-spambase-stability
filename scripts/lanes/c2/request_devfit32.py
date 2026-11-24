"""Join completed E3 waveforms into one full-profile DEV_FIT32 scoring request."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from dispatch_io_c2 import read_json, write_json
from package_v34 import BASE_RENDER, C3_PIN, JOBS, OUT, ROOT, ROUND2_VARIANTS, WAVES, cohort_release


# C2-141 froze round one. C2-142 registered the sole new candidate before scoring.
FROZEN_E3_CHECKPOINT = '6794d3ffc3a7765340c016d1f430ad41f3dbba1ca36f8f125d6003c90b439563'
PROMPT_VOCAL_CHECKPOINT = '5868c197dcaa03fd22cc468c1d989237ba7086f64ec90c07e157123270b701db'
# C2-150 released all three completed TRAIN checkpoints at 25b087b840.
ROUND2_CHECKPOINTS = {
    'prompt-vocal': PROMPT_VOCAL_CHECKPOINT,
    'no-prompt': '51bcbdcc9b7adb2472adcf6f86ebca40d427cfce5bc87423898e77bef470db0e',
    'no-vocal': '738b5e3d9b332129109c76981aca4310a52f1441d458ab862e05bd61ae46b2e1',
}
C1_V35_PLAN = '97e0f0f5fa4bf9607c1dc6bce6d465d942d2f4d2'


def round2_comparisons(arms):
    """Name the matched ablations for the five-strength render of a round-two checkpoint."""
    families = {variant: f'IAD_P{prompt.upper()}_V{vocal.upper()}_SONIC'
                for variant, (prompt, vocal) in ROUND2_VARIANTS.items()}
    if not any(arm.startswith('IAD_P') for arm in arms):
        return None
    suffixes = ('0000', '0250', '0500', '0750', '1000')
    grids = {variant: [f'{family}_w{w}' for w in suffixes] for variant, family in families.items()}
    matches = [variant for variant, grid in grids.items() if len(arms) == len(grid) and set(arms) == set(grid)]
    if len(matches) != 1:
        raise ValueError('Expected one complete round-two prompt/vocal strength grid')
    return dict(variant=matches[0], target_grid=grids['prompt-vocal'],
                controls={'H-C1': grids['no-prompt'], 'H-C2': grids['no-vocal']},
                comparisons=['equal strength', 'matched whole-mix Audiobox PQ'],
                pairing='Use identical sources, eligible variants, source weights and draws for the three grids.',
                matched_control='Use all PQ roots and the best control fidelity per endpoint. Report missing support.',
                single_xband='Keep original within-source denominators for the 9 single-xband and 131 other FOCUS '
                             'variants. Report paired PQ, ViSQOL and xband cosine error.',
                stats_plan=dict(path='docs/v33/STATS_PLAN.md', commit=C1_V35_PLAN))


def matched_iad_s_request(paired_arms):
    """Use correct-X operating points as targets and the ordered IAD-S grid as the comparator."""
    by_strength = {arm.rsplit('_w', 1)[1]: arm for arm in paired_arms}
    grid = ['0000', '0250', '0500', '0750', '1000']
    if set(by_strength) != set(grid) or len(paired_arms) != len(grid):
        raise ValueError('The matched-PQ contrast requires all five IAD-S strengths')
    control = [by_strength[w] for w in grid]
    return dict(
        quality_metric='Audiobox PQ',
        target_arms=[paired_arms[arm] for arm in control],
        comparator_grid=control,
        contrast='Correct-X E3 minus IAD-S at the PQ of each measured correct-X operating point',
        fidelity_metrics=['Mel-SSIM', 'Multi-Mel-SNR'],
        panels=['DEV_FIT32', 'locked FOCUS/vocal union'],
        aggregation='Average eligible variants within source, then weight sources equally on the same panel.',
        interpolation='Use adjacent IAD-S strengths in the listed order. At multiple crossings or a flat '
                      'segment at the target PQ, take the highest supported fidelity for each metric.',
        uncertainty='Recompute both systems, target PQ and the interpolated control in each shared '
                    'source-bootstrap draw. Report paired pointwise CI95, n sources and n pairs.',
        missing_support='Do not extrapolate. Report missing intersections for both the point estimate '
                        'and the draws. Distinguish a CI on supported draws from an unconditional CI.',
    )


def build(jobs, *, include_original, correct_x_request='v34_e3_iad_devfit32_full.json'):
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
    round2 = round2_comparisons(arms)
    checkpoint = first['renderer_provenance']['checkpoint_sha256']
    if round2 and checkpoint != ROUND2_CHECKPOINTS[round2['variant']]:
        raise ValueError('C2-142/C2-150 checkpoint differs for ' + round2['variant'])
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
            if round2:
                for arm in arms:
                    item['arms'][arm]['kernel_ref'] = renderer
            condition = item.get('conditioning', {})
            if condition.get('x_source') == 's_reencode' and (
                    condition.get('row_id') != key or condition.get('source_id') != canonical['source_id']):
                raise ValueError('IAD-S must use the reconstruction of its own target: ' + key)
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
    conditions = {item.get('conditioning', {}).get('x_source', 'x') for item in joined.values()}
    if len(conditions) != 1 or not conditions <= {'x', 's_reencode', 'shuffled'}:
        raise ValueError('A scoring request must use one conditioning source across all shards')
    x_source = conditions.pop()
    comparisons = dict(unit='source', intervals='paired source bootstrap, retain support failures',
                       fidelity=['Mel-SSIM','Multi-Mel-SNR','ViSQOL','LSD'], quality=['Audiobox PQ','FAD-CLAP','KL'],
                       panels=['all 32','locked FOCUS','17 upstream vocal sources','every degradation type'])
    if round2 and x_source != 'x':
        raise ValueError('The round-two ablations use the correct degraded input')
    if x_source == 'x':
        comparisons['baselines'] = ['S','X','Cv_FLOAT','DFT0_SONIC','M1','BLEND at matched PQ']
    if round2:
        comparisons['round2_ablation'] = round2
        if round2['variant'] == 'prompt-vocal':
            comparisons['operating_point'] = dict(
                decision='C2-141', panel='FOCUS_union', target_arms=round2['target_grid'][1:],
                frozen_reference='IAD_SONIC_w0250', frozen_reference_checkpoint_sha256=FROZEN_E3_CHECKPOINT,
                fixed_control='DFT0_SONIC', fixed_control_w=1,
                guard_plan=dict(path='docs/v33/G1_RULE.md', commit=C1_V35_PLAN),
                matched_control='Blend X/S on the frozen 16-node grid at the target Audiobox PQ',
                fidelity=['Mel-SSIM', 'Multi-Mel-SNR'], draws=10000, seed=20261120,
                joint_wins='On each shared source draw, count one win only if each fidelity exceeds '
                           'both DFT0 and the best blend for that fidelity over all PQ crossings. '
                           'A missing crossing counts as zero wins and stays in the denominator.',
                report='For each eligible strength return the mean target and S PQ, all mean-curve roots, '
                       'paired fidelity gaps, supported and missing draw counts, joint wins out of 10000, '
                       'conditional intervals, and the guard estimates for development selection. Compare PQ '
                       'to DFT0 and ViSQOL, paired-variant FAD-CLAP and raw KL to S. Measure each FOCUS '
                       'attribute against S on its locked single-degradation subset.')
    if x_source != 'x' or round2:
        if Path(correct_x_request).name != correct_x_request or not correct_x_request.endswith('.json'):
            raise ValueError('Expected a released correct-X request name')
        reference_path = OUT/'requests'/correct_x_request
        reference = read_json(reference_path)
        if round2 and reference.get('renderer_provenance', {}).get('checkpoint_sha256') != FROZEN_E3_CHECKPOINT:
            raise ValueError('Round-two reference checkpoint differs from the E3 freeze in C2-141')
        if any(row.get('conditioning', {}).get('x_source', 'x') != 'x' for row in reference['items']):
            raise ValueError('The comparison must use a correct-X reference')
        correct_items = {row['row_id']:row for row in reference['items']}
        correct_arms = {arm.rsplit('_w',1)[1]:arm for arm in reference['candidate_arms']}
        if round2 and any(correct_arms.get(w) != 'IAD_SONIC_w'+w for w in ('0000','0250','0500','0750','1000')):
            raise ValueError('Round-two scoring must pair with the original correct-X E3 grid')
        pairing = {arm:correct_arms[arm.rsplit('_w',1)[1]] for arm in arms}
        if set(correct_items) != set(joined) or reference['split_lock_sha256'] != release['split_lock_sha256']:
            raise ValueError('Correct-X request differs from the control cohort')
        if x_source == 'shuffled' and reference['renderer_provenance']['checkpoint_sha256'] != checkpoint:
            raise ValueError('Shuffled and correct-X rendering must use the same weights')
        for key,item in joined.items():
            correct = correct_items[key]
            if correct['arms']['C'] != item['arms']['C'] or correct['arms']['X'] != item['arms']['X']:
                raise ValueError('Correct-X target differs for '+key)
            paired_pins = {arm:correct['arms'][other] for arm,other in pairing.items()}
            if round2:
                for role in ('C', 'X'):
                    item['arms'][role]['kernel_ref'] = WAVES
                # The C3 vocal consumer also enrolls every paired reference. Reuse only equal PCM.
                paired_pins = {arm: pin for arm, pin in paired_pins.items() if pin.get('pcm_float32_sha256')
                               and item['arms'][arm].get('pcm_float32_sha256') == pin['pcm_float32_sha256']}
            item['paired_correct_x'] = paired_pins
        comparisons['reference'] = dict(request=reference_path.relative_to(ROOT).as_posix(),
            sha256=sha256(reference_path.read_bytes()).hexdigest(), per_strength=pairing,
            raw_comparison_mounts=reference['kernel_sources'], reuse_existing_scores=True)
        if x_source == 's_reencode':
            comparisons['matched_pq'] = matched_iad_s_request(pairing)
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
    p.add_argument('--correct-x-request',default='v34_e3_iad_devfit32_full.json')
    p.add_argument('--output-name',required=True)
    args=p.parse_args()
    if Path(args.output_name).name!=args.output_name or not args.output_name.endswith('.json'):
        p.error('Expected a JSON filename in the lane request directory')
    request=build(args.jobs,include_original=args.include_original,correct_x_request=args.correct_x_request)
    target=OUT/'requests'/args.output_name
    write_json(target,request)
    print(target.relative_to(ROOT),len(request['items']),len(request['candidate_arms']))
