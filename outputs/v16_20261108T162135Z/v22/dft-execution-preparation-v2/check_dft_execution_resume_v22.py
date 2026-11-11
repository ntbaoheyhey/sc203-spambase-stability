"""Resume inherited DFT integration with synthetic CPU checks only."""
import io
import json
from pathlib import Path
import sys
import unittest

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'src', 'tests/v21', 'tests/v22']
from phase_r_step import reenter, progress, read, sha, utc

reenter()
progress('PRE-STEP v22/resume inherited DFT mount and scoring integration: authority=single v22 entry and section 5e; duplicate check=original paired bootstrap collected, inherited source/tests present and no DFT training/render/score identity; account=none/quota=0 GPU. Verify original CPU receipt and run synthetic integration and shared-asset regression tests only; no scientific metrics or real audio.')
base = Path('outputs/v16_20261108T162135Z')
owner = base/'v20b/bootstrap-paired-f0-v22'
collection = read(owner/'metadata-collection.json')
assert collection['status'] == 'COMPLETE'
for pin in collection['files']:
    assert sha(pin['path']) == pin['sha256'] and Path(pin['path']).stat().st_size == pin['bytes']
receipt = owner/'collected/paired-f0-bootstrap/result.json'
remote = read(receipt)
assert remote['status'] == 'PASS_SYNTHETIC_PAIRED_F0_CONTRACTS'
assert remote['tests'] == 29 and remote['failures'] == remote['errors'] == 0
assert remote['scientific_metric_calls'] == remote['new_gpu_hours'] == 0
assert remote['source_hashes'] == read(owner/'inputs.json')['source_hashes']
dest = base/'v22/dft-execution-local-checks'/utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
import torch
torch.set_num_threads(2)
suite = unittest.TestLoader().loadTestsFromNames([
    'test_dft_f0_execution', 'test_fgd_f0_assets', 'test_fgd_f0_render',
    'test_fgd_f0_scoring', 'test_dft_f0',
])
log = io.StringIO()
result = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
(dest/'tests.redacted.log').write_text(log.getvalue().replace(str(Path.home()), '<HOME>'))
record = dict(utc=utc(), status='PASS' if result.wasSuccessful() else 'FAIL_LOCAL_SYNTHETIC',
    tests=result.testsRun, failures=len(result.failures), errors=len(result.errors),
    paired_runtime=dict(path=str(receipt), sha256=sha(receipt), tests=29),
    sources={p:sha(p) for p in ('src/sonic_panel/dft_f0_execution.py',
        'src/sonic_panel/fgd_f0_assets.py', 'tests/v22/test_dft_f0_execution.py')},
    scientific_metric_calls=0, real_audio_used=False, gpu_hours=0,
    test_log_sha256=sha(dest/'tests.redacted.log'))
(dest/'receipt.json').write_text(json.dumps(record, indent=2)+'\n')
print(json.dumps(dict(status=record['status'], tests=result.testsRun, evidence=str(dest))), flush=True)
if not result.wasSuccessful():
    print(log.getvalue().replace(str(Path.home()), '<HOME>'))
    raise SystemExit(1)
