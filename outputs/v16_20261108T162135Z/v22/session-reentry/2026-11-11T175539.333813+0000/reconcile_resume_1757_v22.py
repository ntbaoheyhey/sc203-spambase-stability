"""Reconcile the inherited, repaired F0/Pareto continuation without replay."""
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
    progress('PRE-STEP v22/D-0 repaired continuation: authority=v22 D-0 and 5b/5e; '
             'duplicate check=committed original identities, latest full table and receipt hashes; '
             'account=none/GPU=0. Retain original pilots, CPU recovery, third Pareto binding, '
             'legacy ViSQOL path repair and the single authorization; no replay.')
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
    for name in ('fgd-f0-oracle-v22', 'dft-f0-oracle-v22', 'f0-eval-check-r1-v22', 'blend-dev-source-03-v22'):
        folder = base / name
        pin(folder / 'spec.json')
        row = dict(name=name, account=read(folder / 'spec.json')['account'])
        for filename in ('submission.json', 'latest-status.json', 'metadata-collection.json'):
            path = folder / filename
            if path.exists():
                if filename == 'latest-status.json':
                    # The status-only watcher can advance this mutable receipt.
                    # Preserve the exact observed bytes instead of requiring a stale Git blob.
                    body = path.read_bytes()
                    snapshot = dest / (name + '-status-snapshot.json')
                    snapshot.write_bytes(body)
                    row[filename] = json.loads(body)
                    row['status_snapshot'] = dict(path=str(snapshot), sha256=sha(snapshot))
                else:
                    row[filename] = read(pin(path)['path'])
        jobs.append(row)
    for path in (root / 'v22/legacy-summary-path-repair-v1/receipt.json',
                 root / 'v22/f0-evaluation-runtime-recovery-v1/receipt.json',
                 root / 'v21/operations/plan-access-verify-2026-11-11T174504.471624+0000/result.json',
                 root / 'v22/phase-r-combined-v1/analysis.json'):
        pin(path)
    repair = read(root / 'v22/f0-evaluation-runtime-recovery-v1/receipt.json')
    assert repair['local_tests'] == 98 and repair['numerical_modules_changed'] is False
    runtime_folder = base / 'f0-eval-check-r1-v22'
    collection = read(pin(runtime_folder / 'metadata-collection.json')['path'])
    assert collection['status'] == 'COMPLETE'
    for member in collection['files']:
        assert pin(member['path'])['sha256'] == member['sha256']
    runtime = read(pin(runtime_folder / 'collected/f0-eval-transport-bootstrap/result.json')['path'])
    assert runtime['status'] == 'PASS_PINNED_F0_FINAL_TRANSPORT' and runtime['tests'] == 98
    assert runtime['source_hashes'] == repair['source_hashes']
    assert runtime['original_source_hashes'] == repair['original_source_hashes']
    assert runtime['metric_calls'] == runtime['model_calls'] == runtime['training_steps'] == runtime['gpu_hours'] == 0
    for relative, digest in runtime['source_hashes'].items():
        assert pin(root / 'v22/f0-evaluation-runtime-recovery-v1/package' / relative)['sha256'] == digest
    access = read(root / 'v21/operations/plan-access-verify-2026-11-11T174504.471624+0000/result.json')
    assert access['passed'] and access['status'] == 'RECIPIENT_METADATA_LISTINGS_AND_LOCAL_PINS_VERIFIED'
    assert pin(access['plan']['path']) == access['plan']
    log = subprocess.check_output(['git', 'log', '--oneline', '1afc4ef3..HEAD'], text=True)
    (dest / 'git-log.txt').write_text(log)
    record = dict(utc=utc(), status='RECONCILED_REPAIRED_CONTINUATION_NO_REPLAY', documents=documents,
                  evidence=evidence, jobs=jobs, history_commits=len(log.splitlines()),
                  head=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
                  free_bytes=shutil.disk_usage('.').free, new_jobs=0, metric_calls=0,
                  statistical_analyses=0, added_authorizations=0, gpu_hours=0)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    table = table.replace('IN PROGRESS (THIRD OWNER PREPARED)', 'IN PROGRESS (THIRD OWNER SUBMITTED)')
    table = table.replace('IN PROGRESS (PRE-METRIC PACKAGING ERROR; RECOVERY PREPARATION)',
                          'DONE (ORIGINAL RECOVERY: 98 TESTS PASS)')
    table = table.replace('`' + str(base / 'f0-eval-check-v22/collected/f0-eval-transport-bootstrap/tests.log') + '`',
                          '`' + str(runtime_folder / 'collected/f0-eval-transport-bootstrap/result.json') + '`')
    with doc.open('a') as stream:
        stream.write('\n## ' + record['utc'] + ' — inherited repairs and original owners reconciled\n\n'
                     'Evidence: `' + str(dest / 'receipt.json') + '`, SHA256 `' + sha(dest / 'receipt.json') +
                     '`. Original pilot identities are retained; latest status snapshots govern collection and diagnosis. The original CPU recovery is COMPLETE with 98 tests PASS; '
                     'the legacy ViSQOL receipt path repair and third-owner private input verification '
                     'were already completed. No repeated test, job, analysis, metric or authorization.\n\n' + table +
                     '\n\nNext: monitor the original submitted third '
                     'Pareto owner; collect original terminal pilot metadata for diagnosis, and bind final-checkpoint evaluation only from complete pilots.\n')
    progress('RESULT v22/D-0 repaired continuation: evidence=' + str(dest / 'receipt.json') +
             '; original work preserved and next unfinished steps identified.')
    checkpoint('v22 reconcile inherited terminal pilot and original owners',
               'Collect and diagnose original terminal FGD pilot; monitor DFT and third Pareto owner; '
               'prepare F0 mounted evaluation without opening F1/F2.', [dest, doc])
    print(json.dumps(dict(receipt=str(dest / 'receipt.json'), status=record['status'])), flush=True)


if __name__ == '__main__':
    main()
