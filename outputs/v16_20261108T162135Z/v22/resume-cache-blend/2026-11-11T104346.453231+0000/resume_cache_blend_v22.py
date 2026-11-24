"""Reconcile this continuation from original receipts, without repeating science."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, sha, utc


def pin(path):
    path = Path(path)
    assert path.is_file(), str(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(path)]) == path.read_bytes()
    return dict(path=str(path), sha256=sha(path))


def main():
    docs = reenter()
    base = Path('outputs/v16_20261108T162135Z')
    dest = base/'v22/resume-cache-blend'/utc().replace(':', '')
    progress('PRE-STEP v22/reconcile cache-blend continuation: authority=AUTHORIZATION.md v22 and section 5e; duplicate check=original state/HEAD, receipts, seals and all initial reconciliation items; account=none/GPU=0. Preserve single amendments, original completed collector 13589 and existing watcher; continue unfinished cache/blend boundary only.')
    auth = Path('docs/v20/AUTHORIZATION.md').read_text()
    for heading in ('## v21c fix-1', '## v21c fix-3 / section 5e', '## v22: reviewer direction'):
        assert auth.count(heading) == 1, heading
    analysis = read(base/'v22/phase-r-combined-v1/analysis.json')
    audit = read(base/'v22/phase-r-combined-v1/audit.json')
    assert analysis['status'] == 'COMPLETE' and audit['status'] == 'PASS'
    assert analysis['decision_branch'] == 'CODEC_G2_ALLOWED' and len(analysis['sources']) == 100
    assert all(sha(p['path']) == p['sha256'] for p in analysis['evidence'])
    original = base/'v20b/ablation-score-2-2/metadata-collection.json'
    assert all(sha(p['path']) == p['sha256'] for p in read(original)['files'])
    text = Path('docs/v22/RECONCILE_v22.md').read_text()
    first_table = text.split('## Original owner reconciliation')[0]
    rows = []
    done = {
        'Train/test codec report closeout': 'docs/v22/PHASE_R_FINAL.md',
        'M1/B1-0 train-dev baselines': str(base/'v21/baseline-final-v1/analysis.json'),
        'v22 R.1 original extension/baseline collection': str(base/'v22/phase-r-combined-v1/audit.json'),
        'v22 R.2 combined integrity / unchanged 100-source analysis': str(base/'v22/phase-r-combined-v1/analysis.json'),
        'v22 R.3 PHASE_R_FINAL': 'docs/v22/PHASE_R_FINAL.md',
        'v22 R.4 branch decision / independent F0 gates': str(base/'v22/phase-r-combined-v1/analysis.json'),
        'v22 V.5 research / AudioGAR / PGSR / Transfer VAE': 'docs/v22/RESEARCH_v22.md',
        'v22 listening-test protocol': 'docs/v22/RESEARCH_v22.md',
        'v22 mandatory matched DFT implementation': 'docs/v22/DFT_DESIGN.md',
        'v22 metric-validity side track': 'docs/v22/METRIC_VALIDITY_FINDINGS.md',
    }
    for line in first_table.splitlines():
        if not line.startswith('| ') or ' | DONE | ' not in line and ' | IN PROGRESS | ' not in line and ' | NOT STARTED | ' not in line:
            continue
        item, state, evidence, remaining = [v.strip() for v in line.strip('|').split('|')]
        paths = re.findall(r'`([^`]+)`', evidence)
        path = next((p for p in paths if Path(p).is_file()), 'docs/v22/CODEX_PROMPT_v22.md')
        if item in done:
            state, path = 'DONE', done[item]
            remaining = 'Original committed evidence retained; no repeated score or analysis.'
        if item == 'v22 R.4 branch decision / independent F0 gates':
            remaining = 'Codec prerequisite passed; actual F0.1/F0.2 are separate and remain NOT STARTED.'
        if item == 'Extension scoring core / ownership template':
            remaining = 'Registered unique extension owners completed and collected; seals reused in combined analysis.'
        if item == 'v21 novelty / alternatives / red team':
            remaining = 'v21 review retained; v22 full-text additions are recorded separately.'
        if item == 'v22 blend frontier Pareto report':
            state, path = 'IN PROGRESS', str(base/'v22/blend-first-binding-v2/receipt.json')
            remaining = 'First unique CPU owner bound; verify private inputs before its sole submission. X/S endpoints reused.'
        if item == 'v22 V.6 proposal / rubric / optional self-switch':
            state = 'IN PROGRESS'
            remaining = 'Proposal exists; no evidence-qualified self-switch or scientific winner.'
        if item in ('F0 bundle / guards / cache preparation', '570-source train-cache layout/extraction/EC preparation'):
            path = str(base/'v22/train-audio-part21-preparation-v2/receipt.json')
            remaining = 'Original partition 21 audio job COMPLETE; original collection in progress. EC/full cache/device profiling unfinished.'
        if item == 'v21 fix-2 naming':
            remaining = 'No such user entry exists; retained as NOT STARTED, not invented or required for continuation.'
        if item == 'v22 operations / state / handoff / watcher / ledger':
            remaining = 'Existing status-only watcher retained; current receipts below. No additional restart or authority entry.'
        rows.append(dict(item=item, state=state, evidence=pin(path), remaining=remaining))
    for item, path in (
        ('Shared F0 sigma calibration', base/'v22/f0-sigma-original40-v1/sigma.json'),
        ('Original binary metadata certification', base/'v20b/binary-evidence-v22/summary-collection.json'),
        ('Paired FGD/DFT pinned execution contracts', base/'v20b/bootstrap-dft-execution-v22/collected/dft-execution-bootstrap/result.json'),
    ):
        rows.append(dict(item=item, state='DONE', evidence=pin(path), remaining='Reuse original committed result.'))
    train = base/'v20b/train-audio-p21-v22'
    assert read(train/'latest-status.json')['status'] == 'COMPLETE'
    result = dict(utc=utc(), status='RECONCILED_CACHE_BLEND_CONTINUATION', documents=docs,
        head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(), items=rows,
        original_train_submission=pin(train/'submission.json'), train_status=pin(train/'latest-status.json'),
        original_collector_receipt=pin(original), amendments_added=0, new_jobs=0, metric_calls=0,
        gpu_hours=0, free_bytes=shutil.disk_usage('.').free)
    dest.mkdir(parents=True, exist_ok=False)
    (dest/'receipt.json').write_text(json.dumps(result,indent=2)+'\n')
    blend = base/'v20b/blend-dev-source-01-v22'
    spec = read(blend/'spec.json')
    assert not (blend/'submission-intent.json').exists()
    plan = dict(jobs=[dict(account=spec['account'], folder=str(blend),
        source_refs=spec['kernels'], datasets=spec['datasets'])],
        spec=pin(blend/'spec.json'), private_only=True, metric_calls=0)
    (dest/'blend-access-plan.json').write_text(json.dumps(plan,indent=2)+'\n')
    shutil.copyfile(__file__,dest/Path(__file__).name)
    with Path('docs/v22/RECONCILE_v22.md').open('a') as stream:
        stream.write('\n## '+result['utc']+' — all-item cache/blend continuation\n\nLatest table supersedes earlier operational statuses. Evidence: `'+str(dest/'receipt.json')+'`, SHA256 `'+sha(dest/'receipt.json')+'`. No sealed scientific computation, original collector, watcher restart or authorization entry repeated.\n\n| Item | State | Evidence SHA256 | Remaining / scope |\n|---|---|---|---|\n')
        for row in rows:
            p = row['evidence']
            stream.write('| '+row['item']+' | '+row['state']+' | `'+p['path']+'`; `'+p['sha256']+'` | '+row['remaining']+' |\n')
    progress('RESULT v22/cache-blend continuation reconciled '+str(len(rows))+' items; original train audio COMPLETE, Phase R CODEC_G2_ALLOWED, no F0 training/pass; evidence='+str(dest/'receipt.json'))
    checkpoint('v22 reconcile cache and blend continuation',
        'Finish original train-audio-p21-v22 metadata collection; verify and submit the unique blend owner; prepare frozen EC and matched device profiling.',
        [dest, 'docs/v22/RECONCILE_v22.md'])
    print(json.dumps(dict(status=result['status'], items=len(rows), receipt=str(dest/'receipt.json'))),flush=True)


if __name__ == '__main__':
    main()
