"""Audit cached official identity metadata only; never read audio or outcomes."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).absolute().parents[2]
sys.path.insert(0, str(ROOT / 'scripts/v25'))
from account_pool import c1_guard


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    c1_guard()
    assert shutil.disk_usage(ROOT).free >= 50_000_000_000
    output = ROOT / 'outputs/v32/provenance/h6_official_identity_map.json'
    proof = output.with_name('h6_official_identity_reviewed.json')
    assert not output.exists() and not proof.exists(), 'Preserve completed audit'
    started = datetime.now(timezone.utc).isoformat()
    metadata = ROOT.parent / 'sonicmaster-kaggle/.qa/sonic-metadata'
    receipt_bytes = (metadata / 'receipt.json').read_bytes()
    assert digest(receipt_bytes) == 'c3fbba907378df5e399e1d5a57b74a8f39c4d27ac4333268fc652165939d0ecc'
    receipt = json.loads(receipt_bytes)
    assert receipt['revision'] == '04cc0dd51ff748b41373308d9ee152796c840233'
    assert receipt['audio_accessed'] is False
    rows = []
    source_splits = defaultdict(set)
    source_intervals = defaultdict(set)
    split_counts = Counter()
    global_index = 0
    for pin in receipt['files']:
        data = (metadata / pin['path']).read_bytes()
        assert digest(data) == pin['sha256'] and len(data) == pin['bytes']
        lines = data.splitlines()
        assert len(lines) == pin['rows']
        for ordinal, line in enumerate(lines):
            raw = json.loads(line)
            meta = json.loads(raw['meta']) if isinstance(raw['meta'], str) else raw['meta']
            sid, split = str(meta['source_id']), meta['split']
            source_splits[sid].add(split)
            split_counts[split] += 1
            if split == 'test':
                item = str(raw['id'])
                assert item.startswith(sid + '_deg')
                assert item.removeprefix(sid + '_deg') in {str(i) for i in range(1, 8)}
                assert raw['input_sr'] == raw['gt_sr'] == 44100
                assert meta['clip_end'] - meta['clip_start'] == 30
                source_intervals[sid].add((meta['clip_start'], meta['clip_end']))
                # No scores, vocal labels, prompts or degradation outcomes are used.
                rows.append(dict(item_id=item, source_id=sid, global_index=global_index,
                    shard='data/' + Path(pin['path']).stem + '.parquet', ordinal=ordinal,
                    clip_start=meta['clip_start'], clip_end=meta['clip_end']))
            global_index += 1
    assert len(receipt['files']) == 1894
    assert all(len(value) == 1 for value in source_splits.values())
    assert split_counts == {'train': 164500, 'val': 3500, 'test': 7000}
    mapping = {row['item_id']: row['source_id'] for row in rows}
    counts = Counter(mapping.values())
    assert len(rows) == len(mapping) == 7000 and len(counts) == 1000
    assert set(counts.values()) == {7}
    assert all(len(value) == 1 for value in source_intervals.values())
    inventory_path = ROOT / 'outputs/v32/provenance/h6_metadata_inventory.json'
    inventory_bytes = inventory_path.read_bytes()
    assert digest(inventory_bytes) == '8f37c0be59a6076728f7f7328cfe67d74afb64b1156f7b47cf2ef8894f1af257'
    inventory = json.loads(inventory_bytes)
    cached = {row['sample_id']: row['source_id'] for row in inventory['source_item_map']}
    assert len(cached) == 5586 and len(set(cached.values())) == 798
    assert all(mapping.get(item) == sid for item, sid in cached.items())
    absent_items = sorted(set(mapping) - set(cached))
    absent_sources = sorted(set(mapping.values()) - set(cached.values()))
    assert len(absent_items) == 1414 and len(absent_sources) == 202
    payload = dict(status='METADATA_IDENTITY_ONLY_NOT_FREEZE', dataset=receipt['dataset'],
        dataset_revision=receipt['revision'], metadata_receipt_sha256=digest(receipt_bytes),
        ordering='Original pinned metadata shard/row order; global index includes all splits',
        sample_rate=44100, rows=rows, waveform_hashes_verified=False,
        exact_config_reuse_verified=False, official_test_execution_authorized=False)
    output_bytes = (json.dumps(payload, ensure_ascii=False, separators=(',', ':')) + '\n').encode()
    assert len(output_bytes) < 3_000_000, 'Small metadata artifact only below 60 GB'
    c1_guard()
    assert shutil.disk_usage(ROOT).free >= 50_000_000_000
    output.write_bytes(output_bytes)
    result = dict(started_utc=started, ended_utc=datetime.now(timezone.utc).isoformat(),
        status='PASS_IDENTITY_METADATA_NOT_FREEZE', metadata_receipt_sha256=digest(receipt_bytes),
        metadata_location='../sonicmaster-kaggle/.qa/sonic-metadata',
        shards_hash_verified=1894, source_split_overlap=0, official_sources=1000,
        official_items=7000, items_per_source=7, source_intervals_per_source=1,
        map_path=str(output.relative_to(ROOT)), map_sha256=digest(output_bytes),
        map_bytes=len(output_bytes), cached_inventory_sha256=digest(inventory_bytes),
        cached_sources=798, cached_items=5586, cached_identity_matches=5586,
        not_in_cached_inventory_source_ids=absent_sources,
        not_in_cached_inventory_item_ids=absent_items,
        absent_scope='Not present in the 17 cached cases/stage pairs; not proof of absence on Kaggle',
        waveform_hashes_verified=False, exact_config_reuse_verified=False,
        final_method_selected=False, official_test_execution_authorized=False,
        score_fields_used=False, waveform_files_opened=0, model_calls_local=0,
        metric_calls_local=0, bootstrap_calls_local=0, job_packages_created=0,
        script_sha256=digest(Path(__file__).read_bytes()))
    proof.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(dict(proof=str(proof.relative_to(ROOT)), official_sources=1000,
        official_items=7000, cached_identity_matches=5586, map_bytes=len(output_bytes))))


if __name__ == '__main__':
    main()
