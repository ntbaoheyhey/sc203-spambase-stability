"""Diagnose original mounted metadata names only; never copy audio or score."""
import hashlib
import json
from pathlib import Path


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def inspect(job, input_root):
    candidates = [p for p in Path(input_root).rglob('codec/result.json')
                  if sha(p) == job['original_result']['sha256']]
    if len(candidates) != 1:
        return dict(name=job['name'], status='UNRESOLVED_SUMMARY_IDENTITY', candidates=len(candidates))
    root = candidates[0].parent.parent
    expected = {row['path'] for row in job['files']}
    actual = {p.relative_to(root).as_posix() for p in root.rglob('*')
              if p.is_file() and p.suffix in {'.json', '.jsonl', '.txt', '.log'}}
    return dict(name=job['name'], status='ORIGINAL_MOUNT_INVENTORY_DIAGNOSIS',
        original_ref=job['ref'], original_kernel_id=job['kernel_id'], original_version=job['version'],
        original_result_sha256=sha(candidates[0]), expected_files=len(expected), mounted_files=len(actual),
        missing=sorted(expected-actual), extra=sorted(actual-expected), exact_match=expected == actual)


def main(spec, input_root='/kaggle/input', output='codec-metadata-inventory'):
    assert spec['purpose'] == 'DIAGNOSE_METADATA_MOUNT_INVENTORY_ONLY' and spec['gpu'] is False
    root = Path(output); root.mkdir(exist_ok=False)
    results = []
    for job in spec['jobs']:
        assert not Path('STOP').exists()
        result = inspect(job, input_root)
        with (root/(job['name']+'.json')).open('x') as stream:
            json.dump(result, stream, indent=2)
        results.append(result)
        print(json.dumps(dict(name=job['name'], status=result['status'],
            missing=len(result.get('missing', [])), extra=len(result.get('extra', [])))), flush=True)
    with (root/'result.json').open('x') as stream:
        json.dump(dict(status='METADATA_INVENTORY_DIAGNOSED', jobs=results, metric_calls=0,
            model_calls=0, audio_files_copied=0, gpu_hours=0, selection=False), stream, indent=2)


if __name__ == '__main__':
    import tempfile
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory); (root/'codec').mkdir()
        summary = root/'codec/result.json'; summary.write_text('{}')
        (root/'extra.json').write_text('{}')
        job = dict(name='synthetic', ref='synthetic/source', kernel_id=1, version=1,
            original_result={'sha256': sha(summary)},
            files=[{'path':'codec/result.json'}, {'path':'missing.json'}])
        value = inspect(job, root)
        assert value['missing'] == ['missing.json'] and value['extra'] == ['extra.json']
    print('Synthetic inventory diagnosis PASS; no real data or metric calls')
