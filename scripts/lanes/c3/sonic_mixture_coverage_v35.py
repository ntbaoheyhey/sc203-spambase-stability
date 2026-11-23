"""Rebuild the C1-208 mixture coverage table using only producer metadata and score status."""

import csv
import hashlib
import io
import json
import re
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

from guard_c3 import guard, lease_record
from run_ext_assess_v35 import GRID, H
from run_sonic_eval_v35 import EVALUATION_SHA, OUT, PIN, named_shards, stage_spec
from run_sonic_native_scores_v35 import METRICS
from run_sonic_val_analysis_v35 import analysis_registration, registered_credits
from run_sonic_val_method_v35 import PIPELINE_SHA, ROLE, SUPPORT, add_blend, add_hc1, released_rows
from sonic_val_population_v35 import git


GROUPS = ('e001', 'e002-e004', 'e005-e008', 'e009-e012')
BASELINE = {'S', 'X', *(f'BLEND_{level:03d}' for level in GRID if 0 < level < 100)}
MIXTURE_ARMS = BASELINE | {H}
REQUIRED_METRICS = frozenset(METRICS)
HC1_RELEASE = '26061b923c73785596782f9df8ff707a0f0d88e0'
C4_JOBS = Path('../lane-c4-baselines/outputs/lanes/c4/jobs')


def bound_json(path, digest):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f'Release digest differs for {path}')
    return json.loads(raw)


def released_group(root, group, descriptor, leases, freeze, *, c4_jobs=C4_JOBS):
    stage_ref, shared_ref = descriptor['stage'], descriptor['shared']
    hashes = descriptor['metadata_sha256']
    stage_name = stage_ref.split('/')[1]
    stage = bound_json(root / stage_name / 'manifest.json', hashes[stage_ref])
    pr5 = bound_json(root / shared_ref.split('/')[1] / 'manifest.json', hashes[shared_ref])
    if stage['ref'] != stage_ref or pr5['ref'] != shared_ref:
        raise ValueError(f'Incorrect stage or PR5 identity for {group}')
    registered = stage_spec(named_shards(stage_name))['rows']
    rows, missing = released_rows(registered, stage, pr5, hashes[stage_ref], 'mix', True, leases['C3'])

    job = f'c2-v35-val-hc1-{group}-r1'
    producer = f'doanemily/sc203-{job}'
    folder = f'{HC1_RELEASE}:outputs/lanes/c2/jobs/{job}/collected/hc1_val/'
    compact = git('show', folder + 'manifest.json')

    def arm_report():
        if group == 'e001':
            # C1-192 archived the technical fields of the separately issued E001 report.
            report = json.loads((root / 'c1-192-e001-hc1-format/htdemucs.technical.json').read_bytes())
            identity = report['compact_manifest']
            if identity['ref'] != producer or identity['sha256'] != hashlib.sha256(compact).hexdigest():
                raise ValueError('E001 report is bound to a different compact manifest')
            return report
        return json.loads(git('show', folder + 'arms/htdemucs.json'))

    upstream = dict(ref=shared_ref, version=1, path='val_eval_pr5/manifest.json', sha256=hashes[shared_ref])
    inputs = add_hc1(rows, json.loads(compact), producer, upstream, freeze, leases['C2'], missing,
                     read_arm=arm_report)
    for ref in descriptor['blends']:
        owner, slug = ref.split('/')
        if owner not in leases['C4'] or not slug.startswith('sc203-c4-v35-val-blend-'):
            raise ValueError(f'Unexpected producer in {ref}')
        path = c4_jobs / slug.removeprefix('sc203-') / 'collected/c4-val-blend/manifest.json'
        manifest = bound_json(path, hashes[ref])
        if manifest['kernel_ref'] != ref:
            raise ValueError(f'Incorrect blend manifest for {ref}')
        inputs.update(add_blend(rows, manifest, freeze, leases['C4'], missing))
    return {r['row_id'] for r in registered}, rows, inputs


