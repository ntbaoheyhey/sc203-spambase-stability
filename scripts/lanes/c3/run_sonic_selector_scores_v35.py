"""Measure C2's final selector mixtures on the original, registered C3 reference rows."""
import argparse
import csv
import hashlib
import json
import math
import re
from pathlib import Path

from build_scoring_batch_v34 import ASSETS, WHEELS
from guard_c3 import guard, lease_record
from kaggle_v34 import collect, program, submit
from run_ext_assess_v35 import locator, mixture_runtime_files
from run_sonic_eval_v35 import PIN
from run_sonic_selector_v35 import DESIGN, OUT, PIPELINE_SHA, ROSTER, ROSTER_SHA, read_result
from sonic_val_population_v35 import git

WORKER = Path('src/lanes/c3/sonic_selector_scores_v35.py')


def verify_complete_selection(folder):
    """Check scalar coverage and, when complete, the nine published selector means."""
    result = json.loads((folder / 'result.json').read_bytes())
    if result['status'] not in ('PARTIAL', 'COMPLETE'):
        return
    roster_bytes = ROSTER.read_bytes()
    pipeline_bytes = git('show', PIN + ':docs/v35/sonic_val/pipeline.json')
    if (result['roster_sha256'] != ROSTER_SHA or hashlib.sha256(roster_bytes).hexdigest() != ROSTER_SHA
            or result['pipeline_sha256'] != PIPELINE_SHA or hashlib.sha256(pipeline_bytes).hexdigest() != PIPELINE_SHA):
        raise ValueError('Selector export differs from its registered roster or pipeline')
    rule = json.loads(pipeline_bytes)['selection']
    arms = rule['input_separator_arm_ids']
    sources = {r['row_id']: r['source_id'] for r in json.loads(roster_bytes)['rows']}
    tracks = set(sources.values())
    expected = {(row_id, model) for row_id in sources for model in arms}
    metrics = ('pq', 'visqol', 'mel_ssim')
    seen = set()
    values = {(model, metric): [] for model in arms for metric in metrics}
    with (folder / 'measurements.csv').open(newline='') as stream:
        for row in csv.DictReader(stream):
            key = (row['row_id'], row['model'])
            if (key not in expected or key in seen or row['source_id'] != sources[key[0]]
                    or row['arm'] != arms[key[1]]):
                raise ValueError('Unknown, swapped or repeated selector output')
            seen.add(key)
            for metric in metrics:
                if result['status'] == 'PARTIAL' and row[metric] == '':
                    continue
                value = float(row[metric])
                if not math.isfinite(value):
                    raise ValueError('Nonfinite value in selector measurements')
                values[key[1], metric].append(value)
    total = len(expected) * len(metrics)
    if (seen != expected or len(tracks) != rule['n_tracks'] or len(sources) != rule['n_rows']
            or result['expected_measurements'] != total):
        raise ValueError('Selector measurements differ from the registered cohort')
    if result['status'] == 'PARTIAL':
        finite = sum(map(len, values.values()))
        counts = ', '.join(f'{metric} {sum(len(values[m, metric]) for m in arms)}/{len(expected)}'
                           for metric in metrics)
        print(f'Selector worker PARTIAL. measurements.csv contains {finite}/{total} finite values '
              f'({counts}). result.json reports {result["completed_measurements"]}/{total}.', flush=True)
        return
    if (sorted(result['paired_row_ids']) != sorted(sources)
            or sorted(result['complete_track_ids']) != sorted(tracks)
            or result['completed_measurements'] != total):
        raise ValueError('Incomplete registered cohort in completed selector export')

    # Every registered track contributes seven variants, so their pooled mean is the equal-track mean.
    means = {key: math.fsum(group) / len(group) for key, group in values.items()}
    checked = set()
    with (folder / 'paired.csv').open(newline='') as stream:
        for row in csv.DictReader(stream):
            key = (row['model'], row['endpoint'])
            if (key not in means or key in checked or int(row['n_tracks']) != len(tracks)
                    or int(row['n_rows']) != len(sources)
                    or not math.isclose(float(row['estimate']), means[key], rel_tol=0, abs_tol=2e-12)):
                raise ValueError('Published selector mean differs from the complete paired measurements')
            checked.add(key)
    if checked != means.keys():
        raise ValueError('Missing published selector mean')
    eligible = list(arms)
    stages = []
    for metric, step in zip(metrics, rule['rank_final_mix_in_sequence']):
        best = max(means[model, metric] for model in eligible)
        eligible = [model for model in eligible if best - means[model, metric] <= step['tolerance'] + 1e-12]
        stages.append(eligible)
    if result['quality_survivors'] != stages:
        raise ValueError('Published selector eligibility differs from the registered metric order')
    print(f'Verified {len(tracks)} tracks, {len(sources)} variants, {len(seen)} mixtures, '
          f'{result["completed_measurements"]} finite selector measurements and {len(checked)} means.', flush=True)


