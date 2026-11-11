"""Reconcile v22 with original receipts and fresh status-only reads."""
import concurrent.futures
import datetime as dt
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21']
from phase_r_step import checkpoint, progress, read, sha, utc

BASE = Path('outputs/v16_20261108T162135Z')
ROOT = BASE / 'v21'
AUTH = Path('docs/v20/AUTHORIZATION.md')
HEADING = 'v22: reviewer direction (DFT control, Pareto report, validity side track), compute per V.4, user 2026-11-11 02:14Z'


def pin(path):
    path = Path(path)
    return dict(path=str(path), sha256=sha(path)) if path.is_file() else dict(path=str(path), missing=True)


def main():
    assert not Path('STOP').exists()
    assert shutil.disk_usage('.').free >= 50_000_000_000
    assert subprocess.check_output(['git', 'branch', '--show-current'], text=True).strip() == 'research-v5-panel'
    dest = BASE / 'v22' / 'reconcile' / utc().replace(':', '')
    dest.mkdir(parents=True, exist_ok=False)
    docs = Path('docs/v22')
    docs.mkdir(exist_ok=True)
    prompt = Path(sys.argv[1]).read_text()
    assert not (docs / 'CODEX_PROMPT_v22.md').exists()
    (docs / 'CODEX_PROMPT_v22.md').write_text(prompt)
    prior = {p: pin(p) for p in ['docs/v21/STATE.md', 'docs/v21/HANDOFF_v21.md', str(AUTH)]}
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    profile_names = sorted(read(Path.home() / '.config/sc203/kaggle-profiles.json')['accounts'])
    allowed = {'aajayagh', 'lquangnhtt', 'sirvesta128', 'mnhcutephoomaique', 'vientaifjs', 'tietietie', 'cementtttt', 'tnpham1710'}
    assert set(profile_names) <= allowed and len(profile_names) <= 8
    assert dt.datetime.now(dt.timezone.utc) > dt.datetime(2026, 11, 11, 2, 15, tzinfo=dt.timezone.utc)
    if HEADING not in AUTH.read_text():
        with AUTH.open('a') as stream:
            stream.write('\n## ' + HEADING + '\n\n')
            stream.write('The user supplied docs/v22/CODEX_PROMPT_v22.md (SHA256 `' + sha(docs / 'CODEX_PROMPT_v22.md') + '`). This v22 direction supersedes earlier conflicting instructions, while preserving all evidence and recorded amendments. FGD remains the main gated arm; matched-capacity no-X DFT is mandatory in F0/F1 with identical data, loss and budget. Report the X/S blend frontier and sealed-data metric validity. Each arm must independently pass its unchanged F0.1 gate; DFT does not inherit an FGD pass or vice versa. FGD also requires F0.2. Phase R must finish its single registered extension before either arm trains.\n\n')
            stream.write('V.4 permits <=8 T4-hours per pilot arm and approximately 60 T4-hours total F1, subject to fresh real quota, complete-session feasibility and <=30-minute checkpoints. Profiles observed in the SC203 external store after 02:15Z: ' + ', '.join('`' + name + '`' for name in profile_names) + '. The two additional SC203 names are cementtttt and tnpham1710; this is a presence observation after the cutoff, not a claim that registration happened after it. Verify identity, pinned private assets and a passing bootstrap before their first research jobs. Never access default or non-SC203 credentials.\n\n')
            stream.write('The user also supplies pre-approval dated 02:16Z for at most one main-method self-switch per 24 hours, only after ALL V.6.1-7 conditions: paired train-only gates, superiority to the current main arm, strictly better blend-frontier quality, >=2 seeds, >=15/19 type robustness, and rubric >=15/18 with no criterion below 2. Commit DIRECTION_PROPOSAL evidence/hashes and rubric before recording any later switch authorization; no switch is made here.\n\n')
            stream.write('Section 5e PARK + MOVE ON remains active. Never resubmit RUNNING/QUEUED/COMPLETE jobs or rescore sealed results. No fresh-test/official-test selection, non-SC203 work, tokens in output, evidence deletion, merge/publication/public resources, disk below 50 GB, or overriding a root STOP. PR #4 stays private/draft/open. Selected train audio retains amendment-2 provenance; Phase R uses existing caches. Preserve external caffeinate. State per step; serialized per-account polls <=9 minutes; progress/handoff <=60 minutes.\n')
    assert AUTH.read_text().count('## ' + HEADING) == 1
    progress('PRE-STEP v22/D-0: authority=single v22 reviewer-direction entry; duplicate check=original submission IDs, metadata receipts, active process inventory; account=explicit original owners, GPU=0; read-only statuses only. Preserve all unrelated dirty paths and completed seals.')
    helper = '.qa/v21/scripts/bounded_observation.py'
    subprocess.run(['python3', '-m', 'py_compile', helper], check=True)
    processes = subprocess.check_output(['ps', '-axo', 'pid,ppid,etime,command'], text=True).splitlines()
    relevant = [line.strip().replace(str(Path.home()), '<HOME>') for line in processes
                if any(x in line for x in ['tools/v16_watch.py', 'bounded_observation.py', 'scripts/v20/kaggle_job.py', 'caffeinate -i -s']) and ' -lc ' not in line]
    queues = {}
    owners = []
    for path in sorted((BASE / 'v20b').glob('*/submission.json')):
        folder = path.parent
        if not folder.name.startswith(('extension-', 'baseline-score-')):
            continue
        submission = read(path)
        if not submission.get('kernel_id'):
            continue
        owners.append(folder)
        if (folder / 'metadata-collection.json').exists():
            continue
        assert not any('collect-json' in line and str(folder) in line for line in relevant)
        account = read(folder / 'spec.json')['account']
        queues.setdefault(account, []).append(folder)
    changes = []

    def poll_account(account, folders):
        results = []
        for folder in folders:
            if Path('STOP').exists():
                break
            before = set((folder / 'polls').iterdir()) if (folder / 'polls').exists() else set()
            log = dest / (folder.name + '.log')
            run = subprocess.run(['.qa/v15-remote/bin/python', helper, 'poll', str(folder), '--remote'],
                                 env=dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home() / '.config/sc203')),
                                 capture_output=True, text=True)
            log.write_text((run.stdout + run.stderr).replace(str(Path.home()), '<HOME>'))
            new = sorted(set((folder / 'polls').iterdir()) - before)
            changes.extend([log, *new, folder / 'latest-status.json'])
            value = read(folder / 'latest-status.json')
            results.append(dict(name=folder.name, account=account, returncode=run.returncode, status=value))
            print(json.dumps(results[-1]), flush=True)
        return results

    observations = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(queues) or 1) as pool:
        futures = [pool.submit(poll_account, account, folders) for account, folders in queues.items()]
        for future in concurrent.futures.as_completed(futures):
            observations.extend(future.result())
    inventory = []
    for folder in owners:
        receipt = folder / 'metadata-collection.json'
        value = read(receipt) if receipt.exists() else None
        if value:
            assert all(sha(row['path']) == row['sha256'] for row in value['files'])
        submission = read(folder / 'submission.json')
        inventory.append(dict(name=folder.name, account=read(folder / 'spec.json')['account'],
                              kernel_id=submission['kernel_id'], ref=submission['ref'],
                              status=read(folder / 'latest-status.json'), collection=pin(receipt),
                              files_verified=len(value['files']) if value else 0))
    receipt = dict(utc=utc(), original_head=head, prior_documents=prior, profiles_observed=profile_names,
                   processes=relevant, owners=inventory, fresh_observations=observations,
                   new_jobs=0, metric_calls=0, gpu_hours=0, free_bytes=shutil.disk_usage('.').free)
    (dest / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    rows = []

    def row(item, status, path, note):
        evidence = pin(path)
        label = '`' + evidence['path'] + '`'
        if 'sha256' in evidence:
            label += '; SHA256 `' + evidence['sha256'] + '`'
        rows.append('| ' + item + ' | ' + status + ' | ' + label + ' | ' + note + ' |')

    row('v21 onboarding / metadata and model pins', 'DONE', 'docs/v21/ONBOARDING_CHECK.md', 'Existing verification retained; no full-audio prerequisite.')
    row('v21 authorization / amendments / fix-1 and fix-3', 'DONE', AUTH, 'Exactly one new v22 entry; no old amendment repeated.')
    row('v21 fix-2 naming', 'NOT STARTED', AUTH, 'No entry named fix-2 found; do not invent or re-record one. Applicable rules consolidated in v22.')
    row('Original collector 13589 / ablation-score-2-2', 'DONE', BASE/'v20b/ablation-score-2-2/metadata-collection.json', 'Original result only; no second collector.')
    row('Original forty-source Phase R audit/analysis', 'DONE', ROOT/'phase-r-final-v1/analysis.json', 'REGISTERED_EXTENSION_REQUIRED; preserve original forty-source result.')
    row('Train/test codec report closeout', 'IN PROGRESS', ROOT/'phase-r-final-v1/analysis.json', 'Reconcile completed descriptive report artifacts; never use test for selection.')
    row('Registered +60 source extension and provenance', 'DONE', ROOT/'phase-r-extension-v1/audit.json', '100-source combined manifest fixed; no second extension.')
    row('Extension scoring core / ownership template', 'DONE', ROOT/'phase-r-extension-score-v1/receipt.json', 'Launch binding and scoring remain unfinished; original numeric core unchanged.')
    row('v21 novelty / alternatives / red team', 'DONE', 'docs/v21/RESEARCH_ALTERNATIVES.md', 'Prior reviewed ledger retained; v22 full-text additions pending.')
    row('FGD adapter, design and synthetic runtime', 'DONE', ROOT/'fgd-integration-runtime-closure-v1/receipt.json', '98 tests; preparation only, not quality evidence.')
    row('FGD evidence staging runtime', 'DONE', ROOT/'fgd-stage-runtime-closure-v1/receipt.json', 'Original metadata reused with verified hashes.')
    row('fgd-data-v2 570/64/32 manifests', 'DONE', ROOT/'fgd-data-v2/audit.json', 'Official train only; v1 mixed-shard cohort stays unused.')
    row('HF LFS provenance', 'DONE', ROOT/'fgd-lfs-v2/expected.json', 'Stored-shard size/hash pins; no new Mac audio.')
    row('64-source train-dev audio', 'DONE', ROOT/'fgd-dev-audio-audit-v1/result.json', 'Original owners and decoded first-seen receipts reused.')
    row('F0 bundle / guards / cache preparation', 'IN PROGRESS', ROOT/'fgd-f0-preparation-v2/receipt.json', 'Extend existing preparation for matched DFT and new per-arm cap; no launch.')
    row('570-source train-cache layout/extraction/EC preparation', 'IN PROGRESS', ROOT/'fgd-clean-cache-preparation-v1/receipt.json', 'Layout and synthetic contracts exist; real cache pipeline still gated.')
    row('M1/B1-0 train-dev baselines', 'IN PROGRESS', ROOT/'baseline-score-parts-v1/ownership.json', 'Original unique scoring owners; collect pending results then analyze once.')
    row('Report skeleton / sealed figures / paper outline', 'DONE', 'docs/v21/REPORT_v21.md', 'Preparatory and forty-source sections exist; final reports remain pending.')
    row('SC203 private group sharing', 'IN PROGRESS', 'docs/v21/BLOCKED.md', 'Parked; no priority over Phase R and no invitations inferred.')
    row('v22 D-0 reconciliation', 'DONE', dest/'receipt.json', 'Fresh read-only status and original file hashes; checkpoint commit follows.')
    for item, status, path, note in [
        ('v22 R.1 original extension/baseline collection', 'IN PROGRESS', dest/'receipt.json', 'See owner table below; never resubmit.'),
        ('v22 R.2 combined integrity / unchanged 100-source analysis', 'NOT STARTED', ROOT/'phase-r-extension-score-v1/receipt.json', 'Wait for complete original and new causal scoring support.'),
        ('v22 R.3 PHASE_R_FINAL', 'NOT STARTED', docs/'PHASE_R_FINAL.md', 'H1-H4 Holm, shares, ViSQOL, separate train/test codec tables.'),
        ('v22 R.4 branch decision / independent F0 gates', 'NOT STARTED', ROOT/'phase-r-final-v1/analysis.json', 'Both training arms remain closed pending complete extension.'),
        ('v22 V.4 compute / single authorization', 'DONE', AUTH, '8 T4-h per pilot arm; approximately 60 total F1; current quota still required.'),
        ('v22 V.5 research / AudioGAR / PGSR / Transfer VAE', 'NOT STARTED', docs/'RESEARCH_v22.md', 'Full-text verification and new literature search required.'),
        ('v22 listening-test protocol', 'NOT STARTED', docs/'RESEARCH_v22.md', 'MUSHRA-like hidden reference/anchor and volunteer time costs.'),
        ('v22 mandatory matched DFT implementation', 'NOT STARTED', docs/'DFT_DESIGN.md', 'No X; matched capacity, losses, data and T4 budget.'),
        ('v22 F0.1 FGD', 'NOT STARTED', ROOT/'fgd-f0-preparation-v2/receipt.json', 'Unchanged +0.05 / CI >0 / ViSQOL gate.'),
        ('v22 F0.1 DFT', 'NOT STARTED', docs/'DFT_DESIGN.md', 'Same gate independently; no inherited pass.'),
        ('v22 F0.2 FGD', 'NOT STARTED', ROOT/'fgd-f0-gate-preparation-v1/receipt.json', 'Real X=C / noise / w=0 checks pending.'),
        ('v22 F1 stored predicted latents', 'IN PROGRESS', 'docs/v21/BASELINES_TRAIN_DEV.md', 'Existing dev inference/latents reused; full train/select pending.'),
        ('v22 F1 matched training and >=2 seeds', 'NOT STARTED', docs/'CODEX_PROMPT_v22.md', 'Only individually passing arms may proceed.'),
        ('v22 G-F1 and all 19 degradation types', 'NOT STARTED', docs/'CODEX_PROMPT_v22.md', 'All locked quality and attribute thresholds unchanged.'),
        ('v22 ablations / low-band / select-only choices / fANOVA', 'NOT STARTED', docs/'CODEX_PROMPT_v22.md', 'Reuse fixed baselines; no dev tuning.'),
        ('v22 blend frontier Pareto report', 'NOT STARTED', docs/'PARETO_PROTOCOL.md', 'Alpha 0..1 step 0.1; reuse S/X and endpoint seals; no new generation.'),
        ('v22 metric-validity side track', 'NOT STARTED', docs/'METRIC_VALIDITY_FINDINGS.md', 'CPU reporting from sealed forty-source sensitivity/results only.'),
        ('v22 V.6 proposal / rubric / optional self-switch', 'NOT STARTED', docs/'DIRECTION_PROPOSAL.md', 'No switch: all seven evidence conditions required first.'),
        ('v22 F2 preregistration / freeze', 'NOT STARTED', docs/'PREREG_FGD.md', 'Only reached after train-only choices and gates; stop before G4 scoring.'),
        ('v22 F2 fresh-test latent preparation', 'NOT STARTED', docs/'CODEX_PROMPT_v22.md', 'No scoring or selection; no new test audio; defer until freeze.'),
        ('v22 operations / state / handoff / watcher / ledger', 'IN PROGRESS', dest/'receipt.json', 'Watcher 87862 retained; original external awake process untouched; step checkpoints.'),
        ('v22 final report and cooperative watcher stop', 'NOT STARTED', docs/'CODEX_PROMPT_v22.md', 'Do only at legitimate DONE; soft blockers do not end work.')]:
        row(item, status, path, note)
    text = '# v22 reconciliation\n\nObserved UTC: ' + receipt['utc'] + '. Initial HEAD `' + head + '`; ff-only pull was current; no commits after known `1afc4ef3`. Status labels describe the listed item only. A prepared bundle is not an executed experiment.\n\n'
    text += 'Live-state drift: inherited STATE contained stale RUNNING values despite terminal poll receipts. Fresh reads below take precedence; immutable submissions and seals remain untouched. Prior complete collections were rehashed. Profile names were observed after the V.4 cutoff; credentials were not printed. PR #4 was verified OPEN/draft and repository PRIVATE.\n\n'
    text += '| Item | State | Evidence | Remaining / scope |\n|---|---|---|---|\n' + '\n'.join(rows) + '\n\n'
    text += '## Original owner reconciliation\n\n| Owner | Account | Kernel ID | Status / UTC | Metadata collection |\n|---|---|---|---|---|\n'
    for item in inventory:
        text += '| ' + item['name'] + ' | ' + item['account'] + ' | ' + str(item['kernel_id']) + ' | ' + item['status']['status'] + ' / ' + item['status']['utc'] + ' | ' + (str(item['files_verified']) + ' hashes verified' if not item['collection'].get('missing') else 'NOT COLLECTED') + ' |\n'
    text += '\nFirst unfinished action: collect every terminal extension render/codec and baseline owner without an original metadata receipt, serialized by account; preserve any active collector. Then bind the already-prepared unique extension scorers. Original codec-metadata-export-v2 cancellation is retained. FGD/DFT stay gated.\n'
    (docs/'RECONCILE_v22.md').write_text(text)
    shutil.copyfile(__file__, dest/Path(__file__).name)
    progress('RESULT v22/D-0: original receipts reconciled and status-only reads complete; evidence=' + str(dest/'receipt.json') + '; no resubmission, scoring or GPU spend. Next: original terminal metadata collection and extension score binding.')
    checkpoint('v22 reconcile original work and reviewer direction',
               'Collect uncollected terminal extension/baseline owners once; then bind unique extension scorers. FGD and DFT remain gated.',
               [docs, AUTH, dest, *changes])
    print(json.dumps(dict(status='RECONCILED_AND_CHECKPOINTED', receipt=str(dest/'receipt.json'))), flush=True)


if __name__ == '__main__':
    main()
