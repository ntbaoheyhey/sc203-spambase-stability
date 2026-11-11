"""Continue the existing D-0 table from original submitted F0 identities."""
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
    progress('PRE-STEP v22/D-0 active-pilot reconciliation: authority=v22 D-0 and sections 5b/5e; '
        'duplicate check=prior full reconciliation, original committed submissions and sealed analysis hashes; '
        'account=none/GPU=0. Preserve all completed work and the single authorization entry; add the omitted '
        'CPU timing owner to live-state tracking without modifying any experiment.')
    dest = root / 'v22/session-reentry' / utc().replace(':', '')
    dest.mkdir(parents=True, exist_ok=False)
    doc = Path('docs/v22/RECONCILE_v22.md')
    latest = doc.read_text().rsplit('## ', 1)[1]
    table = '\n'.join(line for line in latest.splitlines() if line.startswith('|'))
    assert table.count('\n') >= 25
    evidence = {}

    def pin(path):
        path = Path(path)
        assert path.is_file(), path
        assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
        evidence[str(path)] = dict(path=str(path), sha256=sha(path))
        return evidence[str(path)]

    for path in re.findall(r'`([^`]+)`', table):
        pin(path)
    authorization = Path('docs/v20/AUTHORIZATION.md').read_text()
    assert authorization.count('## v22: reviewer direction ') == 1
    jobs = []
    for name in ('fgd-f0-oracle-v22', 'dft-f0-oracle-v22', 'f0-eval-cpu-v22',
                 'blend-dev-source-02-v22'):
        folder = base / name
        identity = read(pin(folder / 'submission.json')['path'])
        spec = read(pin(folder / 'spec.json')['path'])
        status = read(folder / 'latest-status.json')
        assert identity['kernel_id'] and spec['account'] == 'lquangnhtt'
        jobs.append(dict(name=name, account=spec['account'], kernel_id=identity['kernel_id'],
            ref=identity['ref'], status=status))
        pin(folder / 'submission-intent.json')
    binding = root / 'v22/paired-f0-launch-binding-v2/receipt.json'
    pin(binding)
    table = table.replace('| v22 matched budgets and immutable F0 launch binding | IN PROGRESS |',
        '| v22 matched budgets and immutable F0 launch binding | DONE |')
    table = table.replace(str(root / 'v22/paired-f0-launch-control-preparation-v1/receipt.json'), str(binding))
    table = table.replace('| v22 F0.1 FGD; F0.1 DFT; F0.2 FGD quality | NOT STARTED |',
        '| v22 F0.1 FGD; F0.1 DFT; F0.2 FGD quality | IN PROGRESS (ORIGINAL PILOTS RUNNING) |')
    table += '\n| v22 CPU evaluation timing and full-source partition binding | IN PROGRESS | `' + str(base / 'f0-eval-cpu-v22/submission.json') + '` |'
    log = subprocess.check_output(['git', 'log', '--oneline', '1afc4ef3..HEAD'], text=True)
    (dest / 'git-log.txt').write_text(log)
    source = Path('scripts/v21/state_checkpoint.py')
    before = sha(source)
    old = "'f0-profile-', 'f0-cache-'"
    new = "'f0-profile-', 'f0-cache-', 'f0-eval-'"
    assert source.read_text().count(old) == 1
    source.write_text(source.read_text().replace(old, new))
    subprocess.run(['python3', '-m', 'py_compile', str(source)], check=True)
    record = dict(utc=utc(), status='RECONCILED_ACTIVE_ORIGINAL_F0_NO_REPLAY',
        reentry_documents=documents, evidence=evidence, jobs=jobs,
        head=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        history_commits=len(log.splitlines()), authorization_entries_added=0,
        source_tracking_before_sha256=before, source_tracking_after_sha256=sha(source),
        metric_calls=0, statistical_analyses=0, new_jobs=0, gpu_hours=0,
        free_bytes=shutil.disk_usage('.').free)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    with doc.open('a') as stream:
        stream.write('\n## ' + record['utc'] + ' — original F0 pilots active, no replay\n\n'
            'Evidence: `' + str(dest / 'receipt.json') + '`, SHA256 `' + sha(dest / 'receipt.json') + '`. '
            'All earlier rows remain historical. The original pilot identities and runtime-profile owner are '
            'verified against committed submissions; no prior work or amendment was repeated.\n\n' + table +
            '\n\nNext: monitor the original pilots; collect the original CPU evaluation timing and bind '
            'complete-source dev evaluations to the final checkpoints only. F1/F2 and any direction switch '
            'remain independently gated.\n')
    progress('RESULT v22/D-0 active-pilot reconciliation: original FGD/DFT running, CPU evaluation owner '
        'added to live tracking, all prior Phase R/research/baseline evidence retained; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 reconcile original active F0 and track CPU timing',
        'Prepare F0 evaluation transport/bindings; collect original CPU profile when COMPLETE, then bind '
        'full 64-source evaluations only after final pilot checkpoints. Poll original owners within nine minutes.',
        [dest, doc, source])
    print(json.dumps(dict(status=record['status'], receipt=str(dest / 'receipt.json'), jobs=jobs)), flush=True)


if __name__ == '__main__':
    main()
