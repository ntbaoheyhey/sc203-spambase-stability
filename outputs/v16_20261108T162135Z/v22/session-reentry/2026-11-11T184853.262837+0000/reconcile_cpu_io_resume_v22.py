"""Reconcile original CPU evaluation continuation without replaying work."""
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
    progress('PRE-STEP v22/D-0 native evaluation continuation: authority=v22 D-0,2,5b,5e; '
             'duplicate check=complete reconciliation table, committed original CPU identities and '
             'saved receipts; account=none/GPU=0. Preserve unfinished native-I/O helpers and all '
             'sealed science; no submission, model, audio download or metric replay.')
    dest.mkdir(parents=True, exist_ok=False)
    evidence = {}

    def pin(path):
        path = Path(path)
        assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
        evidence[str(path)] = sha(path)
        return read(path) if path.suffix == '.json' else None

    for path in set(re.findall(r'`([^`]+)`', table)):
        pin(path)
    jobs = {}
    for name in ('fgd-f0-cpu-r1-v22', 'dft-f0-cpu-r1-v22', 'blend-dev-source-03-v22',
                 'f0-eval-cpu-check-v22'):
        folder = root / 'v20b' / name
        spec, identity = pin(folder / 'spec.json'), pin(folder / 'submission.json')
        assert spec['account'] == 'lquangnhtt' and not spec['gpu'] and identity['kernel_id']
        pin(spec['script'])
        assert sha(spec['script']) == spec['script_sha256']
        jobs[name] = dict(ref=spec['ref'], identity=identity, saved_status=read(folder / 'latest-status.json'))
        receipt = folder / 'metadata-collection.json'
        if receipt.exists():
            collection = pin(receipt)
            for item in collection['files']:
                assert sha(item['path']) == item['sha256']
            jobs[name]['collection'] = dict(path=str(receipt), sha256=sha(receipt), files=len(collection['files']))
    assert Path('docs/v20/AUTHORIZATION.md').read_text().count('## v22: reviewer direction ') == 1
    history = subprocess.check_output(['git', 'log', '--oneline', '1afc4ef3..HEAD'], text=True)
    (dest / 'git-log.txt').write_text(history)
    inherited = {}
    for name in ('src/sonic_panel/fgd_f0_assets.py', '.qa/v21/scripts/f0_dev_io_worker_v22.py',
                 '.qa/v21/scripts/test_f0_dev_io_profile_v22.py'):
        inherited[name] = sha(name)
    record = dict(utc=utc(), status='RECONCILED_ORIGINAL_CPU_OWNERS_AND_UNFINISHED_NATIVE_IO',
                  documents=documents, evidence=evidence, jobs=jobs, inherited_unfinished=inherited,
                  history_commits=len(history.splitlines()),
                  head=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
                  new_jobs=0, metric_calls=0, gpu_hours=0)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    table = table.replace('DONE (106 LOCAL TESTS; REMOTE CERTIFICATION NOT SUBMITTED)',
                          'IN PROGRESS (ORIGINAL REMOTE CERTIFICATION SUBMITTED)')
    table += '\n| v22 native-dev provenance and I/O profile | IN PROGRESS (INHERITED PREPARATION) | `' + str(dest / 'receipt.json') + '` |'
    with reconcile.open('a') as stream:
        stream.write('\n## ' + record['utc'] + ' — original CPU and native-I/O continuation reconciled\n\n'
                     'Evidence: `' + str(dest / 'receipt.json') + '`, SHA256 `' + sha(dest / 'receipt.json')
                     + '`. Existing submissions and the single authorization retained.\n\n' + table
                     + '\n\nNext: collect the original CPU evaluator certificate once, finish the inherited '
                     'native input profile, and bind scientific evaluation only to complete final checkpoints.\n')
    progress('RESULT v22/D-0 native evaluation continuation reconciled; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 reconcile original CPU evaluation and native input preparation',
               'Collect original terminal CPU certificate once; finish native-dev I/O preparation. '
               'Monitor original FGD/DFT recovery and Pareto owners; final checkpoints gate scientific evaluation.',
               [dest, reconcile])
    print(json.dumps(dict(status=record['status'], receipt=str(dest / 'receipt.json'))), flush=True)


if __name__ == '__main__':
    main()
