"""Read-only metadata provenance/exposure audit; no audio or score access."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[3]
META = ROOT.parent/'sonicmaster-kaggle/.qa/sonic-metadata'
OUT = ROOT/'outputs/lanes/c2/data_audit.json'


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def identities(value):
    found = set()
    if isinstance(value, dict):
        for key, child in value.items():
            if key in {'source_id', 'original_id'} and isinstance(child, (str, int)):
                found.add(str(child))
            elif key in {'source_ids', 'excluded_source_ids', 'excluded_sources',
                         'calibration_sources', 'protected_reserve_sources',
                         'forbidden_sources', 'pilot_source_ids'} and isinstance(child, list):
                found.update(str(item) for item in child if isinstance(item, (str, int)))
            elif key in {'id', 'item_id'} and isinstance(child, str) and re.fullmatch(r'\d+_deg\d+', child):
                found.add(child.split('_deg')[0])
            elif key not in {'full_eligible_order', 'eligible_sources', 'scores', 'outputs', 'metrics'}:
                found.update(identities(child))
    elif isinstance(value, list):
        for child in value:
            found.update(identities(child))
    return found


def main():
    from account_pool_c2 import c2_guard
    c2_guard()
    raw = (META/'receipt.json').read_bytes()
    receipt = json.loads(raw)
    assert receipt['revision'] == '04cc0dd51ff748b41373308d9ee152796c840233'
    assert receipt['audio_accessed'] is False
    receipt_sha = digest(raw)
    exclusions, pins, cohorts = set(), [], []
    paths = sorted((ROOT/'outputs').glob('v2*/cohorts/*.json'))
    paths += sorted((ROOT/'outputs/v30/cohorts').glob('*.json'))
    paths += sorted((ROOT/'outputs/v25/jobs').glob('v30-h*/manifest.json'))
    for path in paths:
        raw = path.read_bytes()
        data = json.loads(raw)
        # Only identity metadata is inspected. Collected outputs never opened.
        ids = identities(data)
        exclusions.update(ids)
        pins.append(dict(path=str(path.relative_to(ROOT)), sha256=digest(raw),
                         identity_count=len(ids)))
        direct = sorted(set(map(str, data.get('source_ids', []))))
        cohorts.append(dict(path=str(path.relative_to(ROOT)), source_ids=direct,
                            n_sources=len(direct)))
    source_splits, source_windows = defaultdict(set), defaultdict(set)
    variants, row_splits, labels = Counter(), Counter(), {}
    eligible = defaultdict(list)
    for pin in receipt['files']:
        raw = (META/pin['path']).read_bytes()
        assert digest(raw) == pin['sha256'], pin['path']
        lines = raw.splitlines()
        assert len(lines) == pin['rows']
        for ordinal, line in enumerate(lines):
            item = json.loads(line)
            meta = item['meta']
            if isinstance(meta, str):
                meta = json.loads(meta)
            sid, split = str(meta['source_id']), str(meta['split'])
            source_splits[sid].add(split)
            source_windows[sid].add((meta['clip_start'], meta['clip_end']))
            variants[sid] += 1
            row_splits[split] += 1
            labels[sid] = meta.get('vocalinstrumental')
            # No score field is inspected or retained.
            specifics = meta['degradations_specifics']
            hidden = meta.get('hidden_clipping')
            no_hidden = isinstance(hidden, list) and hidden and hidden[0] is False
            if (split == 'train' and sid not in exclusions
                    and meta.get('vocalinstrumental') == 'vocal'
                    and len(meta['degradations']) == len(specifics) == 1
                    and specifics[0] in {'mic', 'real', 'clip'} and no_hidden
                    and meta['clip_end']-meta['clip_start'] == 30
                    and item['input_sr'] == item['gt_sr'] == 44100):
                eligible[sid].append(dict(id=item['id'], specific=specifics[0]))
    assert all(len(splits) == 1 for splits in source_splits.values())
    eligible = {sid: rows for sid, rows in eligible.items()
                if variants[sid] == 7 and len(source_windows[sid]) == 1}
    counts = {kind: len({sid for sid, rows in eligible.items()
                        if any(row['specific'] == kind for row in rows)})
              for kind in ['mic', 'real', 'clip']}
    source_counts = Counter(next(iter(splits)) for splits in source_splits.values())
    k_h_a_v_paths = {str(p.relative_to(ROOT)) for p in (ROOT/'outputs/v26/cohorts').glob('k*.json')}
    k_h_a_v_paths.update('outputs/'+p for p in ['v25/cohorts/k1_train12.json',
        'v25/cohorts/a_train64.json', 'v28/cohorts/v_train72.json',
        'v29/cohorts/train24.json', 'v30/cohorts/h3_train16.json',
        'v30/cohorts/h4_train16.json'])
    direct_union = {sid for row in cohorts if row['path'] in k_h_a_v_paths
                    for sid in row['source_ids']}
    result = dict(utc=datetime.now(timezone.utc).isoformat(),
        status='METADATA_AUDIT_NOT_COHORT_LOCK', dataset_revision=receipt['revision'],
        metadata_receipt_sha256=receipt_sha, metadata_shards_verified=len(receipt['files']),
        row_split_counts=dict(row_splits), source_split_counts=dict(source_counts),
        variants_per_source=dict(Counter(variants.values())),
        multi_split_sources=0,
        prior_thirteen_named_cohorts_union=len(direct_union),
        prior_thirteen_named_cohort_sources=sorted(direct_union),
        exclusion_source_count=len(exclusions), excluded_source_ids=sorted(exclusions),
        exclusions_scope='Cohorts, inherited exclusions, all previous recruitment pools, H package identity metadata',
        eligible_sources_by_specific=counts,
        candidate_union_sources=len(eligible), cohorts=cohorts, input_pins=pins,
        upstream_checkpoint_exposure='UNKNOWN; metadata labels alone do not bind a released checkpoint',
        metadata_vocal_labels='upstream automatic metadata, not true isolated stems',
        outcome_files_opened=False, audio_accessed=False, metric_calls=0,
        selection_criteria_sha256=digest((ROOT/'docs/lanes/c2/DATA_SELECTION_CRITERIA.md').read_bytes()))
    assert not OUT.exists(), 'Audit receipt is immutable; create a new version for changes'
    OUT.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({key: result[key] for key in ['status', 'row_split_counts',
        'source_split_counts', 'variants_per_source', 'prior_thirteen_named_cohorts_union',
        'exclusion_source_count', 'eligible_sources_by_specific', 'candidate_union_sources']}))


if __name__ == '__main__':
    main()
