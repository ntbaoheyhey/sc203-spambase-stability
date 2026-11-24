"""Count shared vocal-quartet rows in an original private VAL membership table."""
import csv
import hashlib
import io
import json
from collections import Counter
from pathlib import Path


def quartet_coverage(members, published, roster, models, shards, *, mixture_rows=None, require_common=False):
    """Count the sample used by the shared tables when present, or by the legacy finite intersection."""
    separate = ('localisation', 'separator_floor')
    shared = ('common_localisation', 'common_separator_floor')
    analyses = separate + shared

    def selected(row):
        return (row['analysis'] in analyses
                and row['panel'] == 'vocal' and row['weighting'] == 'equal_track_all')

    margins = list(filter(selected, published))
    has_common = require_common or any(row['analysis'] in shared for row in margins)
    cells = {(analysis, model) for analysis in (analyses if has_common else separate) for model in models}
    seen = {cell: set() for cell in cells}
    finite = {cell: set() for cell in cells}
    for row in filter(selected, members):
        cell = row['analysis'], row['separator']
        key = row['row_id']
        if cell not in cells or key not in roster or key in seen[cell]:
            raise ValueError('Unexpected or duplicate quartet membership row')
        registered = roster[key]
        if (row['source_id'] != registered['source_id'] or row['credited_artist'] != registered['credit']
                or row['included'] not in ('True', 'False') or row['finite_paired'] != row['included']):
            raise ValueError('Membership differs from the registered identity or equal-track inclusion')
        seen[cell].add(key)
        if row['included'] == 'True':
            finite[cell].add(key)

    checked = set()
    for row in margins:
        cell = row['analysis'], row['separator']
        if cell not in cells or cell in checked or seen[cell] != roster.keys():
            raise ValueError('Incomplete quartet membership or duplicate coverage cell')
        tracks = {roster[key]['source_id'] for key in finite[cell]}
        if (int(row['eligible_variants']) != len(roster) or int(row['finite_paired_tracks']) != len(tracks)
                or int(row['finite_paired_variants']) != len(finite[cell])):
            raise ValueError('Per-separator membership differs from the original coverage export')
        checked.add(cell)
    if checked != cells:
        raise ValueError('Missing original quartet or floor coverage')

    quartet = [finite['localisation', model] for model in models]
    floors = [finite['separator_floor', model] for model in models]
    if any(not floor <= paired for floor, paired in zip(floors, quartet)):
        raise ValueError('A separator floor requires a finite quartet on the same row')
    common = set.intersection(*quartet)
    any_quartet = set.union(*quartet)
    finite_floor = set.intersection(common, *floors)
    common_floor = finite_floor
    if has_common:
        # The common tables also require the same four waveform hashes across separators.
        shared_sets = [finite[analysis, model] for analysis in shared for model in models]
        common_floor = shared_sets[0]
        if any(row_ids != common_floor for row_ids in shared_sets[1:]):
            raise ValueError('Shared quartet and floor memberships disagree across separators')
        if not common_floor <= finite_floor:
            raise ValueError('A shared quartet row lacks a finite per-separator measurement')
    # Earlier submitted rosters predate the C1-186 fault field in this export.
    labels = {key: r['focus_fault'] for key, r in roster.items() if 'focus_fault' in r}
    if labels and labels.keys() != roster.keys():
        raise ValueError('Incomplete registered FOCUS labels')
    single_focus = {key for key, fault in labels.items() if fault is not None}
    faults = sorted({labels[key] for key in single_focus})
    if mixture_rows is not None and any(key not in roster or roster[key]['source_id'] != source
                                        for key, source in mixture_rows.items()):
        raise ValueError('Mixture support does not match the registered vocal row and track')
    result = []
    for shard in (*shards, 'all'):
        keys = {k for k, r in roster.items() if shard == 'all' or r['shard'] == shard}
        tracks = Counter(roster[k]['source_id'] for k in keys)
        joint = keys & common_floor
        retained = Counter(roster[k]['source_id'] for k in joint)
        whole = sum(retained[s] == count for s, count in tracks.items())
        known = [roster[k] for k in joint if roster[k]['credit']]
        row = dict(shard=shard, eligible_tracks=len(tracks), eligible_variants=len(keys))
        for model, paired in zip(models, quartet):
            row[model + '_quartet_variants'] = len(keys & paired)
        row.update(common_quartet_tracks=len({roster[k]['source_id'] for k in keys & common}),
                   common_quartet_variants=len(keys & common),
                   some_but_not_all_separators=len((keys & any_quartet) - common),
                   common_quartet_floor_tracks=len(retained), common_quartet_floor_variants=len(joint),
                   tracks_all_variants=whole, tracks_some_variants=len(retained) - whole,
                   tracks_no_variants=len(tracks) - len(retained),
                   credit_known_tracks=len({r['source_id'] for r in known}),
                   credit_known_variants=len(known), distinct_credits=len({r['credit'] for r in known}))
        if has_common:
            row['finite_outside_common_variants'] = len(keys & finite_floor) - len(joint)
        if labels:
            eligible_focus = keys & single_focus
            measured_focus = joint & single_focus
            missing_focus = eligible_focus - measured_focus
            missing_by_fault = Counter(labels[k] for k in missing_focus)
            row.update(eligible_focus_single_tracks=len({roster[k]['source_id'] for k in eligible_focus}),
                       eligible_focus_single_variants=len(eligible_focus),
                       common_focus_single_tracks=len({roster[k]['source_id'] for k in measured_focus}),
                       common_focus_single_variants=len(measured_focus),
                       missing_focus_single_variants=len(missing_focus))
            for fault in faults:
                row[f'eligible_{fault}_tracks'] = len({roster[k]['source_id'] for k in eligible_focus if labels[k] == fault})
                row[f'common_{fault}_tracks'] = len({roster[k]['source_id'] for k in measured_focus if labels[k] == fault})
                row[f'missing_{fault}_variants'] = missing_by_fault[fault]
        if mixture_rows is not None:
            measured = keys & mixture_rows.keys()
            matched = joint & measured
            credited = [roster[key] for key in matched if roster[key]['credit']]
            row.update(mix_17_tracks=len({roster[key]['source_id'] for key in measured}),
                       mix_17_variants=len(measured),
                       quartet_floor_mix_17_tracks=len({roster[key]['source_id'] for key in matched}),
                       quartet_floor_mix_17_variants=len(matched),
                       quartet_floor_missing_mix_17=len(joint - matched),
                       matched_credit_tracks=len({r['source_id'] for r in credited}),
                       matched_credit_variants=len(credited), matched_credits=len({r['credit'] for r in credited}))
        result.append(row)
    return result


