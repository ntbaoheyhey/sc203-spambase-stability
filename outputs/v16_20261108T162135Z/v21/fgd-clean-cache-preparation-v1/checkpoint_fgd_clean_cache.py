"""Record the prospective frozen-clean-cache module and synthetic evidence."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
sys.path.insert(0,'scripts/v21')
from phase_r_step import checkpoint, progress, reenter, sha, utc

docs = reenter()
dest = Path('outputs/v16_20261108T162135Z/v21/fgd-clean-cache-preparation-v1')
dest.mkdir(exist_ok=False)
copies = [('fgd_clean_cache.py','src/sonic_panel/fgd_clean_cache.py'),
          ('test_fgd_clean_cache.py','tests/v21/test_fgd_clean_cache.py')]
for name,target in copies:
    source = Path('.qa/v21/scripts')/name
    assert not Path(target).exists()
    subprocess.run(['python3','-m','py_compile',str(source)],check=True)
    shutil.copyfile(source,target)
    shutil.copyfile(source,dest/name)
with (dest/'tests.log').open('x') as stream:
    result = subprocess.run(['.qa/v14-device/bin/python','.qa/v21/scripts/test_fgd_clean_cache.py'],
        env=dict(os.environ,PYTHONPATH='src'),stdout=stream,stderr=subprocess.STDOUT)
assert result.returncode == 0, 'Preserve evidence; repair local tests before publication'
record = dict(utc=utc(),status='PREPARED_GATED_FROZEN_CLEAN_CACHE',documents=docs,
    files={target:sha(target) for _,target in copies},tests=8,test_log_sha256=sha(dest/'tests.log'),
    real_audio_accessed=False,real_model_calls=0,metric_calls=0,gpu_hours=0,
    scientific_gate_opened=False,launch_ready=False,
    remaining=['immutable frozen Oobleck callback/runtime binding','measured complete-session feasibility',
               'fresh allowed-account quota','remote synthetic runtime validation','all-partition cache consolidation'])
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
with Path('docs/v21/FGD_DESIGN.md').open('a') as stream:
    stream.write('\n## '+utc()+' — prospective frozen clean-latent cache\n\n'
        'The cache builder verifies the full 570-source train manifest, a complete extracted partition, '
        'original FLAC/first-seen/shard receipts and frozen Oobleck asset identities before its encoder callback. '
        'Each source is encoded once from original decoded C and all seven variants share its float32 EC identity. '
        'The original dev baseline EC remains unchanged and will be reused for dev evaluation. '
        'Eight synthetic tests pass: closed gates, altered model/audio, missing variants, inconsistent clean identity, '
        'invalid latent dtype and existing output all prevent unsafe continuation. '
        'Partial evidence is retained. No real model/audio/metric/GPU was used. '
        'A frozen mode callback with actual runtime/device/session/quota evidence, remote validation and complete-cache consolidation '
        'are still required before use; this module does not make F0 launch-ready. Evidence: `'+str(dest/'receipt.json')+'`.\n')
progress('RESULT 5e/frozen clean cache preparation: eight synthetic tests PASS; one latent per source, original evidence retained, zero real model/audio/metric/GPU; evidence='+str(dest/'receipt.json'))
checkpoint('v21 prepare frozen clean latent cache construction',
    'Collect the last original ablation metadata owner, run the audited single Phase R analysis/report, and continue codec/baseline collections; FGD remains gated.',
    [dest,*[target for _,target in copies],'docs/v21/FGD_DESIGN.md'])
print(json.dumps(record),flush=True)
