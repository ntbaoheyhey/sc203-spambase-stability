"""Independent readback of locked IDs, source isolation and upstream row pins."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'outputs/lanes/c3/splits_v33'
META = ROOT.parent / 'sonicmaster-kaggle/.qa/sonic-metadata'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    lock = json.loads((OUT / 'lock.json').read_text())
    for name, pin in lock['artifacts'].items():
        raw = (OUT / name).read_bytes()
        assert sha(raw) == pin['sha256'] and len(raw) == pin['bytes'], name
    receipt = json.loads((META / 'receipt.json').read_text())
    assert sha((META / 'receipt.json').read_bytes()) == lock['census']['metadata_receipt_sha256']
    offsets, cursor = {}, 0
    shards = {r['path']: r for r in receipt['files']}
    for pin in receipt['files']:
        offsets[pin['path']] = cursor
        cursor += pin['rows']
    protected = set(json.loads((OUT / 'protected_sources.json').read_text())['source_ids'])
    sets, data, rows_by_shard = {}, {}, {}
    for name in ('DEV_FIT', 'DEV_GATE', 'CONFIRM', 'POWER_RESERVE'):
        obj = json.loads((OUT / (name + '.json')).read_text())
        anchors = obj['anchors']
        sets[name] = {r['source_id'] for r in anchors}
        assert len(sets[name]) == len(anchors) == obj['n_sources']
        assert len({r['primary_type'] for r in anchors}) == 19
        groups = Counter(r['primary_group'] for r in anchors)
        assert len(groups) == 5 and set(groups.values()) == {len(anchors) // 5}
        rows = [json.loads(line) for line in (OUT / (name + '_rows.jsonl')).read_bytes().splitlines()]
        assert len(rows) == 7 * len(sets[name]) == obj['n_variants']
        counts = Counter(r['source_id'] for r in rows)
        assert set(counts) == sets[name] and set(counts.values()) == {7}
        by_id = {r['row_id']: r for r in rows}
        assert len(by_id) == len(rows)
        for anchor in anchors:
            row = by_id[anchor['anchor_row_id']]
            assert row['source_id'] == anchor['source_id']
            assert row['types'] == [anchor['primary_type']]
            assert row['groups'] == [anchor['primary_group']]
            assert row['hidden_clipping'][0] is False
        data[name] = rows
    pool = json.loads((OUT / 'POOL_TRAIN.json').read_text())
    sets['POOL_TRAIN'] = set(pool['source_ids'])
    assert len(sets['POOL_TRAIN']) == len(pool['source_ids']) == pool['n_sources']
    data['POOL_TRAIN'] = [json.loads(line) for line in (OUT / 'POOL_TRAIN_20000.jsonl').read_bytes().splitlines()]
    assert len(data['POOL_TRAIN']) == len({r['row_id'] for r in data['POOL_TRAIN']}) == 20000
    assert {r['source_id'] for r in data['POOL_TRAIN']} <= sets['POOL_TRAIN']
    large = (OUT / 'POOL_TRAIN_20000.jsonl').read_bytes().splitlines(keepends=True)
    assert (OUT / 'POOL_TRAIN_5000.jsonl').read_bytes() == b''.join(large[:5000])
    pairs = {}
    for name, ids in sets.items():
        assert not ids & protected
        for other, other_ids in sets.items():
            if name < other:
                pairs[name + '/' + other] = len(ids & other_ids)
                assert not ids & other_ids
    for name, rows in data.items():
        for row in rows:
            assert row['inner_split'] == 'train' and row['split'] == name
            assert row['sample_rate'] == row['target_sample_rate'] == 44100
            assert row['clip_end'] - row['clip_start'] == 30
            assert 'scores' not in row and 'metrics' not in row
            rows_by_shard.setdefault(row['metadata_shard'], []).append(row)
    transport = []
    for shard, selected in sorted(rows_by_shard.items()):
        raw = (META / shard).read_bytes()
        assert sha(raw) == shards[shard]['sha256']
        lines = raw.splitlines()
        for row in selected:
            ordinal = row['row_ordinal_zero_based']
            line = lines[ordinal]
            assert sha(line) == row['metadata_row_sha256']
            original = json.loads(line)
            meta = original['meta']
            if isinstance(meta, str):
                meta = json.loads(meta)
            assert original['id'] == row['row_id']
            assert str(meta['source_id']) == row['source_id'] and meta['split'] == 'train'
            assert meta['prompt'] == row['prompt'] and meta['degradations_specifics'] == row['types']
            transport.append(dict(row_id=row['row_id'], source_id=row['source_id'], split=row['split'],
                                  global_index=offsets[shard] + ordinal, metadata_row_sha256=sha(line)))
    result = dict(status='PASS_METADATA_ONLY', utc=datetime.now(timezone.utc).isoformat(),
                  split_lock_sha256=sha((OUT / 'lock.json').read_bytes()),
                  artifacts_verified=len(lock['artifacts']), metadata_rows_verified=len(transport),
                  source_overlaps=pairs, protected_overlap=0, first_5000_exact_prefix=True,
                  inner_train_only=True, anchor_groups_equal=True, all_19_types=True,
                  audio_accessed=False, scientific_outcomes_used=False, numerical_metrics_computed=0)
    directory = ROOT / 'outputs/lanes/c3/provenance'
    (directory / 'splits_v33_verified.json').write_text(json.dumps(result, indent=2) + '\n')
    with (directory / 'splits_v33_transport_index.jsonl').open('w') as stream:
        for row in sorted(transport, key=lambda r: r['row_id']):
            stream.write(json.dumps(row, separators=(',', ':')) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
