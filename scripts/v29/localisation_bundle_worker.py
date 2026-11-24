"""Bundle scalar result JSONs without recomputation, on their existing owner."""
import json
from pathlib import Path
import shutil
import time
from localisation_metric_helpers import sha, mounted, write_json


def main(spec):
    assert Path('/kaggle/input').is_dir()
    start = time.perf_counter()
    for name, digest in spec['source_hashes'].items():
        assert sha(name) == digest
    assert 1 <= len(spec['parts']) <= 15
    assert isinstance(spec['account'], str) and spec['account']
    out = Path('v29-localisation-bundle'); out.mkdir(exist_ok=False)
    records = []
    for pin in spec['parts']:
        assert pin['kernel_ref'].startswith(spec['account'] + '/sc203-v29-test-')
        source = mounted('v29-localisation-' + pin['kind'] + '/result.json', pin['sha256'])
        result = json.loads(source.read_text())
        assert result['source_ids'] == pin['source_ids']
        assert result['status'] == 'COMPLETE_V29_LOCALISATION_' + pin['kind'].upper()
        for key in ['cohort_sha256', 'selection_sha256', 'prereg_sha256']:
            assert result[key] == spec[key]
        rel = Path('parts') / pin['kernel_ref'].split('/')[1] / 'result.json'
        target = out / rel; target.parent.mkdir(parents=True)
        shutil.copyfile(source, target); assert sha(target) == pin['sha256']
        records.append(dict(**pin, path=str(rel)))
    write_json(out/'result.json', dict(status='COMPLETE_V29_LOCALISATION_BUNDLE',
        parts=records, source_ids=spec['source_ids'], n_sources=len(spec['source_ids']),
        source_hashes=spec['source_hashes'], cohort_sha256=spec['cohort_sha256'],
        selection_sha256=spec['selection_sha256'], prereg_sha256=spec['prereg_sha256'],
        byte_copy_only=True, cross_account_transport=False, test_outside_subset_accessed=False,
        model_calls=0, metric_calls=0, bootstrap_calls=0, wall_s=time.perf_counter()-start))


if __name__ == '__main__':
    raise RuntimeError('Use committed package')
