"""Publish the new metadata staging adapter and its synthetic integrity proof."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
sys.path.insert(0, 'scripts/v21')
from phase_r_step import reenter, progress, checkpoint, sha, utc

reenter()
dest = Path('outputs/v16_20261108T162135Z/v21/fgd-evidence-stage-preparation-v1')
source = Path('src/sonic_panel/fgd_evidence_stage.py')
test = Path('tests/v21/test_fgd_evidence_stage.py')
assert not dest.exists() and not source.exists() and not test.exists()
dest.mkdir()
shutil.copyfile('.qa/v21/scripts/fgd_evidence_stage.py', source)
test.write_text(Path('.qa/v21/scripts/test_fgd_evidence_stage.py').read_text().replace(
    'from fgd_evidence_stage import ', 'from sonic_panel.fgd_evidence_stage import '))
subprocess.run(['python3','-m','py_compile',str(source),str(test)],check=True)
with (dest/'tests.log').open('x') as stream:
    tested = subprocess.run(['.qa/v14-device/bin/python','-m','unittest','discover',
        '-s','tests/v21','-p','test_fgd_evidence_stage.py','-v'],
        env=dict(os.environ,PYTHONPATH='src'),stdout=stream,stderr=subprocess.STDOUT)
assert tested.returncode == 0, 'Preserve and diagnose original synthetic test evidence'
for path in [source,test,Path(__file__)]: shutil.copyfile(path,dest/path.name)
record = dict(utc=utc(),status='PREPARED_METADATA_STAGING_NOT_LAUNCHED',tests=8,
    source_sha256=sha(source),test_sha256=sha(test),test_log_sha256=sha(dest/'tests.log'),
    metric_calls=0,model_calls=0,audio_files=0,gpu_hours=0,scientific_gate_opened=False,
    remaining='Bind committed embedded metadata and original mounted results in a new immutable launch plan; actual remote staging and Phase R/F0 gates remain required')
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
with Path('docs/v21/FGD_DESIGN.md').open('a') as stream:
    stream.write('\n## '+record['utc']+' — original logical evidence staging\n\n'
        'The prepared staging adapter addresses the differing local receipt paths and Kaggle mount paths. '
        'A committed future plan embeds original collection/config receipts and identifies each mounted '
        'result by its existing hash. Every collected metadata member is verified before any staging write, '
        'then copied byte-for-byte to its original logical path. Existing identical files are reused without '
        'rewriting; changed evidence, duplicate owners, ambiguous mounts, traversal, symlinks and audio '
        'members are refused. Eight synthetic tests pass in the published package layout. No actual '
        'dataset, metric, model or remote job was used, and this module does not open scientific gates. '
        'The prior 98-test runtime receipt is unchanged and does not certify this newly added module. '
        'Actual launch binding and remote staging verification remain required. Evidence: `'+str(dest/'receipt.json')+'`.\n')
progress('RESULT 5e/F0 metadata staging preparation: eight synthetic integrity tests PASS; byte-identical original seals/paths preserved, no real data or remote action. Evidence='+str(dest/'receipt.json'))
checkpoint('v21 prepare byte-verified F0 metadata mount staging',
    'Collect the original metadata inventory diagnosis and resume exact codec transport after diagnosis; monitor original ablation and baseline jobs.',
    [dest,source,test,'docs/v21/FGD_DESIGN.md'])
print(json.dumps(record),flush=True)
