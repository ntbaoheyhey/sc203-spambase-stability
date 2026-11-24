"""Reconcile the exact saved EC/blend boundary without replaying scientific work."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, sha, utc


def pin(path):
    path = Path(path)
    assert path.is_file(), str(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    return {'path': str(path), 'sha256': sha(path)}


def main():
    docs = reenter()
    base = Path('outputs/v16_20261108T162135Z')
    stamp = utc()
    dest = base / 'v22/resume-ec-boundary' / stamp.replace(':', '')
    progress('PRE-STEP v22/reconcile saved EC boundary: authority=AUTHORIZATION.md v22, fix-1 and section 5e; duplicate check=committed original blend submission, train-audio collection, prepared EC owner and previous all-item reconciliation; account=none/GPU=0. Preserve original jobs, seals, watcher and single amendments; verify current receipts before continuing the unfinished EC step.')
    order = ['docs/v21/STATE.md', 'docs/v20/AUTHORIZATION.md', 'docs/v21/HANDOFF_v21.md',
             'docs/v20/PROGRESS.md', 'docs/v21/BLOCKED.md', 'docs/v21/PHASE_R_EXTENSION.md',
             'docs/v21/FGD_DESIGN.md', 'docs/v21/RESEARCH_ALTERNATIVES.md',
             'docs/v21/RESEARCH_REDTEAM_FGD.md', 'docs/v21/BASELINES_TRAIN_DEV.md',
             'docs/v21/REPORT_v21.md']
    doc_pins = [{'path': name, 'sha256': sha(name)} for name in order]
    auth = Path(order[1]).read_text()
    for header in ('## v21c fix-1', '## v21c fix-3 / section 5e', '## v22: reviewer direction'):
        assert auth.count(header) == 1
    old = sorted((base / 'v22/resume-cache-blend').glob('*/receipt.json'))[-1]
    prior = read(old)
    items = prior['items']
    for item in items:
        item['evidence'] = pin(item['evidence']['path'])
    blend = base / 'v20b/blend-dev-source-01-v22'
    train = base / 'v20b/train-audio-p21-v22'
    ec = base / 'v20b/train-ec-p21-v22'
    for item in items:
        if item['item'] == 'v22 blend frontier Pareto report':
            item.update(state='IN PROGRESS', evidence=pin(blend / 'submission.json'),
                        remaining='Original CPU owner submitted; observe and collect only this identity. No duplicate endpoints or blend job.')
        if item['item'] in ('F0 bundle / guards / cache preparation', '570-source train-cache layout/extraction/EC preparation'):
            item.update(state='IN PROGRESS', evidence=pin(base / 'v22/train-ec-part21-preparation-v1/receipt.json'),
                        remaining='Eight-source/56-variant original audio collected; sole EC owner prepared. Verify private inputs then submit once; remaining cache/device profile unfinished.')
    collection = read(train / 'metadata-collection.json')
    assert all(sha(p['path']) == p['sha256'] for p in collection['files'])
    collector = base / 'v20b/ablation-score-2-2/metadata-collection.json'
    assert all(sha(p['path']) == p['sha256'] for p in read(collector)['files'])
    analysis = read(base / 'v22/phase-r-combined-v1/analysis.json')
    assert analysis['decision_branch'] == 'CODEC_G2_ALLOWED' and len(analysis['sources']) == 100
    assert all(sha(p['path']) == p['sha256'] for p in analysis['evidence'])
    assert read(base / 'v22/phase-r-combined-v1/audit.json')['status'] == 'PASS'
    assert not (ec / 'submission-intent.json').exists() and not (ec / 'submission.json').exists()
    result = dict(utc=stamp, status='RECONCILED_ORIGINAL_EC_BLEND_BOUNDARY',
                  documents=docs, requested_read_order=doc_pins, prior=pin(old), items=items,
                  train_collection=pin(train / 'metadata-collection.json'),
                  preserved_collector=pin(collector), blend_submission=pin(blend / 'submission.json'),
                  ec_spec=pin(ec / 'spec.json'), ec_access_plan=pin(base / 'v22/train-ec-part21-preparation-v1/access-plan.json'),
                  head=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
                  free_bytes=shutil.disk_usage('.').free, amendments_added=0, new_jobs=0,
                  metric_calls=0, gpu_hours=0, watcher_restarts=0)
    dest.mkdir(parents=True, exist_ok=False)
    (dest / 'receipt.json').write_text(json.dumps(result, indent=2) + '\n')
    (dest / 'git-log.txt').write_text(subprocess.check_output(['git', 'log', '--oneline', '1afc4ef3..HEAD'], text=True))
    shutil.copyfile(__file__, dest / Path(__file__).name)
    with Path('docs/v22/RECONCILE_v22.md').open('a') as stream:
        stream.write('\n## ' + stamp + ' — resumed original EC/blend boundary\n\nLatest all-item table supersedes earlier operational states. Evidence: `' + str(dest / 'receipt.json') + '`; SHA256 `' + sha(dest / 'receipt.json') + '`. Original science, collector, watcher and amendments retained.\n\n| Item | State | Evidence SHA256 | Remaining / scope |\n|---|---|---|---|\n')
        for item in items:
            evidence = item['evidence']
            stream.write('| ' + item['item'] + ' | ' + item['state'] + ' | `' + evidence['path'] + '`; `' + evidence['sha256'] + '` | ' + item['remaining'] + ' |\n')
    progress('RESULT v22/reconciled original EC/blend boundary: ' + str(len(items)) + ' rows; original blend already submitted, train audio collection verified, Phase R codec branch retained; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 reconcile saved EC and blend boundary',
               'Verify private inputs and submit the sole train-ec-p21-v22 CPU owner; monitor original blend; prepare remaining frozen cache partitions and matched GPU profiling.',
               [dest, 'docs/v22/RECONCILE_v22.md'])
    print(json.dumps({'status': result['status'], 'receipt': str(dest / 'receipt.json')}), flush=True)


if __name__ == '__main__':
    main()
