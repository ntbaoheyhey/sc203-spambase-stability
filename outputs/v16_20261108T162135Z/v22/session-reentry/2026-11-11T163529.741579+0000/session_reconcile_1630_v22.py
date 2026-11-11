"""Reconcile the repeated v22 request against already completed original work."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'src']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

ROOT = Path('outputs/v16_20261108T162135Z')
BASE = ROOT / 'v20b'


def pin(path):
    path = Path(path)
    assert path.is_file(), path
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    return dict(path=str(path), sha256=sha(path))


def main():
    documents = reenter()
    progress('PRE-STEP v22/D-0 repeated-request reconciliation: authority=CODEX_PROMPT_v22 D-0 and sections 5b/5e; duplicate check=committed original analyses, collection receipts, immutable submissions and full git history since 1afc4ef3; account=none, GPU=0. Preserve existing amendments, unrelated dirty files, original jobs and sealed results; no repeated experiment or statistical analysis.')
    dest = ROOT / 'v22/session-reentry' / utc().replace(':', '')
    dest.mkdir(parents=True, exist_ok=False)
    log = subprocess.check_output(['git', 'log', '--oneline', '1afc4ef3..HEAD'], text=True)
    (dest / 'git-log.txt').write_text(log)
    evidence = {}
    paths = [
        'docs/v21/ONBOARDING_CHECK.md', 'docs/v20/AUTHORIZATION.md',
        'docs/v21/PHASE_R_EXTENSION.md', 'docs/v21/FGD_DESIGN.md',
        'docs/v21/RESEARCH_ALTERNATIVES.md', 'docs/v21/RESEARCH_REDTEAM_FGD.md',
        'docs/v21/BASELINES_TRAIN_DEV.md', 'docs/v21/REPORT_v21.md',
        'docs/v21/BLOCKED.md', 'docs/v22/PHASE_R_FINAL.md',
        'docs/v22/RESEARCH_v22.md', 'docs/v22/DFT_DESIGN.md',
        'docs/v22/DIRECTION_PROPOSAL.md', 'docs/v22/PARETO_PROTOCOL.md',
        'docs/v22/METRIC_VALIDITY_FINDINGS.md',
        ROOT / 'v21/phase-r-final-v1/analysis.json',
        ROOT / 'v22/phase-r-combined-v1/analysis.json',
        ROOT / 'v22/phase-r-combined-v1/audit.json',
        ROOT / 'v21/baseline-final-v1/analysis.json',
        ROOT / 'v21/fgd-data-v2/audit.json', ROOT / 'v21/fgd-lfs-v2/expected.json',
        ROOT / 'v22/f0-sigma-original40-v1/sigma.json',
        BASE / 'full-cache-r1-v22/summary-collection.json',
        BASE / 'full-cache-r1-v22/collected-summary/full-train-cache-owner/result.json',
        ROOT / 'v22/paired-f0-launch-control-preparation-v1/receipt.json',
    ]
    for path in paths:
        evidence[str(path)] = pin(path)
    for folder in [BASE / 'full-cache-r1-v22']:
        receipt = read(folder / 'summary-collection.json')
        assert receipt['status'] == 'COMPLETE'
        assert all(sha(item['path']) == item['sha256'] for item in receipt['files'])
    owners = []
    for path in sorted(BASE.glob('*/submission.json')):
        folder = path.parent
        submission = read(path)
        if not submission.get('kernel_id'):
            continue
        spec = read(folder / 'spec.json')
        status = read(folder / 'latest-status.json') if (folder / 'latest-status.json').exists() else {}
        collections = []
        for name in ('metadata-collection.json', 'summary-collection.json'):
            p = folder / name
            if p.exists():
                collections.append(dict(path=str(p), sha256=sha(p), status=read(p).get('status')))
        owners.append(dict(name=folder.name, account=spec['account'], ref=submission['ref'],
            kernel_id=submission['kernel_id'], submission_sha256=sha(path), status=status,
            collections=collections))
    cache = read(BASE / 'full-cache-r1-v22/collected-summary/full-train-cache-owner/result.json')
    assert cache['status'] == 'PASS_COMPLETE_ORIGINAL_TRAIN_CACHE_CPU_AUDIT'
    assert cache['sources'] == 570 and cache['complete_original_source_support']
    arm_attempts = {}
    for arm in ('fgd', 'dft'):
        folder = BASE / (arm + '-f0-oracle-v22')
        arm_attempts[arm] = [str(p) for p in folder.glob('submission*.json')]
        assert not arm_attempts[arm], 'Preserve and reconcile existing F0 attempt'
    record = dict(utc=utc(), status='RECONCILED_EXISTING_V22_NO_REPLAY', documents=documents,
        head=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        commits_after_prompt_anchor=len(log.splitlines()), evidence=evidence, owners=owners,
        current_f0_attempts=arm_attempts, complete_train_cache_sources=cache['sources'],
        metric_calls=0, statistical_analyses=0, new_jobs=0, gpu_hours=0,
        free_bytes=shutil.disk_usage('.').free, authorization_entries_added=0,
        note='Saved job statuses are timestamped receipts, not fresh remote observations. Poll original blend owner next.')
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    rows = [
        ('v21 onboarding, metadata/model hashes and original collector', 'DONE', 'docs/v21/ONBOARDING_CHECK.md'),
        ('v21 authorizations, amendments, fix-1/fix-3 and 5b-5e', 'DONE', 'docs/v20/AUTHORIZATION.md'),
        ('v21 forty-source analysis; original extension and baseline collections', 'DONE', 'docs/v22/PHASE_R_FINAL.md'),
        ('v21 extension registration and source ownership', 'DONE', 'docs/v21/PHASE_R_EXTENSION.md'),
        ('v21 novelty, alternatives, red team, adapter/runtime contracts', 'DONE', 'docs/v21/FGD_DESIGN.md'),
        ('v21/v22 570/64/32 train manifests and pinned LFS provenance', 'DONE', str(ROOT / 'v21/fgd-data-v2/audit.json')),
        ('v21 M1/B1-0 fixed train-dev baseline report', 'DONE', 'docs/v21/BASELINES_TRAIN_DEV.md'),
        ('v21 report skeleton, related work and sealed figures', 'DONE', 'docs/v21/REPORT_v21.md'),
        ('Private SC203 group sharing', 'IN PROGRESS (PARKED)', 'docs/v21/BLOCKED.md'),
        ('v22 R.1-R.4: full 100-source audit, H1-H4, codec branch and report', 'DONE', 'docs/v22/PHASE_R_FINAL.md'),
        ('v22 V.4 single direction authorization and compute rules', 'DONE', 'docs/v20/AUTHORIZATION.md'),
        ('v22 V.5 literature, novelty, DFT red-team and listening protocol', 'DONE', 'docs/v22/RESEARCH_v22.md'),
        ('v22 metric validity from original sealed results', 'DONE', 'docs/v22/METRIC_VALIDITY_FINDINGS.md'),
        ('v22 matched DFT, worker and evaluation contracts', 'DONE (PREPARATION)', 'docs/v22/DFT_DESIGN.md'),
        ('v22 common sigma; 570-source original train/EC cache', 'DONE', str(BASE / 'full-cache-r1-v22/collected-summary/full-train-cache-owner/result.json')),
        ('v22 matched budgets and immutable F0 launch binding', 'IN PROGRESS', str(ROOT / 'v22/paired-f0-launch-control-preparation-v1/receipt.json')),
        ('v22 F0.1 FGD; F0.1 DFT; F0.2 FGD quality', 'NOT STARTED', 'docs/v22/DFT_DESIGN.md'),
        ('v22 F1 predicted latents', 'IN PROGRESS (DEV EXISTS)', 'docs/v21/BASELINES_TRAIN_DEV.md'),
        ('v22 F1 matched training, seeds and G-F1/19 types', 'NOT STARTED', 'docs/v22/DIRECTION_PROPOSAL.md'),
        ('v22 ablations, low-band/select-only choices and fANOVA', 'NOT STARTED', 'docs/v22/PARETO_PROTOCOL.md'),
        ('v22 blend frontier', 'IN PROGRESS (ORIGINAL SECOND OWNER)', 'docs/v22/PARETO_PROTOCOL.md'),
        ('v22 V.6 direction proposal', 'DONE (NO SWITCH; EMPIRICAL EVIDENCE PENDING)', 'docs/v22/DIRECTION_PROPOSAL.md'),
        ('v22 F2 preregistration/freeze and permitted latent preparation', 'NOT STARTED', 'docs/v22/DIRECTION_PROPOSAL.md'),
        ('v22 state/handoff/watcher/accounting operations', 'IN PROGRESS', str(dest / 'receipt.json')),
        ('v22 final report/cooperative watcher stop', 'NOT STARTED', str(dest / 'receipt.json')),
    ]
    with Path('docs/v22/RECONCILE_v22.md').open('a') as stream:
        stream.write('\n## ' + record['utc'] + ' — repeated v22 request, actual unfinished boundary\n\n')
        stream.write('Evidence: `' + str(dest / 'receipt.json') + '`, SHA256 `' + sha(dest / 'receipt.json') + '`. '
            'Read-only ff-only pull is current; ' + str(len(log.splitlines())) + ' commits after the prompt anchor. '
            'All earlier reconciliation rows are historical. Original receipts and seals remain unchanged; no amendment repeated.\n\n')
        stream.write('| Item | State | Evidence (hashes in receipt) |\n|---|---|---|\n')
        for item, status, path in rows:
            stream.write('| ' + item + ' | ' + status + ' | `' + path + '` |\n')
        stream.write('\nNext: fresh serialized poll of the original blend owner, fresh quota, then bind and first-submit matched F0 pilots from the passing full-cache audit. No gate pass is inferred from cache or software verification.\n')
    progress('RESULT v22/D-0: full 100-source Phase R and fixed baselines already complete; original 570-source cache PASS; both F0 pilots remain unsubmitted; evidence=' + str(dest / 'receipt.json') + '. Continue from matched F0 binding, no prior work replay.')
    checkpoint('v22 reconcile repeated request at original F0 launch boundary',
        'Poll original blend-dev-source-02-v22; capture fresh quota; bind matched F0 pilots from full-cache-r1-v22 PASS, verify private inputs, then first-submit each arm once.',
        [dest, 'docs/v22/RECONCILE_v22.md'])
    print(json.dumps(dict(status=record['status'], receipt=str(dest / 'receipt.json'))), flush=True)


if __name__ == '__main__':
    main()
