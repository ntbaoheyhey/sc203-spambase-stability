"""Reconcile existing cache ownership and continue the unfinished v22 boundary."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, sha, utc


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    return dict(path=str(path), sha256=sha(path))


def main():
    docs = reenter()
    root = Path('outputs/v16_20261108T162135Z')
    stamp = utc()
    dest = root / 'v22/resume-train-distribution' / stamp.replace(':', '')
    progress('PRE-STEP v22/reconcile train distribution: authority=AUTHORIZATION.md v22 and section 5e; duplicate check=committed cache layout, original submitted owners, sole collector receipts and single amendment entries; account=none/GPU=0. Retain all running/completed jobs and diagnose the existing EC error before any recovery.')
    auth = Path('docs/v20/AUTHORIZATION.md').read_text()
    for heading in ('## v21c fix-1', '## v21c fix-3 / section 5e', '## v22: reviewer direction'):
        assert auth.count(heading) == 1
    previous = sorted((root / 'v22/resume-ec-boundary').glob('*/receipt.json'))[-1]
    items = read(previous)['items']
    for item in items:
        item['evidence'] = pin(item['evidence']['path'])
        if item['item'] in ('F0 bundle / guards / cache preparation', '570-source train-cache layout/extraction/EC preparation'):
            item.update(state='IN PROGRESS', evidence=pin(root / 'v22/train-audio-reuse-preparation-v1/receipt.json'), remaining='All 21 unique train-audio partitions prepared; p03/p04/p21 original submissions retained. Five account union input checks pending. Original EC p21 ERROR requires log diagnosis; no F0 training has run.')
        if item['item'] == 'v22 blend frontier Pareto report':
            item.update(state='IN PROGRESS', evidence=pin(root / 'v20b/blend-dev-source-01-v22/submission.json'), remaining='Original first blend owner retained; poll and collect its result, never duplicate endpoints or generation.')
    analysis_path = root / 'v22/phase-r-combined-v1/analysis.json'
    analysis = read(analysis_path)
    assert analysis['decision_branch'] == 'CODEC_G2_ALLOWED' and len(analysis['sources']) == 100
    assert all(sha(p['path']) == p['sha256'] for p in analysis['evidence'])
    assert read(root / 'v22/phase-r-combined-v1/audit.json')['status'] == 'PASS'
    collector = root / 'v20b/ablation-score-2-2/metadata-collection.json'
    assert all(sha(p['path']) == p['sha256'] for p in read(collector)['files'])
    jobs = {}
    for name in ('train-audio-p03-v22', 'train-audio-p04-v22', 'train-audio-p21-v22', 'train-ec-p21-v22', 'blend-dev-source-01-v22'):
        folder = root / 'v20b' / name
        jobs[name] = dict(submission=pin(folder / 'submission.json'), spec=pin(folder / 'spec.json'))
        if (folder / 'metadata-collection.json').exists():
            jobs[name]['collection'] = pin(folder / 'metadata-collection.json')
            assert all(sha(p['path']) == p['sha256'] for p in read(folder / 'metadata-collection.json')['files'])
    dest.mkdir(parents=True, exist_ok=False)
    result = dict(utc=stamp, status='RECONCILED_TRAIN_DISTRIBUTION', documents=docs, prior=pin(previous), items=items, jobs=jobs, phase_r=pin(analysis_path), preserved_collector=pin(collector), head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(), free_bytes=shutil.disk_usage('.').free, amendments_added=0, watcher_restarts=0, new_jobs=0, metric_calls=0, gpu_hours=0)
    (dest / 'receipt.json').write_text(json.dumps(result, indent=2) + '\n')
    (dest / 'git-log.txt').write_text(subprocess.check_output(['git','log','--oneline','1afc4ef3..HEAD'],text=True))
    shutil.copyfile(__file__, dest / Path(__file__).name)
    with Path('docs/v22/RECONCILE_v22.md').open('a') as stream:
        stream.write('\n## ' + stamp + ' — train distribution continuation\n\nLatest operational reconciliation; evidence `' + str(dest / 'receipt.json') + '` SHA256 `' + sha(dest / 'receipt.json') + '`. Original evidence and amendments retained.\n\n| Item | State | Evidence | Remaining |\n|---|---|---|---|\n')
        for item in items:
            stream.write('| ' + item['item'] + ' | ' + item['state'] + ' | `' + item['evidence']['path'] + '`; `' + item['evidence']['sha256'] + '` | ' + item['remaining'] + ' |\n')
    progress('RESULT v22/train distribution reconciled: ' + str(len(items)) + ' items; original Phase R audit and collector hashes PASS; no repeated amendment/job/score. Evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 reconcile train distribution continuation', 'Collect original EC error/log; poll original blend/p03/p04; verify five union access plans and dispatch only unique unsubmitted train owners.', [dest, 'docs/v22/RECONCILE_v22.md'])
    print(json.dumps(dict(status=result['status'], receipt=str(dest / 'receipt.json'))), flush=True)


if __name__ == '__main__':
    main()
