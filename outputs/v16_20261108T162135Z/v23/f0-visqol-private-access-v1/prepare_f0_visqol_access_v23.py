"""Diagnose a private-input denial and prepare the existing approved viewers."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, reenter, read, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
score = base/'v20b/dft-f0-score-15-v23'
spec = read(score/'spec.json')
original = base/'v23/final-score-access/2026-11-12T001250.799710+0000'
assert not (score/'submission-intent.json').exists()
assert not (original/'receipt.json').exists()
transports = sorted((original/'transport').glob('http-*.json'))
events = sorted((read(p) for p in transports), key=lambda row: row['utc'])
kernel_events = [row for row in events if row['endpoint'].endswith('/GetKernel')]
assert [row['http_status'] for row in kernel_events] == [200, 200, 403]
assert spec['account'] == 'cementtttt' and len(spec['kernels']) == 3
source = spec['kernels'][2]
assert source == 'lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110'
progress('PRE-STEP v23/F0 ViSQOL private-input diagnosis: authority=W.6/5b/5e and existing private SC203 sharing; duplicate check=403 occurred before submission, original transport retained; account=none/GPU=0. Prepare exact existing ViSQOL notebook viewers only, then verify recipients before any unique scorer submit.')
dest = base/'v23/f0-visqol-private-access-v1'
dest.mkdir(parents=True, exist_ok=False)
recipients = ['aajayagh', 'sirvesta128', 'mnhcutephoomaique', 'vientaifjs',
              'tietietie', 'cementtttt', 'tnpham1710']
plan = dict(jobs=[dict(account=account, source_refs=[source]) for account in recipients],
            private_only=True, purpose='Pinned original ViSQOL executable for unique F0 train-dev scorers')
(dest/'access-plan.json').write_text(json.dumps(plan, indent=2)+'\n')
controller = Path('.qa/v21/scripts/advance_one_score_current_v23.py')
original_controller = controller.read_text()
assert original_controller.count("'.qa/v21/scripts/verify_final_score_inputs_v23.py'") == 1
(dest/'original_advance_one_score_current_v23.py').write_text(original_controller)
controller.write_text(original_controller.replace("'.qa/v21/scripts/verify_final_score_inputs_v23.py'",
    "'.qa/v21/scripts/verify_prepared_inputs_r2_v23.py'"))
subprocess.run(['python3', '-m', 'py_compile', str(controller)], check=True)
shutil.copyfile(controller, dest/controller.name)
log = Path('.qa/v21/scripts/dft-f0-score-15-v23-access-20261112T001124177216Z.log')
(dest/'original-probe.redacted.log').write_text(log.read_text().replace(str(Path.home()), '<HOME>'))
record = dict(utc=utc(), status='DIAGNOSED_PRIVATE_VISQOL_READ_DENIAL_BEFORE_SCORE', documents=documents,
    score=str(score), denied_ref=source, account=spec['account'],
    original_transport=[dict(path=str(p), sha256=sha(p)) for p in transports],
    prior_successful_dependencies=spec['kernels'][:2],
    local_handler='Use already-existing BaseException-aware r2 verifier; preserve incomplete original observation.',
    plan=dict(path=str(dest/'access-plan.json'), sha256=sha(dest/'access-plan.json')),
    remote_attempts=1, score_submissions=0, metric_calls=0, gpu_hours=0,
    next='Merge approved private viewers on this exact original notebook and verify recipients; no public access or version change.')
(dest/'receipt.json').write_text(json.dumps(record, indent=2)+'\n')
shutil.copyfile(__file__, dest/Path(__file__).name)
blocked = Path('docs/v21/BLOCKED.md')
with blocked.open('a') as stream:
    stream.write('\n## '+utc()+' — F0 scorer ViSQOL private input\n\n'
        '- Item: cementtttt cannot read the original ViSQOL notebook (HTTP403); no score job submitted.\n'
        '- Evidence: `'+str(dest/'receipt.json')+'`.\n'
        '- Attempts: one recipient metadata probe, zero metric calls.\n'
        '- Next: preserve owner/version and merge only approved SC203 Viewer grants, then verify recipients.\n'
        '- User decision: none within existing private sharing authority.\n')
progress('RESULT v23/F0 ViSQOL access diagnosis: exact third dependency denied, two earlier mounts verified; evidence='+str(dest/'receipt.json'))
checkpoint('v23 prepare exact private ViSQOL access for F0 scorers',
    'Apply and read back the existing ViSQOL notebook private viewers; verify each prepared scorer before one submission. Preserve running jobs and all sealed results.',
    [dest, original, blocked])
print(json.dumps(dict(status=record['status'], plan=str(dest/'access-plan.json'))), flush=True)
