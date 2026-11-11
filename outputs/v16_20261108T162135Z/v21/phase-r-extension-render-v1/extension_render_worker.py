"""Run registered extension renders with pinned inputs and no asset downloads."""
import collections
import hashlib
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(8*1024*1024), b''):
            digest.update(block)
    return digest.hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def write(path, value):
    with Path(path).open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


def validate_rows(spec, manifest):
    assert manifest['official_split'] == 'train'
    assert spec['dataset_revision'] == manifest['dataset_revision']
    sources = spec['source_ids']
    assert sources and len(sources) == len(set(sources))
    assert set(sources) <= set(manifest['sources'])
    rows = [row for row in manifest['rows'] if row['source_id'] in sources]
    assert rows == spec['rows']
    assert len(rows) == len({r['id'] for r in rows}) == 7*len(sources)
    assert set(collections.Counter(r['source_id'] for r in rows).values()) == {7}
    assert all(r['official_split'] == 'train' and r['role'] == 'dev-extension' for r in rows)
    return rows


def verify_audio(spec, input_root='/kaggle/input'):
    assert sha('extension-manifest.json') == spec['manifest_sha256']
    rows = validate_rows(spec, read('extension-manifest.json'))
    matches = [p for p in Path(input_root).rglob('prepared-audio/result.json')
               if sha(p) == spec['audio_result_sha256']]
    assert len(matches) == 1, 'Exactly one pinned original audio owner required'
    path = matches[0]
    value = read(path)
    assert value['status'] == 'COMPLETE' and value['official_split'] == 'train'
    assert value['manifest_sha256'] == spec['manifest_sha256']
    assert set(value['source_ids']) == set(spec['source_ids'])
    records = {r['id']: r for r in value['rows']}
    assert len(records) == len(rows) == value['expected'] == value['completed']
    assert set(records) == {r['id'] for r in rows}
    for row in rows:
        record = records[row['id']]
        assert record['source_id'] == row['source_id'] and record['official_split'] == 'train'
        assert record['revision'] == spec['dataset_revision'] and record['role'] == 'dev-extension'
        assert record['manifest_sha256'] == spec['manifest_sha256']
        folder = path.parent / row['id']
        assert read(folder/'receipt.json') == record
        for branch in ('X','C'):
            pin = record['hashes'][branch]
            assert sha(folder/(branch+'.wav')) == pin['wav_sha256']
            first = folder/('first-seen-'+branch+'.json')
            assert sha(first) == pin['first_seen_sha256']
            receipt = read(first)
            assert receipt['decoded'] == pin['decoded'] and receipt['source_id'] == row['source_id']
            assert receipt['id'] == row['id'] and receipt['branch'] == branch
            assert receipt['official_split'] == 'train' and receipt['role'] == 'dev-extension'
    return path


def strict_assets(spec, input_root='/kaggle/input', destination='/kaggle/temp/v21-extension-assets'):
    """Reuse verified mounted checkpoints; this function has no network path."""
    indexed = collections.defaultdict(list)
    for path in Path(input_root).rglob('*'):
        if path.is_file():
            indexed[path.stat().st_size].append(path)
    root = Path(destination)
    for pin in spec['assets']['files']:
        relative = Path(pin['role']) / pin['path']
        assert not relative.is_absolute() and '..' not in relative.parts
        if pin['path'].endswith('.md'):
            continue
        candidates = [p for p in indexed[pin['bytes']] if sha(p) == pin['sha256']]
        assert candidates, 'Pinned mounted checkpoint missing; network retrieval forbidden'
        target = root/relative
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            assert not target.is_symlink(), 'Dangling checkpoint link'
            target.symlink_to(candidates[0].resolve())
        assert target.stat().st_size == pin['bytes'] and sha(target) == pin['sha256']
    return root


def run_stage(spec, stage):
    from kaggle_runtime import configure
    configure()
    verify_audio(spec)
    import generation_worker
    generation_worker.assets = strict_assets
    names = dict(vs='generation_worker', ablation='ablation_generate',
                 codec='codec_generate', ms='codec_ms_cpu')
    worker = importlib.import_module(names[stage])
    current = dict(spec)
    if stage == 'codec':
        chosen = {}
        for row in sorted(spec['rows'], key=lambda r:r['id']):
            chosen.setdefault(row['source_id'], dict(source_id=row['source_id'],
                sample_id=row['id'], official_split='train'))
        current['rows'] = list(chosen.values())
    worker.main(current)


def main(spec):
    for path, digest in spec['bundle_sources'].items():
        assert sha(path) == digest
    assert not Path('STOP').exists()
    verify_audio(spec)
    strict_assets(spec)
    out = Path('extension-render')
    out.mkdir(exist_ok=False)
    write(out/'spec.json', spec)
    started = time.monotonic()
    stages = ['vs','ablation'] if spec['mode'] == 'gpu' else ['codec','ms']
    outputs = dict(vs='generated', ablation='ablation-generated', codec='codec-generated', ms='codec-ms-cpu')
    write(out/'intent.json', dict(stages=stages, manifest_sha256=spec['manifest_sha256'],
        source_ids=spec['source_ids'], metric_calls=0, training=False, model_downloads=0))
    receipts = []
    try:
        for stage in stages:
            assert not Path('STOP').exists()
            remaining = spec['worker_timeout_s']-(time.monotonic()-started)
            assert remaining > spec['stage_bounds_seconds'][stage]
            env = dict(os.environ, HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1')
            # Each child releases its model memory on exit. No numerical worker changes.
            subprocess.run([sys.executable, __file__, str(out/'spec.json'), stage],
                env=env, check=True, timeout=remaining)
            path = Path(outputs[stage])/'result.json'
            result = read(path)
            assert result['status'] == 'COMPLETE'
            receipts.append(dict(stage=stage, path=str(path), sha256=sha(path)))
        write(out/'result.json', dict(status='COMPLETE_REGISTERED_EXTENSION_RENDERS',
            mode=spec['mode'],source_ids=spec['source_ids'],sources=len(spec['source_ids']),
            samples=len(spec['rows']),manifest_sha256=spec['manifest_sha256'],
            stages=receipts,metric_calls=0,training=False,model_downloads=0,
            official_split='train',wall_s=time.monotonic()-started))
    except BaseException as exc:
        write(out/'failure.json', dict(status='PARKED_DIAGNOSE_PRESERVE_COMPLETED_STAGES',
            stage_receipts=receipts,error_type=type(exc).__name__,metric_calls=0,training=False))
        raise RuntimeError('Extension render failed; retain partial stages and diagnose') from None


if __name__ == '__main__':
    run_stage(read(sys.argv[1]), sys.argv[2])
