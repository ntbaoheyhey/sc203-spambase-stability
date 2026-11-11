"""Reconcile original submitted CPU recoveries and prepared evaluator, no replay."""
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
    dest = root / 'v22/session-reentry' / utc().replace(':', '')
    reconcile = Path('docs/v22/RECONCILE_v22.md')
    table = '\n'.join(line for line in reconcile.read_text().rsplit('## ', 1)[1].splitlines()
                      if line.startswith('|'))
    assert table.count('\n') >= 25
    progress('PRE-STEP v22/D-0 CPU evaluation continuation: authority=v22 D-0,2,5b,5e; '
             'duplicate check=latest full reconciliation table, original submitted CPU identities, '
             'committed runtime preparation and terminal evidence; account=none/GPU=0. '
             'Preserve original work; reconcile only evaluator certification and ongoing owners.')
    dest.mkdir(parents=True, exist_ok=False)
    evidence = {}

    def pin(path):
        path = Path(path)
        assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
        evidence[str(path)] = sha(path)
        return read(path) if path.suffix == '.json' else None

    for path in set(re.findall(r'`([^`]+)`', table)):
        pin(path)
    binding = pin(root / 'v22/cpu-f0-launch-binding-v1/receipt.json')
    for key in ('matched_plans', 'original_profile', 'original_contracts'):
        assert pin(binding[key]['path']) is not None
        assert sha(binding[key]['path']) == binding[key]['sha256']
    jobs = {}
    for name in ('fgd-f0-cpu-r1-v22', 'dft-f0-cpu-r1-v22', 'blend-dev-source-03-v22'):
        folder = root / 'v20b' / name
        spec, identity = pin(folder / 'spec.json'), pin(folder / 'submission.json')
        assert spec['account'] == 'lquangnhtt' and not spec['gpu'] and identity['kernel_id']
        pin(spec['script'])
        assert sha(spec['script']) == spec['script_sha256']
        status = read(folder / 'latest-status.json')
        jobs[name] = dict(ref=spec['ref'], identity=identity, saved_status=status)
    prep_path = root / 'v22/cpu-f0-evaluation-preparation-v1/receipt.json'
    prep = pin(prep_path)
    folder = Path(prep['folder'])
    spec = pin(folder / 'spec.json')
    pin(folder / 'inputs.json')
    pin(spec['script'])
    assert not spec['gpu'] and sha(spec['script']) == spec['script_sha256']
    assert not (folder / 'submission-intent.json').exists() and not (folder / 'submission.json').exists()
    assert not any(row['ref'].removeprefix('/code/') == spec['ref']
                   for row in read(root / 'v20b/kaggle-runs.json')['runs'])
    assert Path('docs/v20/AUTHORIZATION.md').read_text().count('## v22: reviewer direction ') == 1
    history = subprocess.check_output(['git', 'log', '--oneline', '1afc4ef3..HEAD'], text=True)
    (dest / 'git-log.txt').write_text(history)
    record = dict(utc=utc(), status='RECONCILED_SUBMITTED_CPU_RECOVERIES_AND_UNSUBMITTED_CERTIFICATION',
                  documents=documents, evidence=evidence, jobs=jobs, history_commits=len(history.splitlines()),
                  head=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
                  new_jobs=0, metric_calls=0, gpu_hours=0)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    table = table.replace('IN PROGRESS (CUDA ATTEMPTS PARKED; NO QUALITY RESULT)',
                          'IN PROGRESS (ORIGINAL CPU RECOVERIES SUBMITTED; NO QUALITY RESULT)')
    table = table.replace('DONE (NOT SUBMITTED)', 'DONE (ORIGINAL CPU RECOVERIES SUBMITTED)')
    table += '\n| v22 CPU final-evaluation compatibility | DONE (106 LOCAL TESTS; REMOTE CERTIFICATION NOT SUBMITTED) | `' + str(prep_path) + '` |'
    with reconcile.open('a') as stream:
        stream.write('\n## ' + record['utc'] + ' — submitted CPU recovery continuation reconciled\n\n'
                     'Evidence: `' + str(dest / 'receipt.json') + '`, SHA256 `' + sha(dest / 'receipt.json')
                     + '`. Existing submissions retained; no scientific result repeated.\n\n' + table
                     + '\n\nNext: first-submit prepared CPU evaluator certification, monitor original F0/Pareto owners, '
                     'then bind evaluation only to complete checkpoints and measured session feasibility.\n')
    progress('RESULT v22/D-0 CPU evaluation continuation: original jobs preserved; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 reconcile submitted CPU recovery and evaluator preparation',
               'First-submit unique f0-eval-cpu-check-v22 CPU certification; monitor original FGD/DFT CPU '
               'recovery and third Pareto owner. Bind scientific F0 evaluation only to complete final checkpoints.',
               [dest, reconcile])
    print(json.dumps(dict(status=record['status'], receipt=str(dest / 'receipt.json'))), flush=True)


if __name__ == '__main__':
    main()
