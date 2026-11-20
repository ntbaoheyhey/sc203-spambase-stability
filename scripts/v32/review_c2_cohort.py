"""C1 intake of pinned C2 identity metadata; no audio, metrics or selection."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).absolute().parents[2]
sys.path.insert(0, str(ROOT / 'scripts/v25'))
from account_pool import c1_guard

COMMIT = '29abee26123fb19bb0c621e3db27d7ba922b8639'
SELECTION = '935ba5d808086ddfcf4d35f317bc229825f24f9e'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def blob(commit, path):
    return subprocess.check_output(['git', 'show', commit + ':' + path], cwd=ROOT)


def source_ids(value):
    """Read identity fields only, excluding unused candidate/outcome subtrees."""
    found = set()
    if isinstance(value, list):
        for child in value:
            found.update(source_ids(child))
    elif isinstance(value, dict):
        for key, child in value.items():
            if key in {'source_id', 'original_id'} and isinstance(child, (int, str)):
                found.add(str(child))
            elif key in {'source_ids', 'excluded_source_ids', 'excluded_sources',
                         'calibration_sources', 'protected_reserve_sources',
                         'forbidden_sources', 'pilot_source_ids'} and isinstance(child, list):
                found.update(str(item) for item in child if isinstance(item, (int, str)))
            elif key in {'id', 'item_id'} and isinstance(child, str) and re.fullmatch(r'\d+_deg\d+', child):
                found.add(child.split('_deg')[0])
            elif key not in {'full_eligible_order', 'eligible_sources', 'scores', 'outputs', 'metrics'}:
                found.update(source_ids(child))
    return found


def main():
    c1_guard()
    assert shutil.disk_usage(ROOT).free >= 50_000_000_000
    output = ROOT / 'outputs/v32/provenance/c2_cohort_intake.json'
    assert not output.exists(), 'Preserve completed intake'
    records = []

    def read(path):
        data = blob(COMMIT, path)
        records.append(dict(commit=COMMIT, path=path, sha256=sha(data), bytes=len(data)))
        return json.loads(data)

    lock = read('outputs/lanes/c2/cohorts/lock.json')
    assert records[-1]['sha256'] == 'de3a5b909b4d689e7a464746a2171fb0b94a71ac697c33c5a8ada256fcb378e3'
    proof = read('outputs/lanes/c2/cohort_lock_verification.json')
    assert proof['status'] == 'PASS_METADATA_COHORT_LOCK'
    assert lock['c2_selection_commit'] == proof['head'] == SELECTION
    assert sha(blob(SELECTION, 'docs/lanes/c2/DATA_SELECTION_CRITERIA.md')) == lock['selection_criteria_sha256']
    subprocess.run(['git', 'merge-base', '--is-ancestor', SELECTION, COMMIT], cwd=ROOT, check=True)
    exclusions = set()
    for pin in lock['input_pins']:
        data = blob(lock['c1_identity_commit'], pin['path'])
        assert sha(data) == pin['committed_sha256'] == pin['sha256'], pin['path']
        identities = source_ids(json.loads(data))
        assert len(identities) == pin['identity_count'], pin['path']
        assert source_ids(json.loads((ROOT / pin['path']).read_bytes())) == identities
        exclusions.update(identities)
    assert exclusions == set(lock['excluded_source_ids']) and len(exclusions) == 4374
    cohorts = {name: read(pin['path']) for name, pin in lock['cohorts'].items()}
    for name, data in cohorts.items():
        pin = lock['cohorts'][name]
        record = next(row for row in records if row['path'] == pin['path'])
        assert record['sha256'] == pin['sha256'] == proof['cohort_sha256'][name]
        assert data['n_sources'] == len(data['items']) == pin['n_sources']
        assert data['selection_commit'] == SELECTION
        assert data['selection_code_sha256'] == sha(blob(SELECTION, 'scripts/lanes/c2/lock_cohorts.py'))
        assert data['scientific_outcomes_used'] is False
        assert data['checkpoint_training_exposure'] == 'UNKNOWN'
        assert data['artist_album_independence'] == 'UNPROVED'
    dev, confirm = cohorts['dev']['items'], cohorts['confirm']['items']
    rows = dev + confirm
    selected = {row['source_id'] for row in rows}
    assert len(dev) == 144 and len(confirm) == 240 and len(selected) == len(rows) == 384
    assert not selected & exclusions
    counts = Counter((row['degradation'], row['role']) for row in rows)
    for kind in ('mic', 'real', 'clip'):
        assert [counts[kind, role] for role in ('dev_fit', 'dev_select', 'confirm')] == [32, 16, 80]
        assert sum(row.get('pilot', False) for row in dev if row['degradation'] == kind) == 8
    assert all(not row.get('pilot') or row['role'] == 'dev_select' for row in rows)
    metadata = ROOT.parent / 'sonicmaster-kaggle/.qa/sonic-metadata'
    receipt_bytes = (metadata / 'receipt.json').read_bytes()
    receipt = json.loads(receipt_bytes)
    assert sha(receipt_bytes) == 'c3fbba907378df5e399e1d5a57b74a8f39c4d27ac4333268fc652165939d0ecc'
    assert receipt['revision'] == '04cc0dd51ff748b41373308d9ee152796c840233'
    pins = {pin['path']: pin for pin in receipt['files']}
    shards = {}
    for row in rows:
        path = row['metadata_shard']
        if path not in shards:
            raw = (metadata / path).read_bytes()
            assert sha(raw) == pins[path]['sha256']
            shards[path] = raw.splitlines()
            assert len(shards[path]) == pins[path]['rows']
        assert row['metadata_shard_sha256'] == pins[path]['sha256']
        raw = shards[path][row['row_ordinal_zero_based']]
        assert sha(raw) == row['metadata_row_sha256']
        item = json.loads(raw)
        meta = item['meta'] if isinstance(item['meta'], dict) else json.loads(item['meta'])
        assert str(meta['source_id']) == row['source_id'] and item['id'] == row['row_id']
        assert meta['split'] == row['inner_split'] == 'train'
        assert meta['vocalinstrumental'] == 'vocal' and row['vocal_label'] == 'upstream_metadata_vocal'
        assert len(meta['degradations']) == 1 and meta['degradations_specifics'] == [row['degradation']]
        assert meta['hidden_clipping'][0] is False
        assert meta['clip_start'] == row['clip_start'] and meta['clip_end'] == row['clip_end']
        assert row['clip_end'] - row['clip_start'] == 30
        assert item['input_sr'] == item['gt_sr'] == row['sample_rate'] == 44100
        assert meta['prompt'] == row['prompt'] and row['seed'] == 0
    assert len(shards) == 352
    review = dict(utc=datetime.now(timezone.utc).isoformat(), status='PASS_C1_METADATA_INTAKE_ONLY',
        cohort_commit=COMMIT, selection_commit=SELECTION, files=records,
        c1_identity_commit=lock['c1_identity_commit'], identity_pins_verified=len(lock['input_pins']),
        exclusions_verified=len(exclusions), selected_rows_verified=len(rows), shards_hash_verified=len(shards),
        source_disjoint=True, one_variant_per_source=True, all_inner_train=True,
        counts={f'{kind}/{role}': n for (kind, role), n in sorted(counts.items())},
        pilot_dev_select=24, dataset_revision=receipt['revision'], metadata_receipt_sha256=sha(receipt_bytes),
        checkpoint_training_exposure='UNKNOWN', artist_album_independence='UNPROVED',
        waveform_hash_status='PENDING_KAGGLE_STAGING', blind_prereg_delivered=False,
        merge_ready=False, scientific_admission_granted=False, official_evaluation_authorized=False,
        waveform_files_opened=0, outcome_files_opened=0, metric_calls_local=0, bootstrap_calls_local=0,
        selection_reexecuted=False, script_sha256=sha(Path(__file__).read_bytes()))
    c1_guard()
    with output.open('x') as stream:
        stream.write(json.dumps(review, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({key: review[key] for key in ['status', 'identity_pins_verified', 'exclusions_verified', 'selected_rows_verified', 'shards_hash_verified']}))


if __name__ == '__main__':
    main()
