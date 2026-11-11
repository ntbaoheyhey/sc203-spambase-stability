"""Resume the original third Pareto binding and diagnose the original CPU check."""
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
    progress('PRE-STEP v22/D-0 resume original third Pareto owner: authority=v22 D-0 and 5b/5e; '
             'duplicate check=committed original owner identities, collected seals and repaired checkpoint; '
             'account=none/GPU=0. Preserve all complete work, the two running pilots, the single v22 '
             'authorization and the failed synthetic CPU-check evidence; no replay.')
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
    jobs = []
    for name in ('fgd-f0-oracle-v22', 'dft-f0-oracle-v22', 'f0-eval-cpu-v22',
                 'blend-dev-source-02-v22', 'f0-eval-check-v22'):
        folder = base / name
        for filename in ('spec.json', 'submission.json', 'submission-intent.json'):
            pin(folder / filename)
        status = read(folder / 'latest-status.json')
        jobs.append(dict(name=name, identity=read(folder / 'submission.json'), status=status))
    prepared = root / 'v22/blend-dev-source-03-v22-binding-v1'
    binding = read(pin(prepared / 'receipt.json')['path'])
    assert binding['tests'] == 20 and binding['inherited_requests'] == 11053
    pin(prepared / 'access-plan.json')
    folder = Path(binding['folder'])
    assert not (folder / 'submission-intent.json').exists()
    third_spec = read(pin(folder / 'spec.json')['path'])
    assert not any(row['ref'] == third_spec['ref'] for row in read(base / 'kaggle-runs.json')['runs'])
    assert pin(third_spec['script'])['sha256'] == third_spec['script_sha256']
    pin(root / 'v22/phase-r-combined-v1/analysis.json')
    failure = base / 'f0-eval-check-v22'
    collection = read(pin(failure / 'metadata-collection.json')['path'])
    assert collection['status'] == 'ERROR'
    for item in collection['files']:
        assert pin(item['path'])['sha256'] == item['sha256']
    tests = failure / 'collected/f0-eval-transport-bootstrap/tests.log'
    assert "No module named 'tests.v21'" in tests.read_text()
    assert "No module named 'tests.v22'" in tests.read_text()
    assert 'FAILED (errors=7)' in tests.read_text()
    log = subprocess.check_output(['git', 'log', '--oneline', '1afc4ef3..HEAD'], text=True)
    (dest / 'git-log.txt').write_text(log)
    record = dict(utc=utc(), status='RECONCILED_THIRD_OWNER_AND_PREMETRIC_TEST_PACKAGE_FAILURE',
                  documents=documents, evidence=evidence, jobs=jobs, inherited_seals=11053,
                  history_commits=len(log.splitlines()), free_bytes=shutil.disk_usage('.').free,
                  head=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
                  new_jobs=0, metric_calls=0, statistical_analyses=0, added_authorizations=0, gpu_hours=0)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    table = table.replace('IN PROGRESS (SECOND OWNER COLLECTED)', 'IN PROGRESS (THIRD OWNER PREPARED)')
    table += '\n| v22 final-checkpoint transport runtime certification | IN PROGRESS (PRE-METRIC PACKAGING ERROR; RECOVERY PREPARATION) | `' + str(tests) + '` |'
    with doc.open('a') as stream:
        stream.write('\n## ' + record['utc'] + ' — third owner preserved; original runtime error diagnosed\n\n'
                     'Evidence: `' + str(dest / 'receipt.json') + '`, SHA256 `' + sha(dest / 'receipt.json') +
                     '`. The archived-source whitespace repair is already committed; no scientific bytes or sealed '
                     'results changed. Both original pilots are still running. The failed CPU certification reached '
                     'only synthetic contracts: seven test-module imports failed after pinned offline bootstrap.\n\n' + table +
                     '\n\nNext: verify and submit the unique prepared third Pareto owner; prepare an immutable CPU '
                     'recovery with explicit test-package markers, preserving every numerical module. F1/F2 remain gated.\n')
    blocked = Path('docs/v21/BLOCKED.md')
    with blocked.open('a') as stream:
        stream.write('\n## ' + record['utc'] + ' — final-checkpoint CPU certification package imports\n\n'
                     '- Item: original f0-eval-check-v22 ERROR; tests.v21/v22 imports fail after successful pinned bootstrap.\n'
                     '- Evidence: `' + str(tests) + '` and `' + str(failure / 'metadata-collection.json') + '`.\n'
                     '- Attempts: one original CPU-only certification; no recovery submitted, no scientific scoring or training.\n'
                     '- Next alternative: separately named recovery adding explicit local test-package markers and an isolated '
                     'import check; all original scientific source hashes and tests remain unchanged.\n'
                     '- User decision: none within the authorized pre-metric recovery scope; all quality gates remain closed.\n')
    progress('RESULT v22/D-0 resume: all completed work retained, third owner 20 tests and 11053 predecessor seals '
             'verified; CPU import failure diagnosed; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 reconcile third Pareto owner and original CPU package error',
               'Verify private inputs and submit the prepared third Pareto owner once; prepare the diagnosed '
               'test-package-only CPU recovery. Keep original FGD/DFT pilots and F1/F2 gates intact.', [dest, doc, blocked])
    print(json.dumps(dict(receipt=str(dest / 'receipt.json'), status=record['status'])), flush=True)


if __name__ == '__main__':
    main()
