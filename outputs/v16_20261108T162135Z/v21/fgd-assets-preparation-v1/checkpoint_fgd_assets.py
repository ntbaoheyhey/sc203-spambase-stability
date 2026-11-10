"""Archive synthetic F0 mounted-asset preflight preparation, without a launch."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import reenter, progress, checkpoint, sha, utc

reenter()
dest = Path('outputs/v16_20261108T162135Z/v21/fgd-assets-preparation-v1')
dest.mkdir(exist_ok=False)
source = Path('src/sonic_panel/fgd_f0_assets.py')
test = Path('tests/v21/test_fgd_f0_assets.py')
assert not source.exists() and not test.exists()
shutil.copyfile('.qa/v21/scripts/fgd_f0_assets.py', source)
test.write_text(Path('.qa/v21/scripts/test_fgd_f0_assets.py').read_text()
    .replace('from fgd_f0_assets import ', 'from sonic_panel.fgd_f0_assets import ')
    .replace("patch('fgd_f0_assets.", "patch('sonic_panel.fgd_f0_assets."))
subprocess.run(['python3', '-m', 'py_compile', str(source), str(test)], check=True)
with (dest/'tests.log').open('x') as stream:
    result = subprocess.run(['.qa/v14-device/bin/python', '-m', 'unittest', 'discover', '-s', 'tests/v21',
        '-p', 'test_fgd_f0_assets.py', '-v'], env=dict(os.environ, PYTHONPATH='src:scripts/v20'),
        stdout=stream, stderr=subprocess.STDOUT)
assert result.returncode == 0, 'Inspect original test log before local repair'
for path in (source, test, Path(__file__)):
    shutil.copyfile(path, dest/path.name)
receipt = dict(utc=utc(), status='PREPARED_ELEVEN_SYNTHETIC_F0_MOUNT_TESTS_PASS', tests=11,
    implementation_sha256=sha(source), test_sha256=sha(test), log_sha256=sha(dest/'tests.log'),
    real_audio_used=False, real_latents_used=False, audio_downloads=0, model_calls=0,
    metric_calls=0, gpu_hours=0, scientific_gate_opened=False,
    remaining='Guarded render/scoring integration, actual mounted-byte/runtime checks and quota/device feasibility still required')
(dest/'receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
with Path('docs/v21/FGD_DESIGN.md').open('a') as stream:
    stream.write('\n## '+utc()+' — original mounted dev audio and clean-latent reuse\n\n'
        'The prospective F0 asset preflight verifies the causal/checkpoint bindings before accessing mounted audio, '
        'then checks original whole-source owners, train-only stored-shard SHA256/size, metadata/revision, '
        'per-clip first-seen identities and the original float32 EC/Cv receipts. No clean latent is recomputed. '
        'At use, it rechecks the source evidence and decoded FLAC identity, requires the original PCM16 export, '
        'matches the cropped clean WAV hash to the inherited metric reference, and refuses the lossy float16 EC copy. '
        'Eleven synthetic tests pass, including shard corruption/mixed splits, partial or duplicate owners, '
        'path traversal, changed audio on reuse, a mismatched Cv/reference and wrong latent precision. '
        'All audio and latents in these tests were synthetic; no real F0 data, model inference, metric or GPU was used. '
        'Actual mounted execution, remote runtime tests, render/scoring integration and device/quota feasibility remain required. '
        'Evidence: `'+str(dest/'receipt.json')+'`.\n')
progress('RESULT 5e/F0 mounted reuse preparation: eleven synthetic asset-integrity tests PASS; original EC/Cv reuse only, zero real data/inference/metrics/GPU. Evidence='+str(dest/'receipt.json'))
checkpoint('v21 prepare original F0 mounted audio and latent verification',
    'Continue original Phase R polls and sole collectors; finish the two baseline dev4 owners after their original generation receipt is available, and prepare gated F0 render/scoring integration.',
    [dest, source, test, 'docs/v21/FGD_DESIGN.md'])
print(json.dumps(dict(status=receipt['status'], tests=11, evidence=str(dest/'receipt.json'))), flush=True)
