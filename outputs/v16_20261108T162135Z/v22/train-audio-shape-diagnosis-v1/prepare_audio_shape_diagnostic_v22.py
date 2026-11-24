"""Bind one read-only diagnosis to the already collected original failure."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    return dict(path=str(path), sha256=sha(path))


def main():
    reenter()
    original = BASE / 'train-audio-p04-v22'
    dest = BASE.parent / 'v22/train-audio-shape-diagnosis-v1'
    assert not dest.exists() and not (BASE / 'audio-shape-v22').exists()
    collection = pin(original / 'metadata-collection.json')
    assert read(collection['path'])['status'] == 'ERROR'
    assert all(sha(p['path']) == p['sha256'] for p in read(collection['path'])['files'])
    failure = pin(original / 'collected/train-audio/failure.json')
    first_path = original / 'collected/train-audio/108700_deg1/first-seen-X.json'
    first = read(pin(first_path)['path'])
    inputs = read(pin(original / 'inputs.json')['path'])
    manifest = read(pin(inputs['cache']['manifest']['path'])['path'])
    expected = read(pin(inputs['cache']['expected_lfs']['path'])['path'])
    rows = [row for row in manifest['rows'] if row['source_id'] == first['source_id']]
    assert len(rows) == 7 and all(row['official_split'] == 'train' for row in rows)
    progress('PRE-STEP v22/original train audio shape diagnosis: authority=amendment-2, v22 section 5c diagnosis and 5e; duplicate check=original p04 ERROR with zero completed samples, preserved one X first-seen receipt and no diagnostic owner; account=lquangnhtt CPU/GPU=0. Original kernel log suppresses the inner ValueError, so its precise cause remains unverified. Read seven original source variants from already verified mounted shards; no HF transfer, crop, model or metric.')
    dest.mkdir(parents=True, exist_ok=False)
    files = {'audio_shape_diagnostic_v22.py': '.qa/v21/scripts/audio_shape_diagnostic_v22.py',
             'offline_bootstrap_worker.py': '.qa/v21/scripts/offline_bootstrap_worker.py',
             'kaggle_runtime.py': 'scripts/v20/kaggle_runtime.py',
             'wheels-expected.json': str(BASE.parent / 'v21/offline-wheels-v1/expected.json'),
             'sonic_panel/__init__.py': 'src/sonic_panel/__init__.py'}
    for module in ('fgd_contracts', 'fgd_train_audio', 'fgd_train_shards'):
        files['sonic_panel/' + module + '.py'] = 'src/sonic_panel/' + module + '.py'
    for name in ('sonic_panel/fgd_contracts.py', 'sonic_panel/fgd_train_audio.py', 'sonic_panel/fgd_train_shards.py'):
        assert sha(files[name]) == inputs['source_hashes'][name]
    source_hashes = {name: sha(path) for name, path in files.items()}
    spec = dict(account='lquangnhtt', failure=failure, original_collection=collection, rows=rows,
                shards={p['path']: p for p in expected['files'] if p['path'] in {r['shard'] for r in rows}},
                first_seen={first['id']: {'X': first}}, source_hashes=source_hashes,
                offline_bootstrap=inputs['offline_bootstrap'])
    meta = read(original / 'spec.json')
    assert meta['account'] == spec['account']
    ref = read(original / 'submission.json')['ref'].removeprefix('/code/')
    entry = 'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nfrom audio_shape_diagnostic_v22 import main\nmain(bundle["spec"])'
    folder = pack('audio-shape-v22', spec['account'], files, entry, spec, timeout=1800, datasets=meta['datasets'], kernels=[ref])
    assert len(read(folder / 'spec.json')['title']) <= 50
    result = dict(utc=utc(), status='PREPARED_ORIGINAL_TRAIN_AUDIO_DIAGNOSTIC', original_collection=collection,
                  original_log=pin(original / 'collected/kernel.redacted.log'), failure=failure, source_id=first['source_id'],
                  observations='X receipt exists; failure precedes the first completed C/sample. Original shard size/hash checks passed. Exact inner error is absent from original log.',
                  folder=str(folder), source_hashes=source_hashes, source_variants=len(rows), metric_calls=0, model_calls=0, new_downloads=0)
    (dest / 'receipt.json').write_text(json.dumps(result, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    shutil.copyfile(files['audio_shape_diagnostic_v22.py'], dest / 'audio_shape_diagnostic_v22.py')
    with Path('docs/v21/BLOCKED.md').open('a') as stream:
        stream.write('\n## ' + result['utc'] + ' — original train partition 4 extraction parked\n\n- Item: original extraction ERROR (ValueError), zero complete samples; exact inner cause is hidden by the original error wrapper.\n- Evidence: `' + str(dest / 'receipt.json') + '` and original kernel log/collection.\n- Attempts: one original extraction; no recovery submitted.\n- Next alternative: one CPU header/hash diagnostic on the original mounted shards and the seven variants of the first failing source. Preserve all bytes and receipts; no new download or training use.\n- User decision: none for diagnosis; any unresolved data-integrity change remains parked.\n')
    progress('RESULT v22/original train audio diagnostic prepared with unchanged provenance contracts; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 diagnose original train extraction boundary', 'Submit the original-mount CPU audio diagnostic once; monitor EC/profile and collect terminal train caches; no shape fix before evidence.', [dest, folder, 'docs/v21/BLOCKED.md'])
    print(json.dumps(dict(status=result['status'], folder=str(folder))), flush=True)


if __name__ == '__main__':
    main()
