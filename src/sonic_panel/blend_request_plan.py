"""Prospective disjoint ownership of unchanged blend metric requests.

This module performs no audio I/O, rendering, scoring or statistical analysis.
Its caller must first verify original seals and the new render receipts on Kaggle.
"""
import hashlib
import json
import re
from collections import Counter


CONTRACT = 'SC203_V23_DISJOINT_BLEND_REQUEST_OWNERSHIP_V1'
SHA = re.compile(r'[0-9a-f]{64}')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def hash_value(value):
    require(isinstance(value, str) and SHA.fullmatch(value), 'Invalid SHA256')
    return value


def requests_for(audio, clean, attributes, runtime, visqol):
    """Preserve the original cheap/PQ/ViSQOL request format byte for byte."""
    for value in (audio, clean, runtime):
        hash_value(value)
    require(isinstance(attributes, list) and all(isinstance(a, str) for a in attributes),
            'Attributes must retain their original list order')
    require(isinstance(visqol, dict) and visqol, 'Pinned ViSQOL build required')
    requests = {
        'cheap': ('metrics', dict(audio=audio, clean=clean, attributes=list(attributes),
                                 kind='cheap', runtime=runtime)),
        'pq': ('metrics', dict(audio=audio, clean=None, attributes=[], kind='pq', runtime=runtime)),
        'visqol': ('visqol-metrics', dict(audio=audio, reference=clean,
                    metric='ViSQOLAudio-3.3.3', build=visqol, runtime=runtime, sample_rate=48000,
                    resample='soxr_hq', mixdown='stereo mean', transport='PCM16 clamped',
                    support='three disjoint equal crops covering all 1320960 frames; arithmetic MOS mean')),
    }
    return {kind: dict(key=namespace + '/' + digest(request), request=request)
            for kind, (namespace, request) in requests.items()}


def remaining_rows(manifest, original_plan, retained_owners):
    """Replace only an unsubmitted suffix of the original whole-source plan."""
    require(manifest.get('role') == 'fgd-dev' and manifest.get('sources') == 64,
            'Full original train-dev manifest required')
    rows = {r['id']: r for r in manifest['rows']}
    require(len(rows) == len(manifest['rows']) == 448, 'Full unique manifest support required')
    counts = Counter(r['source_id'] for r in rows.values())
    require(len(counts) == 64 and set(counts.values()) == {7}, 'Whole source support required')
    require(all(r['role'] == 'fgd-dev' and r['official_split'] == 'train' for r in rows.values()),
            'No validation or test material')
    require(original_plan.get('dispatch') == 'SERIAL_AFTER_ALL_PREDECESSORS_COLLECTED',
            'Original serial plan identity required')
    jobs = original_plan['jobs']
    require(len({j['name'] for j in jobs}) == len(jobs), 'Duplicate original owner')
    seen = set()
    for job in jobs:
        ids = job['sample_ids']
        require(ids and len(ids) == len(set(ids)) and set(ids) <= set(rows) and not seen.intersection(ids),
                'Overlapping or unknown original source ownership')
        require(set(Counter(rows[i]['source_id'] for i in ids).values()) == {7},
                'Original owner splits a source')
        seen.update(ids)
    require(seen == set(rows), 'Original plan is incomplete')
    require(retained_owners and retained_owners == [j['name'] for j in jobs[:len(retained_owners)]],
            'Retain the complete submitted prefix in its original order')
    excluded = {sample for j in jobs[:len(retained_owners)] for sample in j['sample_ids']}
    return {sample: row for sample, row in rows.items() if sample not in excluded}


