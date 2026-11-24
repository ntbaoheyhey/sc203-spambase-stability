"""Deterministic metadata-only D1 splits; never reads audio or outcome files."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[3]
META = ROOT.parent / 'sonicmaster-kaggle/.qa/sonic-metadata'
C1 = ROOT.parent / 'research-v5-panel'
OUT = ROOT / 'outputs/lanes/c3/splits_v33'
NAMESPACE = 'SC203-C3-v33-D1-20261120'
GROUPS = {
    'EQ': ('airy', 'boom', 'bright', 'clarity', 'dark', 'mic', 'mud', 'vocal', 'warm', 'xband'),
    'Dynamics': ('comp', 'punch'),
    'Reverb': ('big', 'mix', 'real', 'small'),
    'Amplitude': ('clip', 'volume'),
    'Stereo': ('stereo',),
}
TYPE_GROUP = {kind: group for group, kinds in GROUPS.items() for kind in kinds}
SIZES = {'CONFIRM': 600, 'DEV_GATE': 300, 'DEV_FIT': 150, 'POWER_RESERVE': 600}
RULES = ('scripts/lanes/c3/splits_v33.py', 'docs/lanes/c3/SPLIT_RULE_v33.md')


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def rank(*parts):
    return digest('|'.join((NAMESPACE, *map(str, parts))).encode())


def git(root, *args):
    return subprocess.check_output(['git', *args], cwd=root)


def identities(value):
    """Whitelist identity keys; do not inspect scores or metrics."""
    found = set()
    if isinstance(value, dict):
        for key, child in value.items():
            if key in {'source_id', 'original_id'} and isinstance(child, (str, int)):
                found.add(str(child))
            elif key in {'source_ids', 'excluded_source_ids', 'excluded_sources',
                         'calibration_sources', 'protected_reserve_sources',
                         'forbidden_sources', 'pilot_source_ids'} and isinstance(child, list):
                found.update(str(x) for x in child if isinstance(x, (str, int)))
            elif key in {'id', 'item_id'} and isinstance(child, str) and re.fullmatch(r'\d+_deg\d+', child):
                found.add(child.split('_deg')[0])
            elif key not in {'full_eligible_order', 'eligible_sources', 'scores', 'outputs', 'metrics'}:
                found.update(identities(child))
    elif isinstance(value, list):
        for child in value:
            found.update(identities(child))
    return found


def exclusions():
    head = git(C1, 'rev-parse', 'HEAD').decode().strip()
    candidates = sorted((C1 / 'outputs').glob('v*/cohorts/*.json'))
    candidates += sorted((C1 / 'outputs/v25/jobs').glob('v30-h*/manifest.json'))
    excluded, pins = set(), []
    for path in candidates:
        relative = path.relative_to(C1).as_posix()
        raw = git(C1, 'show', head + ':' + relative)
        ids = identities(json.loads(raw))
        assert ids == identities(json.loads(path.read_bytes())), 'Uncommitted C1 identities: ' + relative
        excluded.update(ids)
        pins.append(dict(repository='C1', commit=head, path=relative,
                         sha256=digest(raw), identity_count=len(ids)))
    for name in ('lock', 'dev', 'confirm'):
        relative = 'outputs/lanes/c2/cohorts/' + name + '.json'
        raw = git(ROOT, 'show', 'HEAD:' + relative)
        ids = identities(json.loads(raw))
        if name == 'lock':
            ids = set(json.loads(raw)['excluded_source_ids'])
        excluded.update(ids)
        pins.append(dict(repository='C3 inherited C2 lock', path=relative,
                         sha256=digest(raw), identity_count=len(ids)))
    return excluded, pins, head


def row_from_metadata(item, shard, ordinal, line):
    meta = item['meta']
    if isinstance(meta, str):
        meta = json.loads(meta)
    kinds = meta['degradations_specifics']
    groups = [TYPE_GROUP[kind] for kind in kinds]
    # These arrays are NOT positionally aligned in upstream metadata.
    assert set(groups) == set(meta['degradations']), 'Taxonomy disagreement'
    assert len(groups) == len(set(groups)), 'Repeated group'
    sid = str(meta['source_id'])
    assert item['id'].split('_deg')[0] == sid
    return dict(source_id=sid, row_id=item['id'], inner_split=meta['split'],
                vocal_label=meta.get('vocalinstrumental'), sample_rate=item['input_sr'],
                target_sample_rate=item['gt_sr'], clip_start=meta['clip_start'],
                clip_end=meta['clip_end'], types=kinds, groups=groups,
                hidden_clipping=meta.get('hidden_clipping'), prompt=meta['prompt'],
                degradation_tracking=meta.get('degradation_tracking'),
                metadata_shard=shard['path'], row_ordinal_zero_based=ordinal,
                metadata_row_sha256=digest(line))


def load_metadata(excluded):
    receipt_raw = (META / 'receipt.json').read_bytes()
    receipt = json.loads(receipt_raw)
    assert receipt['revision'] == '04cc0dd51ff748b41373308d9ee152796c840233'
    assert receipt['audio_accessed'] is False
    by_source, splits = defaultdict(list), defaultdict(set)
    seen, rows = set(), 0
    for pin in receipt['files']:
        raw = (META / pin['path']).read_bytes()
        assert digest(raw) == pin['sha256'], pin['path']
        lines = raw.splitlines()
        assert len(lines) == pin['rows']
        for ordinal, line in enumerate(lines):
            row = row_from_metadata(json.loads(line), pin, ordinal, line)
            assert row['row_id'] not in seen
            seen.add(row['row_id'])
            splits[row['source_id']].add(row['inner_split'])
            rows += 1
            if row['inner_split'] == 'train' and row['source_id'] not in excluded:
                by_source[row['source_id']].append(row)
    assert all(len(s) == 1 for s in splits.values()), 'Cross-inner-split source leakage'
    eligible, rejected = {}, Counter()
    for sid, variants in by_source.items():
        if (len(variants) != 7 or Counter(len(r['types']) for r in variants) != {1: 4, 2: 2, 3: 1}
                or len({(r['clip_start'], r['clip_end']) for r in variants}) != 1
                or len({r['vocal_label'] for r in variants}) != 1
                or not all(r['sample_rate'] == r['target_sample_rate'] == 44100
                           and r['clip_end'] - r['clip_start'] == 30
                           and r['vocal_label'] in {'vocal', 'instrumental'}
                           and isinstance(r['prompt'], str) and r['prompt'].strip() for r in variants)):
            rejected['incomplete_or_ineligible_source'] += 1
            continue
        eligible[sid] = variants
    census = dict(all_rows=rows, sources_by_inner_split=dict(Counter(next(iter(s)) for s in splits.values())),
                  eligible_sources=len(eligible), rejected_sources=dict(rejected),
                  metadata_receipt_sha256=digest(receipt_raw), metadata_shards=len(receipt['files']))
    return eligible, receipt, census


def select(eligible, sizes=SIZES):
    buckets = defaultdict(dict)
    for sid, variants in eligible.items():
        for row in variants:
            hidden = row['hidden_clipping']
            if len(row['types']) == 1 and isinstance(hidden, list) and hidden and hidden[0] is False:
                key = (row['types'][0], row['vocal_label'])
                prior = buckets[key].get(sid)
                if prior is None or (rank('anchor', row['row_id']), row['row_id']) < (rank('anchor', prior['row_id']), prior['row_id']):
                    buckets[key][sid] = row
    used, selected = set(), {}
    for name, size in sizes.items():
        assert size % 5 == 0
        cells = []
        for group, kinds in GROUPS.items():
            base, remainder = divmod(size // 5, len(kinds))
            for index, kind in enumerate(kinds):
                n = base + (index < remainder)
                # Upstream applies vocal-band attenuation only to vocal sources.
                vocal_n = n if kind == 'vocal' else (n + 1) // 2
                cells.extend([(kind, 'vocal', vocal_n), (kind, 'instrumental', n - vocal_n)])
        chosen = []
        for kind, label, n in sorted(cells, key=lambda c: (len(buckets[c[:2]]), c[0], c[1])):
            ordered = sorted((sid for sid in buckets[kind, label] if sid not in used),
                             key=lambda sid: (rank('split', name, kind, label, sid), sid))
            assert len(ordered) >= n, ('Insufficient eligible sources', name, kind, label, n)
            for sid in ordered[:n]:
                row = buckets[kind, label][sid]
                chosen.append(dict(source_id=sid, anchor_row_id=row['row_id'], primary_type=kind,
                                   primary_group=TYPE_GROUP[kind], vocal_label=label))
                used.add(sid)
        assert len(chosen) == size
        selected[name] = sorted(chosen, key=lambda r: (r['primary_group'], r['primary_type'], r['source_id']))
    pool = sorted(set(eligible) - used, key=lambda sid: (rank('pool-source', sid), sid))
    assert len(pool) >= 5000
    per_source = {sid: sorted(eligible[sid], key=lambda r: (rank('pool-variant', r['row_id']), r['row_id'])) for sid in pool}
    train_rows = [per_source[sid][round_] for round_ in range(7) for sid in pool][:20000]
    assert len(train_rows) == 20000
    return selected, pool, train_rows


def write_json(path, data):
    with path.open('x') as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write('\n')


def write_jsonl(path, rows):
    with path.open('x') as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, separators=(',', ':'), allow_nan=False) + '\n')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--audit-only', action='store_true')
    args = parser.parse_args()
    from guard_c3 import guard
    guard()
    for path in RULES:
        assert git(ROOT, 'show', 'HEAD:' + path) == (ROOT / path).read_bytes(), 'Commit selection rule first'
    excluded, pins, c1_head = exclusions()
    eligible, receipt, census = load_metadata(excluded)
    if args.audit_only:
        print(json.dumps(dict(census, excluded_sources=len(excluded), c1_identity_commit=c1_head), indent=2))
        return
    assert not OUT.exists(), 'Immutable split output already exists'
    selected, pool, train_rows = select(eligible)
    used = set()
    summaries = {}
    for name, anchors in selected.items():
        ids = {r['source_id'] for r in anchors}
        assert len(ids) == len(anchors) and not ids & (used | excluded)
        used.update(ids)
        summaries[name] = dict(n_sources=len(ids), n_variants=7 * len(ids),
                               primary_groups=dict(Counter(r['primary_group'] for r in anchors)),
                               primary_types=dict(Counter(r['primary_type'] for r in anchors)),
                               vocal_sources=sum(r['vocal_label'] == 'vocal' for r in anchors))
    assert not set(pool) & (used | excluded)
    # Reject identity races before making the immutable manifest directory.
    fresh_excluded, _, _ = exclusions()
    assert excluded == fresh_excluded, 'C1 identities changed during selection'
    OUT.mkdir()
    for name, anchors in selected.items():
        write_json(OUT / (name + '.json'), dict(split=name, anchors=anchors, **summaries[name]))
        write_jsonl(OUT / (name + '_rows.jsonl'),
                    (dict(row, split=name) for a in anchors for row in sorted(eligible[a['source_id']], key=lambda r: r['row_id'])))
    write_json(OUT / 'POOL_TRAIN.json', dict(split='POOL_TRAIN', source_ids=pool, n_sources=len(pool)))
    write_jsonl(OUT / 'POOL_TRAIN_20000.jsonl', (dict(row, split='POOL_TRAIN') for row in train_rows))
    write_jsonl(OUT / 'POOL_TRAIN_5000.jsonl', (dict(row, split='POOL_TRAIN') for row in train_rows[:5000]))
    write_json(OUT / 'protected_sources.json', dict(source_ids=sorted(excluded), input_pins=pins))
    artifacts = {p.name: dict(sha256=digest(p.read_bytes()), bytes=p.stat().st_size) for p in sorted(OUT.iterdir())}
    lock = dict(schema='SC203_D1_SPLITS_V33_1', status='LOCKED_METADATA_PENDING_C1_ACK',
                utc=datetime.now(timezone.utc).isoformat(), namespace=NAMESPACE,
                selection_commit=git(ROOT, 'rev-parse', 'HEAD').decode().strip(),
                selection_sha256=digest((ROOT / RULES[0]).read_bytes()),
                rule_sha256=digest((ROOT / RULES[1]).read_bytes()),
                dataset=receipt['dataset'], dataset_revision=receipt['revision'],
                c1_identity_commit=c1_head, excluded_sources=len(excluded),
                c2_old_cohorts='EXCLUDED_NOT_IMPORTED; 384 sources',
                counts=summaries, pool_train_sources=len(pool), pool_train_items=20000,
                first_release_items=5000, census=census, artifacts=artifacts,
                checkpoint_exposure='TRAIN was used by SonicMaster; adapter-held-out only',
                artist_independence='UNPROVEN', audio_accessed=False, outcome_files_opened=False,
                score_fields_used=False, metrics_computed=0, source_disjoint=True)
    write_json(OUT / 'lock.json', lock)
    print(json.dumps({k: lock[k] for k in ('status', 'counts', 'pool_train_sources', 'excluded_sources', 'source_disjoint')}, indent=2))


if __name__ == '__main__':
    main()
