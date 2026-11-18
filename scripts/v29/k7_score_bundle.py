"""Copy pinned score bytes on their Kaggle owner; no numerical processing."""
import hashlib
import json
from pathlib import Path
import shutil
import time


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def safe_relative(name):
    path = Path(name)
    assert not path.is_absolute() and '..' not in path.parts
    return path


def main(spec):
    assert Path('/kaggle/input').is_dir()
    started = time.perf_counter()
    assert len(spec['parts']) == 16
    assert [p['source_id'] for p in spec['parts']] == spec['source_ids']
    assert len(set(spec['source_ids'])) == 16
    candidates = {}
    for path in Path('/kaggle/input').rglob('stitch-score/result.json'):
        candidates.setdefault(sha(path), []).append(path)
    records = []
    for pin in spec['parts']:
        assert pin['ref'].startswith(spec['account'] + '/sc203-')
        hits = candidates.get(pin['sha256'], [])
        assert len(hits) == 1
        source = hits[0]
        result = json.loads(source.read_text())
        assert result['status'] == 'COMPLETE_K7_PAIRED_SCORE_PART'
        assert result['source_ids'] == [pin['source_id']]
        assert result['cohort_sha256'] == spec['cohort_sha256']
        assert result['scoring_profile'] == 'decision'
        assert result['arms'] == pin['arms']
        assert result['evaluator_binding'] == spec['evaluator_binding']
        assert sha(source.parent / 'runtime.json') == pin['runtime_sha256']
        destination = Path('score-payload') / pin['ref'].split('/')[1] / 'stitch-score'
        destination.mkdir(parents=True, exist_ok=False)
        entries = [dict(path='result.json', sha256=pin['sha256'], bytes=source.stat().st_size), *result['files']]
        assert len({p['path'] for p in entries}) == len(entries)
        assert any(p['path'] == 'runtime.json' and p['sha256'] == pin['runtime_sha256'] for p in entries)
        copied = []
        for entry in entries:
            rel = safe_relative(entry['path'])
            original, target = source.parent / rel, destination / rel
            assert original.is_file() and sha(original) == entry['sha256']
            assert original.stat().st_size == entry['bytes']
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(original, target)
            assert sha(target) == entry['sha256'] and target.stat().st_size == entry['bytes']
            copied.append(dict(path=str(target), original_path=entry['path'],
                               sha256=entry['sha256'], bytes=entry['bytes']))
        records.append(dict(**pin, files=copied))
    out = Path('k7-score-bundle'); out.mkdir()
    result = dict(status='COMPLETE_K7_SAME_OWNER_SCORE_BUNDLE', owner=spec['account'],
                  source_ids=spec['source_ids'], cohort_sha256=spec['cohort_sha256'],
                  evaluator_binding=spec['evaluator_binding'], parts=records,
                  score_source_hashes=spec['score_source_hashes'],
                  byte_copy_only=True, cross_account_transport=False,
                  model_calls=0, metric_calls=0, bootstrap_calls=0,
                  wall_s=time.perf_counter()-started, gpu_h=0,
                  official_split='train', fresh_test_accessed=False)
    (out / 'result.json').write_text(json.dumps(result, indent=2) + '\n')


def verify_mounts(spec):
    """Rehash remote bundle payloads before the unmodified aggregate worker."""
    assert len(spec['score_bundles']) == 4
    candidates = {}
    for path in Path('/kaggle/input').rglob('k7-score-bundle/result.json'):
        candidates.setdefault(sha(path), []).append(path)
    seen = []
    expected = {p['ref']: p for p in spec['parts']}
    for pin in spec['score_bundles']:
        assert pin['ref'].startswith(spec['account'] + '/sc203-')
        hits = candidates.get(pin['sha256'], [])
        assert len(hits) == 1
        path = hits[0]; base = path.parent.parent
        result = json.loads(path.read_text())
        assert result['status'] == 'COMPLETE_K7_SAME_OWNER_SCORE_BUNDLE'
        assert result['owner'] == spec['account'] == spec['pilot_owner']
        assert result['source_ids'] == pin['source_ids']
        assert result['score_source_hashes'] == spec['score_source_hashes']
        assert result['cohort_sha256'] == spec['cohort_sha256']
        assert result['evaluator_binding'] == spec['evaluator_binding']
        assert result['byte_copy_only'] and result['cross_account_transport'] is False
        assert result['model_calls'] == result['metric_calls'] == result['bootstrap_calls'] == 0
        for part in result['parts']:
            assert {k: part[k] for k in expected[part['ref']]} == expected[part['ref']]
            seen.append(part['source_id'])
            for entry in part['files']:
                file = base / safe_relative(entry['path'])
                assert sha(file) == entry['sha256'] and file.stat().st_size == entry['bytes']
    assert seen == spec['cohort']['source_ids'] and len(set(seen)) == 64
    print('K7_SAME_OWNER_BUNDLES_VERIFIED', len(seen), flush=True)
