"""Continue original CPU owners; verify saved evidence without replaying work."""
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
    dest = root / 'v22/session-reentry' / utc().replace(':', '')
    doc = Path('docs/v22/RECONCILE_v22.md')
    table = '\n'.join(line for line in doc.read_text().rsplit('## ', 1)[1].splitlines()
                      if line.startswith('|'))
    assert table.count('\n') >= 25
    progress('PRE-STEP v22/D-0 original CPU results: authority=v22 D-0 and 5b/5e; '
             'duplicate check=original submissions, terminal collections, complete reconciliation table; '
             'account=none/GPU=0. Verify original CPU profile and execution contracts; retain all '
             'Phase R/baseline seals and both failed GPU pilots, without repeating tests or metrics.')
    dest.mkdir(parents=True, exist_ok=False)
    evidence = {}

    def pin(path):
        path = Path(path)
        assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
        evidence[str(path)] = sha(path)
        return dict(path=str(path), sha256=sha(path))

    for item in set(re.findall(r'`([^`]+)`', table)):
        pin(item)
    results = {}
    for name, relative in [('f0-train-cpu-v22', 'f0-train-cpu-profile/result.json'),
                           ('f0-cpu-check-v22', 'cpu-f0-contracts/result.json')]:
        owner = base / name
        spec = read(pin(owner / 'spec.json')['path'])
        assert not spec['gpu'] and spec['account'] == 'lquangnhtt'
        pin(owner / 'submission.json')
        receipt = read(pin(owner / 'metadata-collection.json')['path'])
        assert receipt['status'] == 'COMPLETE'
        for member in receipt['files']:
            assert sha(member['path']) == member['sha256']
        results[name] = pin(owner / 'collected' / relative)
    profile, certificate = (read(results[n]['path']) for n in
                            ('f0-train-cpu-v22', 'f0-cpu-check-v22'))
    assert profile['status'] == 'PASS_SYNTHETIC_MATCHED_CPU_TRAIN_PROFILE'
    assert certificate['status'] == 'PASS_PINNED_CPU_F0_EXECUTION_CONTRACTS' and certificate['tests'] == 16
    assert profile['runtime'] == certificate['runtime']
    assert Path('docs/v20/AUTHORIZATION.md').read_text().count('## v22: reviewer direction ') == 1
    history = subprocess.check_output(['git', 'log', '--oneline', '1afc4ef3..HEAD'], text=True)
    (dest / 'git-log.txt').write_text(history)
    record = dict(utc=utc(), status='RECONCILED_ORIGINAL_CPU_PROFILE_AND_CERTIFICATION',
                  documents=documents, results=results, evidence=evidence,
                  history_commits=len(history.splitlines()),
                  head=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
                  free_bytes=shutil.disk_usage('.').free, new_jobs=0, model_calls=0,
                  metric_calls=0, gpu_hours=0)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    table = table.replace('DONE (PREPARED; INPUTS VERIFIED; NOT SUBMITTED)', 'DONE (ORIGINAL COMPLETE; COLLECTED)')
    table += '\n| v22 CPU execution contracts | DONE (ORIGINAL 16 TESTS PASS) | `' + results['f0-cpu-check-v22']['path'] + '` |'
    with doc.open('a') as stream:
        stream.write('\n## ' + record['utc'] + ' — original CPU results reconciled\n\nEvidence: `'
                     + str(dest / 'receipt.json') + '`, SHA256 `' + sha(dest / 'receipt.json')
                     + '`. Original CPU profile and contracts are complete and collected; neither '
                     'is a scientific F0 result. All earlier completed work and failed attempts remain.\n\n'
                     + table + '\n\nNext: bind a matched CPU recovery only if the unchanged full step '
                     'count fits measured setup, compute, cache I/O and finalization bounds.\n')
    progress('RESULT v22/D-0 CPU results verified; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 reconcile completed original CPU profile and contracts',
               'Bind matched full-step CPU recovery from original cache and measured timing; verify private '
               'inputs and submit each unique recovery once. Monitor original Pareto owner; F1/F2 stay gated.',
               [dest, doc])
    print(json.dumps(dict(receipt=str(dest / 'receipt.json'), status=record['status'])), flush=True)


if __name__ == '__main__':
    main()