def measured_slots(root, group, descriptor, rows):
    ready = defaultdict(set)
    stage_sha = descriptor['metadata_sha256'][descriptor['stage']]
    shared_sha = descriptor['metadata_sha256'][descriptor['shared']]
    cache_ref = descriptor['cache']
    cache = root / cache_ref.split('/')[1]
    status = bound_json(cache / 'status.json', descriptor['metadata_sha256'][cache_ref])
    if (status['numeric_values_released'] is not False or status['release'] != 'C1-174'
            or status['population']['stage_ref'] != descriptor['stage']
            or status['population']['stage_sha256'] != stage_sha or status['scoring_support'] != SUPPORT):
        raise ValueError('Unexpected native X cache')
    with (cache / 'coverage.csv').open(newline='') as stream:
        for r in csv.DictReader(stream):
            key = r['row_id']
            native = rows.get(key)
            if native is None:
                # X can have a cache before its paired PR5 input exists.
                continue
            if (r['source_id'] != native['source_id'] or r['arm'] != 'X'
                    or r['x_sha256'] != native['x']['sha256'] or r['c_sha256'] != native['c']['sha256']):
                raise ValueError(f'Unpaired native X coverage for {key}')
            ready[key, 'X'].update(m for m in METRICS if r[m + '_status'] == 'READY')

    for path in sorted(root.glob(f'sc203-c3-v34-val-assess-mix-{group}-*/coverage.csv')):
        status = json.loads(path.with_name('status.json').read_bytes())
        scope = status['population']
        # Early E001 batches bind the stage through the digest of their PR5 manifest.
        if (status['numeric_values_released'] is not False or status['kind'] != 'mix'
                or scope['release'] != 'C1-183' or scope['role'] != ROLE or scope['scoring_support'] != SUPPORT
                or scope['roster_sha256'] != EVALUATION_SHA or scope['pipeline_sha256'] != PIPELINE_SHA
                or scope['stage_ref'] != descriptor['stage'] or scope['shared_ref'] != descriptor['shared']
                or scope.get('stage_sha256', stage_sha) != stage_sha or scope['shared_sha256'] != shared_sha):
            raise ValueError(f'Incorrect coverage population in {path}')
        with path.open(newline='') as stream:
            for r in csv.DictReader(stream):
                if r['status'] != 'READY':
                    continue
                key, arm, metric = r['row_id'], r['arm'], r['metric']
                native = rows.get(key)
                if native is None:
                    continue
                waveform = native['arms'].get(arm)
                if (arm not in MIXTURE_ARMS or metric not in METRICS
                        or r['source_id'] != native['source_id'] or native['c']['sha256'] != r['clean_sha256']):
                    raise ValueError(f'Unpaired {arm}/{metric} coverage for {key}')
                if waveform is None:
                    # The chosen release snapshot may precede a later interior checkpoint.
                    continue
                if waveform['sha256'] != r['audio_sha256']:
                    raise ValueError(f'Unpaired {arm}/{metric} coverage for {key}')
                ready[key, arm].add(metric)
    return ready


def group_membership(eligible, inputs, measured):
    baseline_inputs = {k for k in eligible if all((k, arm) in inputs for arm in BASELINE)}
    all_inputs = {k for k in baseline_inputs if (k, H) in inputs}
    complete = {slot for slot, metrics in measured.items() if REQUIRED_METRICS <= metrics}
    baseline_measured = {k for k in baseline_inputs if all((k, arm) in complete for arm in BASELINE)}
    all_measured = {k for k in baseline_measured & all_inputs if (k, H) in complete}
    return dict(eligible=eligible, input_17=all_inputs, mix_ready_16_blend=baseline_measured,
                mix_ready_17=all_measured)


def panel_counts(group, membership, roster, credits):
    for panel in ('focus_union', 'vocal'):
        result = dict(pr5_shards=group, panel=panel)
        input_credits = []
        for label, keys in membership.items():
            selected = {k for k in keys if panel == 'focus_union' or roster[k]['vocal_label'] == 'vocal'}
            tracks = {roster[k]['source_id'] for k in selected}
            result[label + '_tracks'] = len(tracks)
            result[label + '_variants'] = len(selected)
            if label == 'input_17':
                input_credits = [credits[s]['credited_artist'] for s in tracks]
        result['input_17_unknown_credit_tracks'] = input_credits.count('')
        result['input_17_distinct_credits'] = len(set(input_credits) - {''})
        yield result


