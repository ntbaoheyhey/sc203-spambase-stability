"""Validate a unique new-source owner before the unchanged causal score core."""
import collections
import hashlib
import json
from pathlib import Path


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(8*1024*1024), b''):
            digest.update(block)
    return digest.hexdigest()


def validate_support(spec, manifest):
    assert manifest['official_split'] == 'train'
    assert len(manifest['sources']) == len(set(manifest['sources'])) == 60
    selected = spec['source_partition']['sources']
    assert selected and len(selected) == len(set(selected)) and len(selected) <= 5
    assert set(selected) <= set(manifest['sources'])
    assert not set(selected) & set(spec['initial_sources'])
    expected = [r for r in manifest['rows'] if r['source_id'] in selected]
    assert spec['rows'] == expected
    assert len(expected) == len({r['id'] for r in expected}) == 7*len(selected)
    assert set(collections.Counter(r['source_id'] for r in expected).values()) == {7}
    assert all(r['official_split'] == 'train' and r['role'] == 'dev-extension' for r in expected)
    assert spec['supplement_scope'] == 'INITIAL_40_ONLY'
    assert spec['training'] is False and spec['fresh_test'] is False
    return set(selected)


def validate_summary(value, pin, selected, manifest_sha256):
    assert value['status'] == pin['status']
    assert value['official_split'] == 'train'
    assert value['manifest_sha256'] == manifest_sha256
    assert selected <= set(value['source_ids'])
    assert len(value['source_ids']) == len(set(value['source_ids'])) == 10
    if pin['kind'] == 'audio':
        assert value['expected'] == value['completed'] == 70
        assert value['metric_calls'] == 0
    else:
        assert value['mode'] == pin['kind']
        assert value['metric_calls'] == value['model_downloads'] == 0
        assert value['training'] is False and value['sources'] == 10
        assert {r['stage'] for r in value['stages']} == ({'vs','ablation'} if pin['kind'] == 'gpu' else {'codec','ms'})


def main(spec):
    assert sha('extension-manifest.json') == spec['manifest_sha256']
    manifest = json.loads(Path('extension-manifest.json').read_text())
    selected = validate_support(spec, manifest)
    assert {p:sha(p) for p in spec['source_hashes']} == spec['source_hashes']
    assert len(spec['input_results']) == 3
    assert {pin['kind'] for pin in spec['input_results']} == {'audio','cpu','gpu'}
    for pin in spec['input_results']:
        paths = [p for p in Path('/kaggle/input').rglob(pin['pattern']) if sha(p) == pin['sha256']]
        assert len(paths) == 1, 'Exactly one pinned complete original result required'
        path = paths[0]
        value = json.loads(path.read_text())
        validate_summary(value, pin, selected, spec['manifest_sha256'])
        if pin['kind'] != 'audio':
            for stage in value['stages']:
                assert sha(path.parent.parent/stage['path']) == stage['sha256']
    from extension_ablation_score import main as score
    score(spec)


if __name__ == '__main__':
    raise SystemExit('Call only from a committed original-owner bundle')
