"""Verify original expanded metadata in a private CPU mount, no science calls."""
import io
import json
from pathlib import Path
import time
import unittest

from stage_original_metadata_v22 import sha
from stage_expanded_metadata_v22 import restore_expanded


def main(spec):
    started = time.monotonic()
    for name, wanted in spec['source_hashes'].items():
        assert sha(name) == wanted, 'Changed transport source'
    runtime = json.loads(Path('offline-bootstrap/result.json').read_text())
    assert runtime['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP' and runtime['target_account'] == spec['account']
    output = Path('expanded-metadata-bootstrap'); output.mkdir(exist_ok=False)
    log = io.StringIO()
    suite = unittest.TestLoader().loadTestsFromName('test_stage_expanded_metadata_v22')
    tested = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
    (output/'tests.log').write_text(log.getvalue())
    assert tested.wasSuccessful() and tested.testsRun == 6, 'Preserve failed transport tests'
    wanted = spec['members_pin']
    candidates = [p for p in Path('/kaggle/input').rglob('members.json') if sha(p) == wanted['sha256']]
    assert len(candidates) == 1, 'Missing or ambiguous original metadata mount'
    listing = candidates[0]
    source = listing.parent/'blend-original-metadata-v22'
    first = restore_expanded(source, listing, wanted, Path('.'))
    listing_body = json.loads(listing.read_text())
    mtimes = {p['path']: Path(p['path']).stat().st_mtime_ns for p in listing_body['files']}
    reused = restore_expanded(source, listing, wanted, Path('.'))
    assert first['files'] == first['created'] == reused['reused'] == spec['expected_files']
    assert first['reused'] == reused['created'] == 0
    assert mtimes == {name: Path(name).stat().st_mtime_ns for name in mtimes}
    record = dict(status='PASS_PINNED_EXPANDED_ORIGINAL_METADATA', account=spec['account'],
        dataset=spec['dataset'], version=1, tests=tested.testsRun, source_hashes=spec['source_hashes'],
        members_sha256=wanted['sha256'], first=first, second=reused, modification_times_preserved=True,
        runtime=runtime['runtime'], runtime_receipt_sha256=sha('offline-bootstrap/result.json'),
        scientific_metric_calls=0, audio_files=0, model_files=0, gpu_hours=0,
        wall_seconds=time.monotonic()-started)
    (output/'result.json').write_text(json.dumps(record, indent=2)+'\n')
    print(json.dumps(dict(status=record['status'], files=first['files'], tests=tested.testsRun)), flush=True)