def coverage_with_vocal_rows(root, c4_jobs):
    leases = lease_record()['leases']
    freeze = json.loads(git('show', PIN + ':docs/v35/sonic_val/pipeline.json'))
    original, allowed = analysis_registration()
    eligible = set(allowed)
    roster = {r['row_id']: r for r in original if r['row_id'] in eligible and r['focus_union']}
    credits = registered_credits()
    totals = defaultdict(set)
    table = []
    for group in GROUPS:
        descriptor = json.loads((root / (group + '-native-aliases.json')).read_bytes())
        registered, rows, inputs = released_group(root, group, descriptor, leases, freeze, c4_jobs=c4_jobs)
        measured = measured_slots(root, group, descriptor, rows)
        membership = group_membership(registered & roster.keys(), inputs, measured)
        if totals['eligible'] & membership['eligible']:
            raise ValueError('Duplicate eligible row across PR5 groups')
        for label, keys in membership.items():
            totals[label].update(keys)
        table.extend(panel_counts(group, membership, roster, credits))
    if totals['eligible'] != roster.keys():
        raise ValueError('Missing registered FOCUS/vocal rows across PR5 groups')
    table.extend(panel_counts('e001-e012', totals, roster, credits))
    ready = {k: roster[k]['source_id'] for k in sorted(totals['mix_ready_17'])
             if roster[k]['vocal_label'] == 'vocal'}
    return table, ready


def coverage(root=OUT):
    return coverage_with_vocal_rows(root, C4_JOBS)[0]


def frozen_vocal_mixture_support(c3_pin, c4_pin):
    """Rebuild technical availability from the exact two releases named by the coordinator."""
    if not all(re.fullmatch(r'[0-9a-f]{40}', pin) for pin in (c3_pin, c4_pin)):
        raise ValueError('Use full C3 and C4 commit IDs for a mixture snapshot')
    files = git('ls-tree', '-r', '--name-only', c3_pin, '--', str(OUT)).decode().splitlines()
    selected = {Path('c1-192-e001-hc1-format/htdemucs.technical.json')}
    blends = set()
    for group in GROUPS:
        descriptor = Path(group + '-native-aliases.json')
        batch = json.loads(git('show', f'{c3_pin}:{OUT / descriptor}'))
        selected.add(descriptor)
        for role, name in [('cache', 'status.json'), ('cache', 'coverage.csv'),
                           ('stage', 'manifest.json'), ('shared', 'manifest.json')]:
            selected.add(Path(batch[role].split('/')[1]) / name)
        blends.update(batch['blends'])
        for file in map(Path, files):
            if file.name == 'coverage.csv' and file.parent.name.startswith(f'sc203-c3-v34-val-assess-mix-{group}-'):
                relative = file.relative_to(OUT)
                selected.update((relative, relative.with_name('status.json')))
    with TemporaryDirectory() as folder:
        root = Path(folder) / 'c3'
        jobs = Path(folder) / 'c4'
        for relative in sorted(selected):
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(git('show', f'{c3_pin}:{OUT / relative}'))
        for ref in sorted(blends):
            slug = ref.split('/')[1].removeprefix('sc203-')
            relative = Path(slug) / 'collected/c4-val-blend/manifest.json'
            path = jobs / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(git('show', f'{c4_pin}:outputs/lanes/c4/jobs/{relative}'))
        table, ready = coverage_with_vocal_rows(root, jobs)
    published = git('show', f'{c3_pin}:{OUT}/mixture_technical_coverage.csv')
    output = io.StringIO(newline='')
    writer = csv.DictWriter(output, fieldnames=table[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(table)
    if output.getvalue().encode() != published:
        raise ValueError('The original per-row inputs do not reproduce the published mixture coverage')
    return ready, dict(c3_pin=c3_pin, c4_pin=c4_pin, coverage_sha256=hashlib.sha256(published).hexdigest(),
                       finite_vocal_tracks=len(set(ready.values())), finite_vocal_variants=len(ready))


if __name__ == '__main__':
    guard()
    results = coverage()
    with TemporaryDirectory(dir=OUT) as staging:
        path = Path(staging) / 'mixture_technical_coverage.csv'
        with path.open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=results[0], lineterminator='\n')
            writer.writeheader()
            writer.writerows(results)
        path.replace(OUT / path.name)
