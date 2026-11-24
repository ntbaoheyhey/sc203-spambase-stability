"""Reconcile inherited live dispatch/collection and the diagnosed EC packaging fix."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

ROOT = Path('outputs/v16_20261108T162135Z')


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), str(path)
    return dict(path=str(path), sha256=sha(path))


def main():
    documents = reenter()
    stamp = utc()
    dest = ROOT / 'v22/resume-after-packaging' / stamp.replace(':', '')
    progress('PRE-STEP v22/reconcile inherited packaging continuation: authority=AUTHORIZATION.md v22, fix-1 and section 5e; duplicate check=original remote identities, saved receipts and live dispatcher/collector processes; account=none/GPU=0. Preserve the running dispatch batch and p03 collector. Inspect the EC recovery local-lock failure before its first remote request; never re-record amendments or rerun sealed science.')
    auth = Path('docs/v20/AUTHORIZATION.md').read_text()
    for heading in ('## v21c fix-1', '## v21c fix-3 / section 5e', '## v22: reviewer direction'):
        assert auth.count(heading) == 1
    previous = sorted((ROOT / 'v22/resume-train-distribution').glob('*/receipt.json'))[-1]
    items = read(previous)['items']
    for item in items:
        item['evidence'] = pin(item['evidence']['path'])
        if item['item'] in ('F0 bundle / guards / cache preparation', '570-source train-cache layout/extraction/EC preparation'):
            item.update(state='IN PROGRESS', evidence=pin(ROOT / 'v22/train-ec-packaging-recovery-v1/receipt.json'), remaining='Original EC packaging error diagnosed; isolated 11/11 tests passed. First recovery submit stopped at local lock before HTTP/intent. Preserve active original train-cache dispatcher and p03 collector; reconcile missing collection and launch verified synthetic device profile before binding F0.')
    analysis_path = ROOT / 'v22/phase-r-combined-v1/analysis.json'
    analysis = read(analysis_path)
    assert analysis['decision_branch'] == 'CODEC_G2_ALLOWED' and len(analysis['sources']) == 100
    assert all(sha(p['path']) == p['sha256'] for p in analysis['evidence'])
    assert read(ROOT / 'v22/phase-r-combined-v1/audit.json')['status'] == 'PASS'
    collector = ROOT / 'v20b/ablation-score-2-2/metadata-collection.json'
    assert all(sha(p['path']) == p['sha256'] for p in read(collector)['files'])
    recovery = ROOT / 'v20b/train-ec-p21-r1-v22'
    failure = read(recovery / 'submission-result.json')
    assert failure['error_type'] == 'BlockingIOError' and failure['http_status'] is None
    assert not (recovery / 'submission-intent.json').exists()
    assert not (recovery / 'submission.json').exists()
    assert not list((recovery / 'submission-transport').glob('http-*.json'))
    assert not (recovery / 'submission-transport/identity.json').exists()
    processes = [line.replace(str(Path.home()), '<HOME>') for line in subprocess.check_output(['ps','-axo','pid,ppid,etime,command'], text=True).splitlines() if ('.qa/v21/scripts/dispatch_train_cache_v22.py' in line or '.qa/v21/scripts/bounded_observation_v22.py collect-json' in line) and ' -lc ' not in line]
    jobs = {}
    for folder in sorted((ROOT / 'v20b').glob('train-*-v22')):
        if not (folder / 'spec.json').exists():
            continue
        spec = read(folder / 'spec.json')
        jobs[folder.name] = dict(account=spec['account'], ref=spec['ref'])
        for name in ('submission.json', 'submission-result.json', 'metadata-collection.json', 'latest-status.json'):
            p = folder / name
            if p.exists():
                jobs[folder.name][name] = dict(path=str(p), sha256=sha(p))
    dest.mkdir(parents=True, exist_ok=False)
    result = dict(utc=stamp, status='RECONCILED_INHERITED_DISPATCH_AND_EC_PACKAGING', documents=documents, prior=pin(previous), items=items, jobs=jobs, processes=processes, preserved_collector=pin(collector), phase_r=pin(analysis_path), recovery_failure=pin(recovery / 'submission-result.json'), diagnosis='EC recovery has no intent, identity, HTTP or remote job; local controller lock contention only. Preserve original failed result; use a distinct operation/receipt for the first actual request after lock release.', amendments_added=0, watcher_restarts=0, metric_calls=0, gpu_hours=0, free_bytes=shutil.disk_usage('.').free)
    (dest / 'receipt.json').write_text(json.dumps(result, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    (dest / 'git-log.txt').write_text(subprocess.check_output(['git','log','--oneline','1afc4ef3..HEAD'], text=True))
    with Path('docs/v22/RECONCILE_v22.md').open('a') as stream:
        stream.write('\n## ' + stamp + ' — inherited live dispatch and packaging continuation\n\nLatest operational table; evidence `' + str(dest / 'receipt.json') + '` SHA256 `' + sha(dest / 'receipt.json') + '`. All original jobs, seals and authorization entries retained.\n\n| Item | State | Evidence | Remaining |\n|---|---|---|---|\n')
        for item in items:
            stream.write('| ' + item['item'] + ' | ' + item['state'] + ' | `' + item['evidence']['path'] + '`; `' + item['evidence']['sha256'] + '` | ' + item['remaining'] + ' |\n')
    with Path('docs/v21/BLOCKED.md').open('a') as stream:
        stream.write('\n## ' + stamp + ' — EC packaging recovery first submission delayed by local lock\n\n- Item: first recovery request could not acquire the local controller lock; no remote attempt occurred.\n- Evidence: `' + str(dest / 'receipt.json') + '`; no intent, identity or HTTP receipt exists. Original packaging error and passing eleven-test recovery bundle are retained.\n- Attempts: one local lock refusal, zero remote recovery requests.\n- Next alternative: preserve the active dispatcher/collector, then use a distinct receipt and registry operation for the first unchanged recovery request after lock release. Continue independent monitoring and matched-profile binding.\n- User decision: none; local-tool repair is authorized by fix-1. Scientific gates and evidence remain unchanged.\n')
    progress('RESULT v22/inherited continuation reconciled: original Phase R and collector hashes PASS; amendments unchanged; EC recovery blocked before HTTP only; live dispatcher and p03 collector preserved. Evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 reconcile inherited live dispatch and EC packaging', 'Preserve original dispatcher and p03 collector; after local locks release submit the unchanged EC recovery with separate receipts and launch the sole verified synthetic T4 profile; collect other original train-cache owners.', [dest, 'docs/v22/RECONCILE_v22.md', 'docs/v21/BLOCKED.md'])
    print(json.dumps(dict(status=result['status'], receipt=str(dest / 'receipt.json'))), flush=True)


if __name__ == '__main__':
    main()
