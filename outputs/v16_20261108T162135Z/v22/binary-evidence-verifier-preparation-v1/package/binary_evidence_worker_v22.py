"""Verify exact metadata container bytes using only the Python standard library."""
import io
import json
from pathlib import Path
import platform
import time
import unittest

from stage_original_metadata_v22 import restore, sha


def stage_binary(spec, input_root=Path('/kaggle/input'), output_root=Path('.')):
    staged = {}
    pins = {p['name']: p for p in spec['files']}
    for label, archive_name, listing_name in (
        ('baseline', 'baseline-original-metadata.bin', 'baseline-members.json'),
        ('f0', 'f0-gate-evidence.bin', 'f0-members.json'),
    ):
        ap, lp = pins[archive_name], pins[listing_name]
        candidates = [p for p in Path(input_root).rglob(archive_name)
            if p.is_file() and p.stat().st_size == ap['bytes'] and sha(p) == ap['sha256']]
        if len(candidates) != 1:
            raise ValueError('Missing or ambiguous pinned binary evidence archive')
        archive = candidates[0]
        listing = archive.parent/listing_name
        staged[label] = restore(archive, ap, listing, lp, output_root)
    return staged


def main(spec):
    started = time.monotonic()
    for name, wanted in spec['source_hashes'].items():
        if sha(name) != wanted:
            raise ValueError('Changed transport implementation')
    output = Path('binary-evidence-bootstrap')
    output.mkdir(exist_ok=False)
    log = io.StringIO()
    suite = unittest.TestLoader().loadTestsFromName('test_stage_original_metadata_v22')
    tested = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
    (output/'tests.log').write_text(log.getvalue())
    if not tested.wasSuccessful() or tested.testsRun != 6:
        raise ValueError('Transport integrity tests failed; preserve evidence')
    first = stage_binary(spec)
    second = stage_binary(spec)
    for label, item in first.items():
        if item['files'] != spec['expected_files'][label] or second[label]['created'] != 0:
            raise ValueError('Original metadata support or replay changed')
    result = dict(status='PASS_PINNED_BINARY_EVIDENCE', dataset=spec['dataset'], version=1,
        account=spec['account'], source_hashes=spec['source_hashes'], files=spec['files'],
        first=first, second=second, tests=tested.testsRun, runtime=platform.python_version(),
        scientific_runtime='not invoked; transport uses standard library only',
        metric_calls=0, model_calls=0, audio_files=0, gpu_hours=0,
        wall_seconds=time.monotonic()-started)
    (output/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(dict(status=result['status'], files=sum(p['files'] for p in first.values()))), flush=True)