def build_plan(manifest, original_plan, retained_owners, batches, existing_seals, runtime, visqol):
    """Allocate each unseen request exactly once; keep all uses as aliases.

    Existing seals map a namespaced request key to its verified result SHA256.
    The caller is responsible for proving this is the complete preserved inventory.
    No assumption of distinct audio across samples, sources or references is made.
    """
    expected = remaining_rows(manifest, original_plan, retained_owners)
    require(expected and batches, 'No remaining work or render batches')
    for key, value in existing_seals.items():
        require(re.fullmatch(r'(metrics|alignment-metrics|visqol-metrics)/[0-9a-f]{64}', key),
                'Invalid existing request namespace')
        hash_value(value)
    require(len({b['owner'] for b in batches}) == len(batches), 'Duplicate render batch')
    observed, all_uses = {}, {}
    for batch in sorted(batches, key=lambda b: b['owner']):
        require(batch['status'] == 'COMPLETE_UNSCORED_BLEND_RENDER', 'Incomplete new render')
        require(batch['runtime'] == runtime and batch['visqol'] == visqol, 'Mixed pinned runtime')
        owner = batch['owner']
        require(re.fullmatch(r'[a-z0-9][a-z0-9-]*', owner), 'Unsafe render owner')
        own_counts = Counter()
        for row in sorted(batch['rows'], key=lambda r: r['sample_id']):
            sample = row['sample_id']
            require(sample in expected and sample not in observed, 'Repeated or retained sample')
            meta = expected[sample]
            require(row['source_id'] == meta['source_id'] and row['attributes'] == meta['specifics'],
                    'Original sample metadata changed')
            require(row['role'] == 'fgd-dev' and row['official_split'] == 'train', 'Train-dev only')
            hash_value(row['clean_sha256'])
            require(set(row['waves']) == {str(i) for i in range(1, 10)}, 'Exact interior grid required')
            observed[sample] = owner
            own_counts[row['source_id']] += 1
            for index in range(1, 10):
                wave = row['waves'][str(index)]
                require(wave['alpha_index'] == index and type(wave['alpha_index']) is int,
                        'Changed alpha identity')
                require(wave['arithmetic'] == 'float64 decoded original PCM16'
                        and wave['export'] == 'PCM_16' and wave['clipped_samples'] == 0,
                        'Changed blend or export recipe')
                for kind, item in requests_for(wave['sha256'], row['clean_sha256'],
                                               row['attributes'], runtime, visqol).items():
                    use = dict(owner=owner, sample_id=sample, alpha_index=index, kind=kind)
                    key = item['key']
                    if key not in all_uses:
                        all_uses[key] = dict(request=item['request'], uses=[])
                    require(all_uses[key]['request'] == item['request'], 'Conflicting request key')
                    all_uses[key]['uses'].append(use)
        require(own_counts and set(own_counts.values()) == {7}, 'Render batches retain whole sources')
    require(set(observed) == set(expected), 'Missing remaining samples')
    entries = []
    for key, item in sorted(all_uses.items()):
        uses = sorted(item['uses'], key=lambda u: (u['owner'], u['sample_id'], u['alpha_index'], u['kind']))
        entry = dict(key=key, request=item['request'], uses=uses)
        if key in existing_seals:
            entry.update(disposition='REUSE_ORIGINAL_SEAL', result_sha256=existing_seals[key])
        else:
            entry.update(disposition='SINGLE_NEW_OWNER', owner=uses[0]['owner'], locator=uses[0])
        entries.append(entry)
    return dict(contract=CONTRACT, status='PREPARED_DISJOINT_REQUEST_PLAN',
                retained_owners=list(retained_owners), runtime=runtime, visqol=visqol,
                samples=len(observed), sources=len({r['source_id'] for r in expected.values()}),
                render_owners=sorted(b['owner'] for b in batches), requests=entries,
                alpha_indices=list(range(1, 10)), endpoint_metric_calls=0,
                scientific_metric_calls=0, statistical_calls=0,
                original_scientific_recipe_unchanged=True)


def assigned_requests(plan, owner):
    require(plan.get('contract') == CONTRACT and plan.get('status') == 'PREPARED_DISJOINT_REQUEST_PLAN',
            'Wrong request-plan contract')
    require(owner in plan['render_owners'], 'Unknown request owner')
    keys = [r['key'] for r in plan['requests']]
    require(len(keys) == len(set(keys)), 'Duplicate planned request')
    return [entry for entry in plan['requests']
            if entry['disposition'] == 'SINGLE_NEW_OWNER' and entry['owner'] == owner]


def validate_render_reservation(manifest, original_plan, reservation, owner):
    """Require a complete, nonoverlapping replacement for the untouched suffix."""
    require(reservation.get('status') == 'RESERVED_UNSUBMITTED_BLEND_SUFFIX', 'Missing render reservation')
    remaining = remaining_rows(manifest, original_plan, reservation['retained_owners'])
    jobs = reservation['render_jobs']
    require(jobs and len({j['name'] for j in jobs}) == len(jobs), 'Duplicate render job')
    observed, selected = set(), None
    for job in jobs:
        ids = job['sample_ids']
        require(ids and len(ids) == len(set(ids)) and set(ids) <= set(remaining)
                and not observed.intersection(ids), 'Repeated, retained or unknown render sample')
        require(set(Counter(remaining[s]['source_id'] for s in ids).values()) == {7}, 'Render job splits a source')
        require(re.fullmatch(r'[a-z0-9][a-z0-9-]*', job['name']), 'Unsafe render job name')
        observed.update(ids)
        if job['name'] == owner:
            selected = {s: remaining[s] for s in ids}
    require(observed == set(remaining) and selected is not None, 'Incomplete suffix or unknown owner')
    return selected
