"""Resume original failed pilots and the already-prepared CPU alternative."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, sha, utc


def main():
    documents = reenter()
    root = Path('outputs/v16_20261108T162135Z')
    base = root / 'v20b'
    doc = Path('docs/v22/RECONCILE_v22.md')
    table = '\n'.join(line for line in doc.read_text().rsplit('## ', 1)[1].splitlines() if line.startswith('|'))
    assert table.count('\n') >= 25
    progress('PRE-STEP v22/D-0 CPU continuation: authority=v22 D-0 and 5b/5e; '
             'duplicate check=committed original identities, latest reconciliation table, diagnosis and private-input receipts; '
             'account=none/GPU=0. Preserve both terminal CUDA pilots, original Pareto owner and all seals; '
             'continue the already-prepared CPU profile without repeating authorization or science.')
    dest = root / 'v22/session-reentry' / utc().replace(':', '')
    dest.mkdir(parents=True, exist_ok=False)
    evidence = {}

    def pin(path):
        path = Path(path)
        assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
        evidence[str(path)] = sha(path)
        return dict(path=str(path), sha256=sha(path))

    for item in set(re.findall(r'`([^`]+)`', table)):
        pin(item)
    assert Path('docs/v20/AUTHORIZATION.md').read_text().count('## v22: reviewer direction ') == 1
    diagnosis_path = root / 'v22/f0-cuda-diagnosis-cpu-profile-v1/receipt.json'
    diagnosis = read(pin(diagnosis_path)['path'])
    for arm in diagnosis['original_pilots']:
        for key in ('original_submission', 'collection', 'log', 'trace', 'config', 'accounting'):
            assert pin(arm[key]['path']) == arm[key]
        assert not arm['final_checkpoint_observed'] and arm['f0_quality_result'] is None
    access_path = root / 'v21/operations/plan-access-verify-2026-11-11T180215.359918+0000/result.json'
    access = read(pin(access_path)['path'])
    assert access['passed'] and access['status'] == 'RECIPIENT_METADATA_LISTINGS_AND_LOCAL_PINS_VERIFIED'
    assert pin(access['plan']['path']) == access['plan']
    profile = Path(diagnosis['profile_folder'])
    assert not (profile / 'submission-intent.json').exists()
    spec = read(pin(profile / 'spec.json')['path'])
    assert not spec['gpu'] and pin(spec['script'])['sha256'] == spec['script_sha256']
    jobs = []
    for name in ('fgd-f0-oracle-v22', 'dft-f0-oracle-v22', 'blend-dev-source-03-v22'):
        folder = base / name
        identity = read(pin(folder / 'submission.json')['path'])
        status_bytes = (folder / 'latest-status.json').read_bytes()
        snapshot = dest / (name + '-status.json')
        snapshot.write_bytes(status_bytes)
        jobs.append(dict(name=name, identity=identity, saved_status=json.loads(status_bytes),
                         snapshot=dict(path=str(snapshot), sha256=sha(snapshot))))
    history = subprocess.check_output(['git', 'log', '--oneline', '1afc4ef3..HEAD'], text=True)
    (dest / 'git-log.txt').write_text(history)
    record = dict(utc=utc(), status='RECONCILED_CUDA_FAILURES_AND_PREPARED_CPU_ALTERNATIVE',
                  documents=documents, evidence=evidence, jobs=jobs, history_commits=len(history.splitlines()),
                  head=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
                  free_bytes=shutil.disk_usage('.').free, new_jobs=0, metric_calls=0, gpu_hours=0)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    table = table.replace('IN PROGRESS (ORIGINAL PILOTS RUNNING)', 'IN PROGRESS (CUDA ATTEMPTS PARKED; NO QUALITY RESULT)')
    table = table.replace('IN PROGRESS (THIRD OWNER INPUTS VERIFIED)', 'IN PROGRESS (THIRD OWNER SUBMITTED)')
    table += '\n| v22 matched CPU training profile | DONE (PREPARED; INPUTS VERIFIED; NOT SUBMITTED) | `' + str(diagnosis_path) + '` |'
    with doc.open('a') as stream:
        stream.write('\n## ' + record['utc'] + ' — CPU alternative continuation reconciled\n\n'
                     'Evidence: `' + str(dest / 'receipt.json') + '`, SHA256 `' + sha(dest / 'receipt.json') + '`. '
                     'Both original CUDA attempts are terminal, collected and accounted. Their incomplete weights '
                     'are not scientific results. The CPU profile is prepared and private inputs verified; '
                     'no submission exists. All completed Phase R, baseline, research and runtime work is retained.\n\n'
                     + table + '\n\nNext: submit the unique synthetic CPU training profile, monitor the original '
                     'third Pareto owner, and prepare explicit matched CPU session guards. F1/F2 remain closed.\n')
    progress('RESULT v22/D-0 CPU continuation: evidence=' + str(dest / 'receipt.json') + '; no replay.')
    checkpoint('v22 reconcile failed pilots and continue prepared CPU profile',
               'Submit the unique f0-train-cpu-v22 synthetic profile; monitor blend-dev-source-03-v22; '
               'prepare matched CPU execution/session guards without changing the 77-step recipe.',
               [dest, doc, 'scripts/v21/state_checkpoint.py'])
    print(json.dumps(dict(receipt=str(dest / 'receipt.json'), status=record['status'])), flush=True)


if __name__ == '__main__':
    main()
