"""Reconcile committed CPU recovery bindings without replaying science."""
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
    progress('PRE-STEP v22/D-0 CPU launch-ready continuation: authority=v22 D-0,2,5b,5e; '
             'duplicate check=latest complete reconciliation table, original terminal collections, '
             'committed CPU binding and recipient proof; account=none/GPU=0. Preserve existing science '
             'and single authorization; reconcile only the unfinished CPU recovery submissions.')
    dest.mkdir(parents=True, exist_ok=False)
    evidence = {}

    def pin(path):
        path = Path(path)
        assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
        evidence[str(path)] = sha(path)
        return read(path) if path.suffix == '.json' else None

    for path in set(re.findall(r'`([^`]+)`', table)):
        pin(path)
    prep_path = root / 'v22/cpu-f0-launch-binding-v1/receipt.json'
    prep = pin(prep_path)
    for key in ('matched_plans', 'original_profile', 'original_contracts'):
        pin(prep[key]['path'])
        assert sha(prep[key]['path']) == prep[key]['sha256']
    access_path = root / 'v21/operations/plan-access-verify-2026-11-11T182509.126208+0000/result.json'
    access = pin(access_path)
    assert access['status'] == 'RECIPIENT_METADATA_LISTINGS_AND_LOCAL_PINS_VERIFIED'
    for key in ('plan', 'receipt'):
        pin(access[key]['path'])
        assert sha(access[key]['path']) == access[key]['sha256']
    runs = read(root / 'v20b/kaggle-runs.json')['runs']
    for folder in map(Path, prep['folders']):
        spec = pin(folder / 'spec.json')
        pin(folder / 'inputs.json')
        pin(spec['script'])
        assert sha(spec['script']) == spec['script_sha256'] and not spec['gpu']
        assert all(not (folder / name).exists() for name in ('submission.json', 'submission-intent.json', 'submission-result.json'))
        assert not any(row['ref'].removeprefix('/code/') == spec['ref'] for row in runs)
    assert Path('docs/v20/AUTHORIZATION.md').read_text().count('## v22: reviewer direction ') == 1
    history = subprocess.check_output(['git', 'log', '--oneline', '1afc4ef3..HEAD'], text=True)
    (dest / 'git-log.txt').write_text(history)
    record = dict(utc=utc(), status='RECONCILED_CPU_RECOVERY_READY_FOR_FIRST_SUBMISSIONS',
                  documents=documents, evidence=evidence, history_commits=len(history.splitlines()),
                  head=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
                  new_jobs=0, metric_calls=0, gpu_hours=0)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    table += '\n| v22 matched CPU recovery binding and private preflight | DONE (NOT SUBMITTED) | `' + str(prep_path) + '` |'
    with reconcile.open('a') as stream:
        stream.write('\n## ' + record['utc'] + ' — CPU recovery launch boundary reconciled\n\n'
                     'Evidence: `' + str(dest / 'receipt.json') + '`, SHA256 `' + sha(dest / 'receipt.json')
                     + '`. Original work retained; no rescore, repeated tests or new authorization.\n\n'
                     + table + '\n\nNext: first-submit each unique matched CPU recovery after immutable '
                     'private-input checks; monitor original Pareto owner. F1/F2 remain gated.\n')
    progress('RESULT v22/D-0 CPU launch boundary reconciled; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 reconcile verified CPU recovery launch boundary',
               'First-submit fgd-f0-cpu-r1-v22 and dft-f0-cpu-r1-v22 with original private proof; '
               'monitor blend-dev-source-03-v22 and retain all original failures and seals.', [dest, reconcile])
    print(json.dumps(dict(status=record['status'], receipt=str(dest / 'receipt.json'))), flush=True)


if __name__ == '__main__':
    main()
