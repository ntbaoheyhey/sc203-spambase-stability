"""Reconcile inherited v22 work against committed evidence, without replay."""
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
    doc = Path('docs/v22/RECONCILE_v22.md')
    text = doc.read_text()
    table = '\n'.join(line for line in text.rsplit('## ', 1)[1].splitlines() if line.startswith('|'))
    assert table.count('\n') >= 25
    progress('PRE-STEP v22/D-0 inherited-running-pilot reconciliation: authority=v22 D-0 and 5b/5e; '
             'duplicate check=all latest reconciliation table evidence, original identities, current status and sealed hashes; '
             'account=none/GPU=0. Preserve prior analyses, authorizations, running pilots and unrelated dirty files.')
    dest = root / 'v22/session-reentry' / utc().replace(':', '')
    dest.mkdir(parents=True, exist_ok=False)
    evidence = {}
    for item in set(re.findall(r'`([^`]+)`', table)):
        path = Path(item)
        assert subprocess.check_output(['git', 'show', 'HEAD:' + item]) == path.read_bytes(), item
        evidence[item] = sha(path)
    assert Path('docs/v20/AUTHORIZATION.md').read_text().count('## v22: reviewer direction ') == 1
    jobs = []
    for name in ('fgd-f0-oracle-v22', 'dft-f0-oracle-v22', 'f0-eval-cpu-v22', 'blend-dev-source-02-v22'):
        folder = root / 'v20b' / name
        for filename in ('spec.json', 'submission.json', 'submission-intent.json', 'latest-status.json'):
            path = folder / filename
            assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
            evidence[str(path)] = sha(path)
        jobs.append(dict(name=name, account=read(folder/'spec.json')['account'],
                         identity=read(folder/'submission.json'), status=read(folder/'latest-status.json')))
    analysis = root/'v22/phase-r-combined-v1/analysis.json'
    assert sha(analysis) == '70148c141a425093bab76c82455b2621a625767047aac293b59f439a57b30bac'
    evidence[str(analysis)] = sha(analysis)
    log = subprocess.check_output(['git', 'log', '--oneline', '1afc4ef3..HEAD'], text=True)
    (dest/'git-log.txt').write_text(log)
    record = dict(utc=utc(), status='RECONCILED_ORIGINAL_RUNNING_F0_NO_REPLAY', documents=documents,
                  evidence=evidence, jobs=jobs, history_commits=len(log.splitlines()),
                  head=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
                  new_jobs=0, metric_calls=0, statistical_analyses=0, added_authorizations=0,
                  gpu_hours=0, free_bytes=shutil.disk_usage('.').free)
    (dest/'receipt.json').write_text(json.dumps(record, indent=2)+'\n')
    shutil.copyfile(__file__, dest/Path(__file__).name)
    with doc.open('a') as stream:
        stream.write('\n## '+record['utc']+' — continuation reconciled from original owners\n\n'
                     'Evidence: `'+str(dest/'receipt.json')+'`, SHA256 `'+sha(dest/'receipt.json')+'`. '
                     'The inherited Phase R analysis and all completed rows are reused unchanged. '
                     'Original FGD/DFT pilots remain active; CPU timing and second Pareto owner are collected. No duplicate job, metric, '
                     'analysis or authorization was created. The complete current table follows.\n\n'+table+
                     '\n\nNext: certify the prepared final-checkpoint transport and bind the next serial Pareto owner. '
                     'Reuse collected CPU timing and whole-source plan. F1, F2 and V.6 remain closed pending their own evidence.\n')
    progress('RESULT v22/D-0 inherited-running-pilot reconciliation: evidence='+str(dest/'receipt.json')+
             '; continue original F0 evaluation preparation without replay.')
    checkpoint('v22 reconcile inherited active F0 continuation',
               'Certify prepared final-checkpoint transport and continue the next serial Pareto owner; '
               'reuse CPU timing/second-owner collection while original FGD/DFT pilots run. Poll within nine minutes.', [dest, doc])
    print(json.dumps(dict(receipt=str(dest/'receipt.json'), status=record['status'])), flush=True)


if __name__ == '__main__':
    main()
