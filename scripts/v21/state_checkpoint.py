"""Write compact live state from saved receipts; never submit or score anything."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import shutil
import subprocess


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git(*args):
    return subprocess.check_output(['git', *args], text=True).strip()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--step', required=True)
    parser.add_argument('--next', required=True)
    parser.add_argument('--blocker', action='append', default=[])
    parser.add_argument('--handoff', action='store_true')
    args = parser.parse_args()
    utc = dt.datetime.now(dt.timezone.utc).isoformat()
    base = Path(Path('docs/v16/OUTPUT').read_text().strip()) / 'v20b'
    # Existing read-only collectors may checkpoint after an evidence-backed stop.
    # Their receipts may advance HEAD, but cannot grant a scientific continuation.
    requested_step = args.step
    stop_path = base.parent/'v21/fix-1/repeated-remote-dns-stop/diagnosis.json'
    active_stop = stop_path.exists() and (base.parent/'watch/STOP_WATCHER').exists()
    overnight = '## v21c fix-3 / section 5e' in Path('docs/v20/AUTHORIZATION.md').read_text()
    active_stop = active_stop and not overnight
    if active_stop:
        stop_record = read(stop_path)
        assert stop_record['status'] == 'DONE_WRITTEN_STOP_RULE_NOT_SCIENTIFIC_COMPLETION'
        args.step = 'DONE written stop rule: repeated remote bootstrap_pypi_dns'
        args.next = ('No further scientific action without explicit continuation. Preserve active original '
                     'collectors and their receipts; queued launches are blocked. Read STOP_REPORT.md.')
        args.blocker = ['ACTIVE STOP: original and sole recovery failed bootstrap DNS; recovery limit exhausted']
    state = Path('docs/v21/STATE.md')
    head = git('rev-parse', 'HEAD')
    previous = git('log', '-1', '--format=%H', '--', str(state))
    mismatch = bool(previous and head != previous)
    # STATE is an administrative snapshot. Preserve the previous committed
    # member-audit evidence for unchanged collection receipts. Consumers still
    # rehash all bytes they use; status snapshots do not repeat scientific audits.
    import re
    prior_collections = {}
    prior_state_pin = None
    prior_state_utc = None
    match = re.search(r'^Evidence: `([^`]+)`', state.read_text(), re.MULTILINE) if state.exists() else None
    if match:
        previous_evidence = Path(match.group(1))
        assert previous_evidence.is_relative_to(base.parent / 'v21/state-checkpoints')
        previous_bytes = previous_evidence.read_bytes()
        assert subprocess.check_output(['git', 'show', 'HEAD:' + str(previous_evidence)]) == previous_bytes
        previous_value = json.loads(previous_bytes)
        prior_state_pin = dict(path=str(previous_evidence), sha256=sha(previous_evidence))
        prior_state_utc = previous_value['utc']
        prior_collections = {j['collection']['path']: j['collection']
                             for j in previous_value['jobs'] if j.get('collection')}
    # These folders are the original pending jobs named in HANDOFF_v20.md.
    names = ['codec-generate-1'] + ['ablation-score-2-' + str(i) for i in range(1, 5)]
    for p in sorted(base.glob('*/submission-intent.json')):
        if p.parent.name.startswith(('codec-score-dev-', 'codec-score-run1400',
                                     'ablation-score-1-', 'codec-comparison-score', 'bootstrap-', 'codec-dev1p2', 'fgd-audio-', 'baseline-gen-', 'baseline-score-', 'metric-cache-export', 'codec-metadata-', 'ablation-metadata-', 'extension-', 'binary-evidence-', 'train-audio-', 'train-ec-', 'blend-', 'f0-', 'full-train-cache-', 'full-cache-', 'fgd-f0-', 'dft-f0-', 'encoder-x-')):
            if p.parent.name not in names:
                names.append(p.parent.name)
    jobs = []
    for name in names:
        folder = base / name
        files = {n: folder / n for n in ('spec.json', 'submission.json',
                 'submission-intent.json', 'latest-status.json')}
        spec, intent = (read(files[n]) for n in ('spec.json', 'submission-intent.json'))
        saved = read(files['submission.json']) if files['submission.json'].exists() else dict(ref=spec['ref'],kernel_id='UNASSIGNED')
        status = read(files['latest-status.json']) if files['latest-status.json'].exists() else dict(status='NOT_YET_POLLED' if files['submission.json'].exists() else 'SUBMISSION_UNRESOLVED',utc=intent['utc'])
        rejected_path = base.parent/'v21/fix-1/rejected-request-reconciliation/receipt.json'
        if not files['submission.json'].exists() and rejected_path.exists():
            rejected = read(rejected_path)
            if rejected['rejected_folder'] == str(folder):
                assert rejected['status'] == 'REJECTED_REQUEST_HAS_NO_CREATED_KERNEL_IN_COMPLETE_OWNER_LIST'
                status = dict(status='REJECTED_NO_JOB', utc=rejected['utc'])
        if (folder/'rejected-no-job.json').exists():
            rejected=read(folder/'rejected-no-job.json')
            if rejected['status'] in {'REJECTED_REQUEST_NO_CREATED_KERNEL_IN_COMPLETE_OWNER_LIST', 'REJECTED_NO_JOB_VERIFIED_COMPLETE_OWNER_LIST'}:
                # HTTP rejection can return no submission record at all.
                # Keep its original complete-inventory evidence unchanged.
                assert not files['submission.json'].exists()
                assert rejected['original_folder'] == str(folder)
                assert rejected['original_ref'] == spec['ref']
                assert rejected.get('pages', rejected.get('listing_pages', 0)) > 0 and rejected['owner_count'] > 0
                assert rejected['sc203_kernels']
                assert all(row['ref'].removeprefix('/code/') != spec['ref']
                           for row in rejected['sc203_kernels'])
                assert read(folder/'submission-result.json')['http_status'] == 400
            else:
                assert rejected['status']=='REJECTED_NO_JOB'
                assert sha(files['submission.json'])==rejected['original_submission']['sha256']
                assert not saved['ref'] and not saved['kernel_id']
            saved=dict(ref=spec['ref'],kernel_id='UNASSIGNED')
            status=dict(status='REJECTED_NO_JOB',utc=rejected['utc'])
        receipt = folder / 'metadata-collection.json'
        if not receipt.exists() and (folder/'summary-collection.json').exists():
            receipt = folder/'summary-collection.json'
        collection = None
        if receipt.exists():
            value = read(receipt)
            receipt_hash = sha(receipt)
            previous_collection = prior_collections.get(str(receipt))
            reuse = bool(previous_collection and previous_collection['sha256'] == receipt_hash
                         and previous_collection['files_verified'] == len(value['files']))
            if reuse:
                member_verification = previous_collection.get('member_hash_verification',
                    dict(utc=prior_state_utc, evidence=prior_state_pin))
            else:
                failures = [r['path'] for r in value['files']
                            if not Path(r['path']).is_file() or sha(r['path']) != r['sha256']]
                assert not failures, failures
                member_verification = dict(utc=utc, evidence=dict(path=str(receipt), sha256=receipt_hash))
            collection = dict(path=str(receipt), sha256=receipt_hash,
                              files_verified=len(value['files']), utc=value['utc'],
                              member_hash_verification=member_verification,
                              member_hashes_rechecked_this_snapshot=not reuse)
        jobs.append(dict(name=name, account=spec['account'],
            ref=saved['ref'].removeprefix('/code/'), kernel_id=saved['kernel_id'],
            submitted_utc=intent['utc'], status=status['status'], status_utc=status['utc'],
            session_timeout_s=spec['timeout_s'], expected_end='Unknown; actual start/remaining work unverified',
            collection=collection, sources={n:dict(path=str(p),sha256=sha(p))
                                           for n,p in files.items() if p.exists()}))
    raw = subprocess.check_output(['ps', '-axo', 'pid,ppid,etime,command'], text=True)
    processes = [line.strip().replace(str(Path.home()), '<HOME>') for line in raw.splitlines()
                 if ('tools/v16_watch.py' in line or 'scripts/v20/kaggle_job.py' in line
                     or 'caffeinate -i -s' in line or 'bounded_observation.py' in line)
                 and ' -lc ' not in line and 'rg ' not in line]
    quotas = []
    for p in sorted((base.parent/'v21/accounts').glob('*/inventory.json')):
        j = read(p)
        quotas.append(dict(path=str(p),sha256=sha(p),utc=j['utc'],account=j['account'],
                           gpu_hours=j.get('gpu_hours'),status=j['status']))
    stops = [p for p in ('STOP', 'STOP_WATCHER', str(base.parent/'watch/STOP_WATCHER'))
             if Path(p).exists()]
    free = shutil.disk_usage('.').free
    evidence = dict(utc=utc, head=head, prior_state_checkpoint=previous or None,
        head_mismatch=mismatch, jobs=jobs, processes=processes, quota_inventory=quotas,
        free_bytes=free, stop_files=stops, remote_poll_performed=False,
        new_jobs=0,new_metric_calls=0,new_gpu_hours=0)
    evidence['requested_checkpoint_step'] = requested_step
    evidence['active_stop'] = dict(path=str(stop_path),sha256=sha(stop_path)) if active_stop else None
    dest = base.parent/'v21/state-checkpoints'/utc.replace(':','')
    dest.mkdir(parents=True, exist_ok=False)
    evidence_path = dest/'evidence.json'
    evidence_path.write_text(json.dumps(evidence,indent=2)+'\n')
    if mismatch:
        Path('docs/v20/PROGRESS.md').open('a').write(
            f'\n{utc} — STATE HEAD mismatch: prior checkpoint {previous}, live {head}; '
            f'reconciled from saved submission/status/collection receipts in {evidence_path}; '
            'collection hashes verified, no inference from branch labels and no resubmission.\n')
    phase_r_summary = 'No Phase R group verdict yet; F0/F1/F2 remain gated. No partial group statistics.'
    analysis_path = base.parent/'v21/phase-r-final-v1/analysis.json'
    audit_path = base.parent/'v21/phase-r-final-v1/audit.json'
    combined_root = base.parent/'v22/phase-r-combined-v1'
    if (combined_root/'analysis.json').exists():
        analysis_path = combined_root/'analysis.json'
        audit_path = combined_root/'audit.json'
    if analysis_path.exists() and audit_path.exists():
        try:
            analysis, analysis_audit = read(analysis_path), read(audit_path)
            assert analysis['status'] == 'COMPLETE' and analysis_audit['status'] == 'PASS'
            assert len(analysis['sources']) == analysis_audit['sources']
            assert analysis['manifest_sha256'] == analysis_audit['manifest_sha256']
            assert {(r['path'], r['sha256']) for r in analysis['evidence']} == {(r['path'], r['sha256']) for r in analysis_audit['evidence']}
            assert all(sha(r['path']) == r['sha256'] for r in analysis['evidence'])
        except (ValueError, KeyError, AssertionError, OSError):
            phase_r_summary = 'Phase R output exists but is not yet verified for this checkpoint; preserve evidence and keep FGD closed pending reconciliation.'
        else:
            phase_r_summary = ('Phase R: '+analysis['decision_branch']+'; sources='+str(len(analysis['sources']))
                +'; measurement diagnosis='+str(analysis['measurement_check']['requires_diagnosis'])
                +'; extension='+str(analysis['extension_required'])+'. F0/F1/F2 remain unrun; a codec result alone does not satisfy F0 prerequisites. Evidence: '+str(analysis_path))
    f0_jobs = [job for job in jobs if job['name'].startswith(('fgd-f0-', 'dft-f0-'))]
    if f0_jobs:
        phase_r_summary = phase_r_summary.replace('F0/F1/F2 remain unrun',
            'F0 original arms: ' + ', '.join(job['name'] + '=' + job['status'] for job in f0_jobs)
            + '; F1/F2 remain gated pending independent scientific results')
    lines = [
        '# SC203 v21 live state',
        f'Updated UTC: {utc}; overwritten after each step (maximum 60 lines).',
        f'Phase/step: {args.step}',
        f'Exact next action: {args.next}',
        f'Branch: {git("branch", "--show-current")}; last verified pre-checkpoint HEAD: `{head}`.',
        'Checkpoint HEAD: `git log -1 --format=%H -- docs/v21/STATE.md`; compare live HEAD to this resolved hash and verify clean STATE bytes (AUTHORIZATION.md:67).',
        f'Evidence: `{evidence_path}`; status is copied from timestamped receipts, not a new remote poll.',
        f'Disk free: {free/10**9:.3f} GB ({free} bytes); minimum 50 GB (AUTHORIZATION.md:63).',
        f'STOP files present: {json.dumps(stops)}.',
        'Jobs below retain original identities; terminal status does not mean collection is complete.',
        '| Account | Kernel ref / ID | Submitted UTC | Saved status / read UTC | Expected end / session limit | Metadata collection |',
        '|---|---|---|---|---|---|',
    ]
    pending = [j for j in jobs if j['status'] != 'REJECTED_NO_JOB' and (j['collection'] is None or j['status'] not in ('COMPLETE','ERROR','CANCELLED','CANCEL_ACKNOWLEDGED'))]
    display_jobs = jobs if len(jobs) <= 18 else pending
    for j in display_jobs:
        c = j['collection']
        label = f"{c['files_verified']} original member hashes verified (time in evidence)" if c else 'INCOMPLETE / no receipt'
        lines.append(f"| {j['account']} | {j['ref']} / {j['kernel_id']} | {j['submitted_utc']} | {j['status']} / {j['status_utc']} | unknown / {j['session_timeout_s']}s from start | {label} |")
    lines += [f'Job sources: `{base}/<job>/spec.json`, `submission.json`, `submission-intent.json`, `latest-status.json`, `metadata-collection.json` when present; exact hashes in evidence.',
              'Observed local processes (from `ps`, full sanitized commands in evidence):']
    lines += ['Process PIDs: '+', '.join(line.split()[0] for line in processes)+'; complete commands and elapsed times are preserved in the evidence file.']
    lines += ['Blockers: '+(' | '.join(args.blocker) if args.blocker else 'none recorded'),
              'Quota sources: `outputs/v16_20261108T162135Z/v21/accounts/<account>/inventory.json`; historical only, refresh before GPU spend.',
              'Authorization: latest v23 W.1-W.6; active profiles are aajayagh, lquangnhtt, sirvesta128, mnhcutephoomaique, vientaifjs, tietietie, cementtttt, tnpham1710. Earlier extra-account records remain historical; no new use outside the latest eight-profile scope.',
              'v23 execution: ALL training, scoring, analysis, audio/window processing, tests and dataset packaging on Kaggle. Mac: git, code/docs, orchestration and small JSON/log checks only. No bulky audio downloads; <60 GB parks downloads, <50 GB hard stop.',
              'v21c fix-1 — user 2026-11-10 17:54Z: continue; local tooling errors are repairable, not stop reasons. Save multiline helpers under .qa/v21/scripts/, py_compile before execution. Only use the worktree in ONBOARDING_CHECK; preserve collector 13589; one diagnosed dev-1 part 2 recovery permitted.',
              'Forbidden: fresh-test scoring; resubmission; rescoring sealed results; other Kaggle profiles; merge/publication; <50 GB free; killing caffeinate 68504.',
              'Also forbidden: new test audio, test-driven choices, unrelated-project changes; browser/computer control remains stopped by user.',
              phase_r_summary,
              'AMENDMENT-2 (user 2026-11-10 17:24Z): Phase R needs no new audio; metadata has no audio hashes and must never block Phase R. Prior STOP_REPORT is superseded.',
              'FGD train provenance: commit pinned HF revision tree path/size/LFS SHA256 before download; verify stored shard bytes/size; one re-download on mismatch, second mismatch STOP; non-LFS ETag+size marked weaker.',
              'FGD decoded clip first-seen hashes go to registry; reuse must match. Cross-check source IDs and official TRAIN split against verified metadata, zero test/validation. Asset STOP means failure of amendment-2 B.1–B.4.',
              'DO NOT STOP UNTIL DONE (user 2026-11-10 17:07Z; AUTHORIZATION.md persistence amendment).',
              'DONE: F2 freeze/prereg committed+pushed, or evidence-backed stop: non-codec Phase R; F0.1 FAIL; identical prior; root STOP; required asset not hash-verifiable; all six quotas exhausted; required authorization missing; repeated remote/scientific/metric/asset/data-integrity failure only.',
              'Running jobs, phase transitions and diagnosable errors do not end the turn. While waiting: serialized read-only polls <=9 min plus novelty/design, adapter tests after novelty, train metadata audits or next bundles; scientific gates remain closed until met.',
              'Before pausing output: write exact next action here and execute it. Only at DONE finalize STATE/HANDOFF, stop watcher with STOP_WATCHER (not external caffeinate), push and report section 7.',
              'Before each step: append PROGRESS with phase/step, authorization line, duplicate check and account/quota; after it update STATE and commit/push exact task paths.',
              'After compaction/gap >15 min, before submit/download/GPU spend, or uncertainty: read STATE → AUTHORIZATION → HANDOFF_v21 → PROGRESS tail; pull ff-only; reconcile HEAD/receipts before action.',
              'Resume: Read STATE → AUTHORIZATION → HANDOFF → PROGRESS and pull/reconcile; continue Phase R original collections and HANDOFF steps 2–6 across six accounts. Amendment-2 supersedes the audio-hash stop; no fresh-test scoring.']
    if active_stop:
        lines = [('Resume: Explicit continuation is required after the repeated remote DNS stop; '
                  'read STATE, AUTHORIZATION, HANDOFF and STOP_REPORT; reconcile any collector HEAD advances first.')
                 if line.startswith('Resume:') else line.replace(
                     'Prior STOP_REPORT is superseded.',
                     'Historical audio-provenance stops are superseded; the current remote DNS STOP_REPORT remains active.')
                 for line in lines]
    if overnight:
        replacements = {
            'Blockers:': 'Parked items: docs/v21/BLOCKED.md; blockers gate their action/branch only. Current operation notes: '+(' | '.join(args.blocker) if args.blocker else 'none'),
            'AMENDMENT-2': 'Provenance: Phase R uses existing outputs/caches. New train audio requires committed pinned HF revision/LFS path-size-hash, verification and decoded-clip reuse receipts; unverifiable assets are parked.',
            'FGD train provenance:': None,
            'FGD decoded clip': None,
            'DO NOT STOP': 'v21c fix-3 / section 5e — user 2026-11-10 19:08Z: overnight never-idle. Soft blockers => PARK + MOVE ON; scientific gates stay branch-local; preserve all hard boundaries.',
            'DONE:': 'Queue: Phase R > research 5d > FGD design/code/tests > train/LFS manifests > gated F0 bundle > train M1/B1-0 > report/figures > paper/related work.',
            'Before pausing output:': 'If nothing runnable: poll <=9 min, update STATE and hourly PROGRESS/HANDOFF; do not end merely for infrastructure, quota, permission or scientific-gate blockers.',
            'Resume:': 'Resume: Read STATE -> AUTHORIZATION -> HANDOFF -> PROGRESS, pull/reconcile receipts/HEAD, choose the highest-value unblocked section-5e item; park failures and continue.',
        }
        updated = []
        for line in lines:
            found = next((key for key in replacements if line.startswith(key)), None)
            if found is None:
                updated.append(line)
            elif replacements[found] is not None:
                updated.append(replacements[found])
        lines = updated
        lines.insert(10, f'All {len(jobs)} tracked job identities and receipt hashes are in the evidence file; terminal rows may be compacted here.')
    if len(lines) > 60:
        # Compact only the display: preserve every original job field and
        # the complete per-job evidence in the timestamped JSON above.
        table_start = next(i for i, line in enumerate(lines) if line.startswith('| Account |'))
        table_end = next(i for i in range(table_start + 2, len(lines)) if not lines[i].startswith('|'))
        groups = {}
        for job in display_jobs:
            groups.setdefault(job['account'], []).append(job)
        compact = []
        for account, group in groups.items():
            columns = [[account], [], [], [], [], []]
            for job in group:
                collected = job['collection']
                columns[1].append(f"{job['ref']} / {job['kernel_id']}")
                columns[2].append(job['submitted_utc'])
                columns[3].append(f"{job['status']} / {job['status_utc']}")
                columns[4].append(f"unknown / {job['session_timeout_s']}s from start")
                columns[5].append(f"{collected['files_verified']} original member hashes verified (time in evidence)" if collected else 'INCOMPLETE / no receipt')
            compact.append('| ' + ' | '.join('<br>'.join(column) for column in columns) + ' |')
        lines[table_start + 2:table_end] = compact
    assert len(lines) <= 60, len(lines)
    state.write_text('\n'.join(lines)+'\n')
    if args.handoff:
        handoff = Path('docs/v21/HANDOFF_v21.md')
        existing = handoff.read_text()
        marker = '\n## Archived onboarding handoff\n'
        historical = existing.split(marker,1)[-1] if marker in existing else existing
        current = '# SC203 v21 handoff — '+('active repeated-remote-failure stop' if active_stop else 'overnight section-5e continuation' if overnight else 'live Phase R continuation')+'\n\n'
        current += f'Updated {utc}. Current authority and actions are in STATE.md; older narrative below is archived and superseded where it conflicts.\n\n'
        current += '\n'.join(lines[2:])+'\n\n'
        current += 'Authorization carried forward: latest v23 eight-profile scope only (six named profiles plus cementtttt and tnpham1710); real quota and complete-session feasibility, <=8 logged T4-hours per F0 arm including attempts and about 60 total for F1. Phase R is complete; independent F0/F1 gates still apply on official TRAIN. All compute and tests run on Kaggle; Mac edits/orchestrates and checks small metadata/logs only. Use existing caches; never resubmit original jobs. Selected train audio retains the pinned revision and hash receipts. No bulky Mac audio; <60 GB parks downloads and <50 GB is a hard stop. No new test audio, test-driven choice, fresh-test G4 scoring, duplicate sealed metrics, merge/publication; preserve the private draft PR and external awake process. State/commit/push every step and handoff at least hourly.\n\n'
        current += 'Preparation sources: docs/v20/HANDOFF_v20.md immediate steps 2–6 and scripts/v20/prepare_codec_score.py. Do not package or submit dev-2 ablation again. Sharing method and evidence: docs/v21/KAGGLE_SHARING.md; the installed SDK supports user/group IAM; inspect v21/private-grants receipts for applied owner-side policies and recipient-verification receipts for effective access. Never infer recipient access from an owner-side write alone; retain original source owners and verify every required asset before a new account job. No UI control or foreign groups/profiles.\n'
        handoff.write_text(current+marker+historical)
    print(json.dumps(dict(state=str(state),lines=len(lines),evidence=str(evidence_path),
                          head=head,head_mismatch=mismatch,free_GB=free/10**9)))


if __name__ == '__main__':
    main()
