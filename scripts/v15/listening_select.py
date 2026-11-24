"""Lock fresh official-train listening rows from metadata only; no metrics."""
from common import *
import sys
from collections import defaultdict, Counter
sys.path.insert(0, str(Path('src').resolve()))
from sonic_refine.data import catalog
from sonic_refine.common import DATA_REV


def main():
    ctx = launch('listening-selection', 'scripts/v15/listening_select.py')
    guard = mutex('listening-preparation')
    slot = mutex('heavy-cpu-slot-2')
    dest = OUT / 'listening'
    metadata = Path('../sonicmaster-kaggle/.qa/sonic-metadata')
    receipt = read(metadata / 'receipt.json')
    assert receipt['revision'] == DATA_REV
    for item in receipt['files']:
        assert sha(metadata / item['path']) == item['sha256']
    assert 'license: cc-by-2.0' in (dest / 'DATASET_README.md').read_text()
    rows, overview = catalog(metadata)
    excluded, inputs = set(), []
    files = [Path('configs/kaggle/manifest.jsonl'), Path('configs/kaggle/manifest_research.jsonl'),
             V8 / 'r2-manifest.jsonl',
             Path('outputs/v5_panel_20261106T025157Z/b1/heldout-manifest.jsonl'),
             Path('outputs/v5_panel_20261106T025157Z/b1/validation-manifest.jsonl')]
    for path in files:
        for line in path.read_text().splitlines():
            if line.strip():
                excluded.add(str(json.loads(line)['source_id']))
        inputs.append(artifact(path))
    # Include every actually stored historical audio receipt indexed by the
    # same official row ID, in addition to the explicitly excluded cohorts.
    by_id = {r['id']: r for r in rows}
    history = []
    roots = [Path('outputs'), Path('../research-v4-rescope/outputs'),
             Path('../../deliverables/kaggle_autorun_20261104')]
    seen = set()
    for root in roots:
        if not root.exists():
            continue
        for path in root.rglob('target.flac'):
            if 'v15_' in str(path) or path.parent.name not in by_id:
                continue
            row = by_id[path.parent.name]
            identity = str(path.resolve())
            if identity in seen:
                continue
            seen.add(identity)
            excluded.add(str(row['source_id']))
            history.append({'id': row['id'], 'source_id': row['source_id'], 'path': str(path),
                            'sha256': sha(path)})
    strata = defaultdict(list)
    for row in rows:
        if row['official_split'] != 'train' or row['source_id'] in excluded:
            continue
        if row['group'] not in ('EQ', 'Dynamics'):
            continue
        if row['clip_end'] - row['clip_start'] != 30 or row['input_sr'] != 44100 or row['gt_sr'] != 44100:
            continue
        severity = 'single' if len(row['specifics']) == 1 else 'multiple'
        strata[row['group'] + '/' + severity].append(dict(row, severity=severity))
    for key in strata:
        strata[key].sort(key=lambda r: (hashlib.sha256((r['source_id'] + 'v15-listening').encode()).hexdigest(), r['id']))
    picked, used = [], set()
    while len(picked) < 26:
        progress = False
        for key in sorted(strata):
            available = next((r for r in strata[key] if r['source_id'] not in used), None)
            if available is None:
                continue
            picked.append(dict(available, stratum=key, listening_role='main' if len(picked) < 24 else 'training'))
            used.add(available['source_id'])
            progress = True
            if len(picked) == 26:
                break
        assert progress, 'Insufficient fresh official-train sources'
    put(dest / 'selection.json', {'utc': now(), 'status': 'selected_pending_pcm_identity_audit',
        'prereg': artifact(DOCS / 'PREREG_v15.md'), 'dataset_revision': DATA_REV,
        'metadata_receipt': artifact(metadata / 'receipt.json'), 'overview': overview,
        'license': 'CC-BY-2.0 per pinned dataset card; source Jamendo; local research only',
        'license_receipt': artifact(dest / 'license-fetch.json'),
        'severity_rule': 'number of degradation_specifics: one=single, at least two=multiple; no metric inputs',
        'excluded_source_ids': sorted(excluded), 'exclusion_manifests': inputs,
        'historical_target_files': history, 'rows': picked,
        'main_count': 24, 'training_count': 2,
        'stratum_counts_main': dict(Counter(r['stratum'] for r in picked[:24])),
        'selection_uses_scores': False, 'test_scored': False})
    record(ctx, 'v15_listening_selection', [dest / 'selection.json'])
    print(json.dumps({'main': 24, 'training': 2, 'historical_targets': len(history), 'excluded': len(excluded)}))


if __name__ == '__main__':
    main()