def restored_audio(row, render_ref, owners):
    loc = locator(row['audio'])
    producer, slug = loc['ref'].split('/')
    if re.fullmatch(r'sc203-c2-v35-selector-val24-timing-r[1-9][0-9]*',slug):
        raise ValueError('A separate timing replicate cannot supply selector quality scores')
    if (producer not in owners or not slug.startswith('sc203-c2-v35-selector-') or loc['version'] != 1
            or not re.fullmatch(r'[0-9a-f]{64}',loc.get('sha256',''))):
        raise ValueError('Expected a checksummed private C2 selector waveform')
    key, model = row.get('row_id'), row.get('separator')
    if not key or not model or loc['path'] != f'selector/items/{key}/{model}/mix.wav':
        raise ValueError('Restored waveform path differs from its selector row and separator')
    if ((not row.get('reused') and loc['ref'] != render_ref)
            or row.get('measurement_ref') not in (None,loc['ref'])
            or row.get('measurement_version') not in (None,loc['version'])):
        raise ValueError('Restored waveform differs from its producing attempt')
    return loc


def specification(args):
    raw = args.render_manifest.read_bytes()
    m = json.loads(raw)
    if m.get('selector_purpose') not in (None,'quality'):
        raise ValueError('Selector quality scoring needs the original quality render')
    source = ROSTER.read_bytes()
    if hashlib.sha256(source).hexdigest() != ROSTER_SHA:
        raise ValueError('Selector score request differs from the frozen roster')
    pipeline_bytes = git('show', PIN + ':docs/v35/sonic_val/pipeline.json')
    if hashlib.sha256(pipeline_bytes).hexdigest() != PIPELINE_SHA:
        raise ValueError('Wrong selector pipeline')
    pipeline = json.loads(pipeline_bytes)
    sources = json.loads(source)['rows']
    stage, _ = read_result(args.stage, ROSTER_SHA, 'sc203-c3-v34-val-selector-stage24-')
    shared, shared_sha = read_result(args.shared, ROSTER_SHA, 'sc203-c3-v34-val-selector-pr5-24-')
    native = {r['row_id']:r for r in stage['rows']}
    pr5 = {r['row_id']:r for r in shared['rows']}
    if shared['stage_ref'] != stage['ref'] or shared['stage_sha256'] != hashlib.sha256(args.stage.read_bytes()).hexdigest():
        raise ValueError('The chosen C reference belongs to a different staged input')
    model_arms = pipeline['selection']['input_separator_arm_ids']
    weights = pipeline['separator_set']['weight_sha256']
    expected = {r['row_id']: r for r in sources}
    origin = m['input_manifest']
    owner, slug = args.render_ref.split('/')
    owners = set(lease_record()['leases']['C2'])
    if (owner not in owners or not slug.startswith('sc203-c2-v35-selector-')
            or m.get('selection_release') != 'C1-170' or m['status'] not in ('PARTIAL','FINAL')
            or m['role'] != 'VAL_SELECTOR' or m['design_commit'] != DESIGN or m['pipeline_sha256'] != PIPELINE_SHA
            or m['roster_sha256'] != ROSTER_SHA or m['checkpoint_sha256'] != pipeline['primary_method']['checkpoint_sha256']
            or m['freeze'] != pipeline['primary_method']['freeze'] or m['w'] != .5 or m['weights'] != weights
            or m['scoring_support'] != [0,1320960] or m['native_frames'] != 1323000 or m['sample_rate'] != 44100
            or (origin['ref'],origin['version'],origin['path']) != (shared['ref'],1,'selector_pr5/manifest.json')
            or origin.get('sha256', shared_sha) != shared_sha):
        raise ValueError('Expected a C1-170 render of the registered selector input with the frozen systems')
    by_key = {(r['row_id'], r['arm']): r for r in m['rows']}
    if len(by_key) != len(m['rows']) or any(k not in expected or a not in model_arms.values() for k,a in by_key):
        raise ValueError('Duplicate or unknown selector output')
    records = []
    refs = {args.render_ref, ASSETS, stage['ref']}
    for source_row in sources:
        key = source_row['row_id']
        for model, arm in model_arms.items():
            entry = dict(row_id=key, source_id=source_row['source_id'], arm=arm, model=model, audio=None, clean=None)
            r = by_key.get((key,arm))
            if r is None or r['status'] != 'READY':
                entry['reason'] = r['reason'] if r is not None else 'MISSING_ARM'
            else:
                if (pr5[key]['status'] != 'READY' or native[key]['status'] != 'READY' or r['separator'] != model
                        or r['source_id'] != source_row['source_id'] or r['prompt'] != source_row['prompt']
                        or r['types'] != source_row['types'] or r['w'] != .5 or r['weight_sha256'] != weights[model]
                        or r['x_sha256'] != pr5[key]['x']['sha256'] or r['latent_sha256'] != pr5[key]['latent']['sha256']
                        or pr5[key]['x']['sha256'] != native[key]['x']['sha256']):
                    raise ValueError('C2 source, conditioning or weights differ for ' + key)
                loc = restored_audio(r,args.render_ref,owners)
                entry.update(reason='', audio=loc, clean=native[key]['c'])
                refs.add(loc['ref'])
            records.append(entry)
    if not any(r['audio'] for r in records):
        raise ValueError('No selector waveforms are ready')
    files = mixture_runtime_files()
    recipe = hashlib.sha256(json.dumps([PIPELINE_SHA, files, WORKER.read_text()],sort_keys=True).encode()).hexdigest()
    for ref in args.resume:
        producer, name = ref.split('/')
        guard(producer, ref)
        if not name.startswith('sc203-c3-v34-val-selector-scores-'):
            raise ValueError('Unexpected selector score checkpoint')
        refs.add(ref)
    return dict(account=args.owner, recipe=recipe, rows=records, files=files, resume=args.resume,
                models=model_arms, render_ref=args.render_ref, manifest_sha=hashlib.sha256(raw).hexdigest(),
                roster_sha=ROSTER_SHA, pipeline_sha=PIPELINE_SHA, pr5=shared['ref'], seconds=args.seconds-300), sorted(refs)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=('submit','collect'))
    p.add_argument('owner')
    p.add_argument('name')
    for option in ('stage','shared','render-manifest'):
        p.add_argument('--'+option, type=Path)
    p.add_argument('--render-ref')
    p.add_argument('--resume', action='append', default=[])
    p.add_argument('--seconds', type=int, default=21600)
    args=p.parse_args()
    if args.action == 'collect':
        target = OUT / args.name
        _, fetched = collect(args.owner,args.name,{'result.json','measurements.csv','paired.csv','timing.csv'},
                             'selector_scores',target,include_failed=True,optional_on_failure={'paired.csv','timing.csv'})
        if 'result.json' in fetched:
            verify_complete_selection(target)
    else:
        if not all([args.stage,args.shared,args.render_manifest,args.render_ref]) or args.seconds <= 300:
            p.error('submit requires all three original manifests, the C2 ref and an adequate time budget')
        spec,kernels = specification(args)
        submit(args.owner,args.name,program(WORKER,spec,'selector_scores'),kernels=kernels,datasets=[WHEELS],timeout=args.seconds)