def main(spec, out):
    cwd = Path.cwd()
    root = cwd.parent / 'input'
    if cwd.parent != Path(cwd.anchor) / 'kaggle' or cwd.name != 'working' or not root.is_dir():
        raise RuntimeError('Read assessment membership on private Kaggle')
    parent = spec['source_table']
    slug = parent['ref'].split('/')[1]
    paths = [p for p in root.rglob('val_tables/status.json') if slug in p.parts]
    if len(paths) != 1:
        raise ValueError('Expected one original private table')
    folder = paths[0].parent
    raw = paths[0].read_bytes()
    coverage = (folder / 'coverage.csv').read_bytes()
    if (hashlib.sha256(raw).hexdigest() != parent['status_sha256']
            or hashlib.sha256(coverage).hexdigest() != parent['coverage_sha256']):
        raise ValueError('The mounted source table differs from the collected version')
    original = json.loads(raw)
    if original['ref'] != parent['ref'] or original['status'] != 'COMPLETE':
        raise ValueError('Unexpected source table identity or state')
    membership = (folder / 'membership.csv').read_bytes()
    rows = quartet_coverage(csv.DictReader(io.StringIO(membership.decode())),
                            csv.DictReader(io.StringIO(coverage.decode())),
                            spec['roster'], spec['models'], spec['shards'], mixture_rows=spec.get('mixture_rows'),
                            require_common=original.get('common_quartet', False))
    out.mkdir(parents=True, exist_ok=True)
    with (out / 'coverage.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    status = {k: original[k] for k in ('role', 'execution_manifest_sha256', 'analysis_manifest_sha256',
                                         'credit_sha256')}
    status.update(status='COMPLETE', ref=spec['ref'], source_table=parent,
                  membership_sha256=hashlib.sha256(membership).hexdigest(), numeric_values_released=False,
                  summary_rows={'coverage': len(rows)})
    if 'mixture_snapshot' in spec:
        status['mixture_snapshot'] = spec['mixture_snapshot']
    (out / 'status.json').write_text(json.dumps(status, indent=2) + '\n')
