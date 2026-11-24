"""Publish tested prospective extraction without touching real audio or jobs."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, reenter, sha, utc

docs = reenter()
dest = Path('outputs/v16_20261108T162135Z/v21/fgd-train-audio-preparation-v1')
dest.mkdir(exist_ok=False)
copies = [('fgd_train_audio.py', 'src/sonic_panel/fgd_train_audio.py'),
          ('test_fgd_train_audio.py', 'tests/v21/test_fgd_train_audio.py')]
for name, target in copies:
    source = Path('.qa/v21/scripts')/name
    assert not Path(target).exists()
    subprocess.run(['python3','-m','py_compile',str(source)],check=True)
    shutil.copyfile(source, target)
    shutil.copyfile(source, dest/name)
with (dest/'tests.log').open('x') as stream:
    result = subprocess.run(['.qa/v14-device/bin/python', '.qa/v21/scripts/test_fgd_train_audio.py'],
        env=dict(os.environ, PYTHONPATH='src'), stdout=stream, stderr=subprocess.STDOUT)
assert result.returncode == 0, 'Preserve test evidence and repair locally before publication'
record = dict(utc=utc(), status='PREPARED_GATED_TRAIN_AUDIO_EXTRACTION', documents=docs,
    files={target:sha(target) for _, target in copies}, tests=9,
    test_log_sha256=sha(dest/'tests.log'), scientific_gate_opened=False,
    audio_downloads=0, model_calls=0, metric_calls=0, gpu_hours=0,
    local_fixture_correction='Resolved macOS temporary root alias before validating symlink rejection; original integrity guard unchanged.',
    next_requirements=['whole new shard staging with provenance', 'frozen clean-latent encoding',
                       'remote pinned-runtime validation', 'immutable launch bindings and measured feasibility'])
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
with Path('docs/v21/FGD_DESIGN.md').open('a') as stream:
    stream.write('\n## '+utc()+' — prospective original train-audio extraction\n\n'
        'The extraction module consumes the frozen train-cache partition resolver, verifies every staged whole shard before reading audio, '
        'and preserves original read-only mounts. Reused shards cannot be reassigned to a new download. All seven variants retain original FLAC bytes and '
        'decoded first-seen receipts; inconsistent clean targets, mixed splits, altered metadata, changed hashes, unsafe paths and invalid audio are rejected. '
        'Nine synthetic tests pass in the package layout, including preservation of completed receipts after a partial failure and refusal to overwrite an existing output. '
        'No real audio/model/metric/network/GPU call occurred. This prepares extraction only: new shard staging, clean-latent encoding, remote runtime validation, '
        'measured feasibility and immutable launch bindings remain necessary, and Phase R still gates execution. Evidence: `'+str(dest/'receipt.json')+'`.\n')
progress('RESULT 5e/train-cache extraction: nine synthetic boundary tests PASS; no real dataset/model/metric/transfer/GPU, original shard ownership and scientific gates preserved; evidence='+str(dest/'receipt.json'))
checkpoint('v21 prepare verified train audio extraction',
    'Collect remaining original ablation/codec metadata archives and run complete-support Phase R closure; continue gated clean-latent cache preparation while original baseline owners run.',
    [dest,*[target for _,target in copies],'docs/v21/FGD_DESIGN.md'])
print(json.dumps(record),flush=True)
