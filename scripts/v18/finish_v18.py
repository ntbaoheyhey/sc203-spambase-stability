"""Close v18 at its explicit second-S2-failure boundary; no scientific execution."""
import argparse
from datetime import datetime
import fcntl
import json
from pathlib import Path
import subprocess

from common import OUT, artifact, now, read
from close_validation import committed, fresh

DOCS = Path('docs/v16')
V18 = OUT/'v18'


def git(*args):
    return subprocess.check_output(['git', *args], text=True).strip()


def stamp(value):
    return datetime.fromisoformat(value.replace('Z', '+00:00'))


def stop_watcher():
    assert not Path('STOP').exists()
    committed(DOCS/'B1_TEST_REPORT.md')
    committed(V18/'s2-second-failure.json')
    assert read(V18/'s2-second-failure.json')['status'] == 'SECOND_FAILURE_STOP'
    daemon = read(OUT/'watch/daemon.json')
    process = subprocess.run(['ps', '-p', str(daemon['pid']), '-o', 'command='],
                             capture_output=True, text=True)
    assert process.returncode == 0 and 'tools/v16_watch.py' in process.stdout
    registry = OUT/'watch/v18-processes.json'
    value = read(registry)
    value['processes']['s2'] = dict(pid=read(V18/'s2-execution/child.json')['pid'],
                                  signature='scripts/v16/b1_official_analysis.py')
    value['registration_note'] = ('S2 wrapper was registered at launch; child identity '
        'added after its 1.4-second failure was observed. Both have exited.')
    temp = registry.with_suffix('.tmp')
    temp.write_text(json.dumps(value, indent=2)+'\n')
    temp.replace(registry)
    fresh(OUT/'watch/STOP_WATCHER', 'v18 reached its authorized second-S2-failure stop; close watcher cleanly.\n')
    fresh(V18/'watcher-stop-intent.json', dict(utc=now(), pid=daemon['pid'],
        mechanism='watch/STOP_WATCHER', signals_sent=0, automatic_restart=False))
    print('Clean stop requested; verify exit before final report.')


def finish():
    assert not Path('STOP').exists()
    daemon = read(OUT/'watch/daemon.json')
    process = subprocess.run(['ps', '-p', str(daemon['pid']), '-o', 'command='],
                             capture_output=True, text=True)
    assert process.returncode != 0, 'Watcher PID still exists; do not finalize'
    with (OUT/'local-only/watch/singleton.lock').open('a') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
    ticks = [json.loads(line) for line in (OUT/'watch/status.jsonl').read_text().splitlines()]
    ticks = [r for r in ticks if stamp(r['utc']) >= stamp(daemon['utc'])]
    final_tick = ticks[-1]
    assert final_tick['watcher_status'] == 'STOPPED_CLEANLY'
    assert 'STOPPED_CLEANLY' in (DOCS/'WATCH_STATUS.md').read_text()
    assert not any(final_tick['alive'].values())
    config = read(Path('tools/v16_watch_config.json'))
    assert config['s2_auto_launch'] is False
    tick_gaps = [(stamp(b['utc'])-stamp(a['utc'])).total_seconds()
                 for a, b in zip(ticks, ticks[1:])]
    assert max(tick_gaps, default=0) < 660
    stop_receipt = dict(utc=now(), status='STOPPED_CLEANLY', pid=daemon['pid'],
        process_exit_observed=True, singleton_lock_unheld=True, signals_sent=0,
        intent=artifact(V18/'watcher-stop-intent.json'),
        stop_flag=artifact(OUT/'watch/STOP_WATCHER'),
        watch_status=artifact(DOCS/'WATCH_STATUS.md'))
    stop_receipt.update(watch_ticks=len(ticks), max_tick_gap_seconds=max(tick_gaps, default=0))

    baseline = read(V18/'completion-boundaries.json')
    assert artifact(baseline['journal_unchanged']['path']) == baseline['journal_unchanged']
    checked_paths = baseline['checked_paths']
    analysis_paths = ['scripts/v16/'+s+'.py' for s in (
        'b1_official_analysis', 'b1_complete_analysis', 'b1_analysis_contract',
        'b1_aggregate_statistics', 'b1_statistics', 'b1_decision_rules',
        'b1_report_export', 'b1_group_cache', 'b1_parallel_aggregates')]
    assert not git('diff', '7f354354', '--', *checked_paths, *analysis_paths)
    for pin in read(OUT/'b1-official-validation/binding.json')['sources']:
        assert artifact(pin['path']) == pin
    metrics = OUT/'local-only/b1-official-validation/execution/metrics'
    counts = dict(metric_intents=len(list(metrics.glob('*/intent.json'))),
                  metric_results=len(list(metrics.glob('*/result.json'))))
    assert all(counts[k] == baseline[k] for k in counts)
    missing = sorted((artifact(p) for p in metrics.glob('*/intent.json')
                      if not (p.parent/'result.json').exists()), key=lambda p:p['path'])
    assert missing == baseline['unresolved_intents']
    assert not any(Path(p).exists() for p in baseline['cstar_test_directories_absent'])
    frozen = read(Path('FROZEN_SELECTION_v18.json'))
    committed('FROZEN_SELECTION_v18.json')
    committed(DOCS/'PREREG_v18_CSTAR.md')
    for pin in frozen['implementations']:
        assert artifact(pin['path']) == pin
    assert frozen['selected_test_scored'] is False
    s2 = read(V18/'s2-second-failure.json')
    assert s2['status'] == 'SECOND_FAILURE_STOP'
    assert len(list((OUT/'b1-official-analysis/attempts').iterdir())) == 2
    assert not any(Path(p).exists() for p in s2['absent_outputs'])
    for key in ('old_binding', 'second_intent', 'wrapper_result', 'log'):
        assert artifact(s2[key]['path']) == s2[key]

    access = read(V18/'s2-diagnosis/access-intent.json')
    order = [access[k]['commit'] for k in ('selection_report', 'preregistration', 'freeze')]
    for a, b in zip(order, order[1:]):
        subprocess.run(['git', 'merge-base', '--is-ancestor', a, b], check=True)
    assert stamp(git('show', '-s', '--format=%cI', order[-1])) < stamp(access['utc'])
    state_commit = git('log', '--reverse', '--format=%H', '--', 'docs/v16/V18_STATE_CHECK.md').splitlines()[0]
    assert stamp(git('show', '-s', '--format=%cI', state_commit)) < stamp(daemon['utc'])
    assert stamp(git('show', '-s', '--format=%cI', state_commit)) < stamp(read(V18/'validation-launch.json')['utc'])
    handoffs = [dict(zip(('commit', 'utc'), line.split('|'))) for line in
        git('log', '--reverse', '--format=%H|%cI', '7f354354..HEAD', '--', 'docs/v16/HANDOFF_v18.md').splitlines()]
    boundaries = [stamp(h['utc']) for h in handoffs]+[stamp(now())]
    gaps = [(b-a).total_seconds() for a, b in zip(boundaries, boundaries[1:])]
    assert max(gaps) <= 3600
    cpu = read(V18/'cpu-accounting.json')
    assert not cpu['pending_stages'] and cpu['new_gpu_hours'] == 0
    for pin in cpu['gpu_ledger_evidence']:
        assert artifact(pin['path']) == pin
    selection = read(OUT/'b1-official-validation/selection.json')
    assert selection['evaluated'] == 147 and selection['unavailable'] == 3
    assert selection['counts']['complete'] == 148 and selection['counts']['failed'] == 2
    outer = read(OUT/'completed-validation-analysis/outer-procedure.json')['pooled']
    comp = read(V18/'comp-audit-v2/verdict.json')
    assert comp['verdict'] == 'NO_MEASUREMENT_BUG_FOUND_REAL_EFFECT'
    fresh(V18/'watcher-stop.json', stop_receipt)
    audit = dict(utc=now(), status='PASS', mode='AUTHORIZED_SECOND_S2_FAILURE_STOP',
        state_check_commit=state_commit, preregistration_access_commit_order=order,
        first_instrumented_error_access_utc=access['utc'],
        access_audit_limitation='Instrumented access and agent attestation, not an OS-wide access log',
        unchanged_binding_paths=checked_paths, unchanged_statistics_paths=analysis_paths,
        diff_base='7f354354', scientific_diff_empty=True, metric_counts=counts,
        unresolved_intents=missing, original_slots=selection['counts'],
        final_candidates=dict(EVALUATED=147, UNAVAILABLE=3),
        handoffs=handoffs, maximum_handoff_gap_seconds=max(gaps),
        cadence_scope='Active authorized v18 run after historical STOP clearance; ending at this audit',
        watcher_stop=artifact(V18/'watcher-stop.json'), s2_stop=artifact(V18/'s2-second-failure.json'),
        cpu_accounting=artifact(V18/'cpu-accounting.json'), cstar_test_score_exists=False,
        new_gpu_hours=0)
    fresh(V18/'final-audit.json', audit)
    fresh(V18/'github-final-status.json', dict(recorded_utc=now(),
        repository='ntbaoheyhey/sc203-spambase-stability', visibility='private',
        pr_number=4, state='open', draft=True, merged=False,
        source='Read-only GitHub get_pr_info/get_repo responses observed during this finalization; this timestamp records the note, not the connector request',
        metadata_mutated=False, messages_or_comments_sent=False))

    evidence = {
        'A1': ['V18_STATE_CHECK.md', str(V18/'state-check.json'), str(V18/'final-audit.json')],
        'A2': ['V18_FINAL_AVAILABILITY_AMENDMENT.md', 'V18_FINAL_COMPARISON.md', str(V18/'completion-boundaries.json')],
        'A3': ['V18_COMP_GUARD_DIAGNOSIS.md', str(V18/'comp-audit-v2/controls.json'), str(V18/'comp-audit-v2/ledger.json')],
        'A4': [str(V18/'final-audit.json'), 'OPERATIONAL_DEVIATIONS.md'],
        'A5': ['PREREG_v18_CSTAR.md', 'FROZEN_SELECTION_v18.json', str(V18/'s2-diagnosis/access-intent.json')],
        'A6': ['V18_S2_DIAGNOSIS.md', 'B1_TEST_REPORT.md', str(V18/'s2-second-failure.json')],
        'A7': [str(V18/'final-audit.json'), str(V18/'cpu-accounting.json')],
        'A8': ['WATCH_STATUS.md', str(V18/'watcher-stop.json'), str(V18/'final-audit.json')],
    }
    explanations = {
        'A1': 'State check committed before either restart; unchanged journal and content-addressed index timeline explain successive 112/124 counts. Final indexes are not journal events.',
        'A2': 'PASS under explicit user amendment: original 148 COMPLETE + 2 FAIL; 147 EVALUATED + 3 UNAVAILABLE. The original exact-two-UNAVAILABLE wording is FAIL.',
        'A3': 'All measurement/identity/normalization/export checks and mechanism delivered; independent synthetic arithmetic matches upstream. No measurement bug found.',
        'A4': 'Scientific binding/statistics/policy diffs are empty; only provenance checking changed. No measurement fix or threshold change.',
        'A5': 'Selection, preregistration and freeze committed in order before instrumented error access; agent attestation is not an OS-wide access audit.',
        'A6': 'PASS for the explicitly permitted clear second-failure stop; exactly one rerun. Numerical S2 completion FAIL; all fixed-B1 scientific verdicts NA.',
        'A7': 'No C* test score or selected-test directory; zero new GPU hours and unchanged ledgers.',
        'A8': 'Watcher kept alive for active run and cleanly exited through STOP_WATCHER. Ten-minute snapshots and committed handoff cadence checked; no process killed.',
    }
    items = {key:dict(status='PASS', explanation=explanations[key], evidence=[
        str(DOCS/p) if '/' not in p and p != 'FROZEN_SELECTION_v18.json' else p
        for p in paths]) for key, paths in evidence.items()}
    items['A2'].update(original_wording_status='FAIL', user_amended_status='PASS',
                       amendment='Duyệt 3 UNAVAILABLE, tiếp tục')
    items['A6'].update(numerical_completion_status='FAIL', fixed_B1_verdict_status='NA')
    items['A9'] = dict(status='PASS', self_grade_out_of_10=7,
        rationale='Validation/locks/evidence complete and stopping rules respected, but fixed-B1 inference remains unavailable after an avoidable binding-preflight omission; preparation mistakes disclosed.',
        lines=[key+': '+explanations[key] for key in evidence])
    acceptance = dict(utc=now(), status='PASS',
        interpretation='Completion contract passes only with explicit A2 amendment and the allowed second-S2-failure stop; this is not scientific success.',
        original_unamended_contract_status='FAIL', scientific_fixed_B1_verdict=None,
        mode='AUTHORIZED_SECOND_S2_FAILURE_STOP', items=items, new_gpu_hours=0,
        cstar_test_scored=False, publication_verification='Verify this file and REPORT_v18.md at the final remote commit; no self-referential commit hash is invented.')
    fresh(DOCS/'ACCEPTANCE_v18.json', acceptance)
    chosen = selection['validation_summary']
    lines = ['# SC203 v18 — validation closed; fixed-B1 analysis stopped', '',
        'Verified endpoint: validation, compression diagnosis, C* preregistration and freeze are complete. S2 failed on its only permitted rerun, so the fixed-B1 scientific verdict is unavailable. The watcher has exited cleanly. No C* test scoring is authorized or present.', '',
        '## Counts and missing requests', '',
        '112 and 124 were successive final-comparison index counts: 111 evaluated + 1 unavailable, then 122 evaluated + 2 unavailable. The unchanged 599-event trial journal had already resolved 150 slots. The new result after recovery has a valid content-addressed index/artifact hash; final comparisons do not append journal trial events. The precise time of the earlier chat report is inferred, not independently verified.', '',
        'Final: 150 slots = 148 COMPLETE + 2 FAIL; final union = 147 EVALUATED + 3 UNAVAILABLE. Slots 0/4 lost persistence at capacity guards; slot 37 lost persistence at the historical user STOP. The user approved the exact third missing request. No request is repeated or imputed. Original A2 wording fails; the amended A2 passes. See V18_STATE_CHECK.md and V18_FINAL_COMPARISON.md.', '',
        '## Compression and C*', '',
        f"No measurement bug found. Outer-CV compression guard {comp['outer_guard']['normalized_deterioration']:.9f} exceeds 0.05. Independent synthetic compressor/gain/identity arithmetic agrees with upstream and wrapper within 1e-12; paired PCM identity, common support, reference C, fitting-only denominators and export checks pass. The amplitude-sensitive metric is unchanged. Descriptive evidence supports lost dynamics correction from constrained transfer gain; it does not isolate a causal effect of one parameter.", '',
        f"Frozen C*: `{json.dumps(frozen['config'], sort_keys=True)}`; SHA256 `{frozen['config_sha256']}`; label **{frozen['scientific_label']}**. Preregistration commit {order[1][:8]}, freeze commit {order[2][:8]}. A future all-seven-criteria pass can only be an exploratory pass under this label.", '',
        '| Quantity | Selected validation (optimistic) | Outer CV (procedure estimate) |',
        '|---|---:|---:|']
    for key in ('ssim', 'delta_ssim', 'pq', 'delta_pq'):
        lines.append(f"| {key} | {chosen[key]:.9f} | {outer[key]:.9f} |")
    lines += ['',
        'Outer CV estimates the selection procedure with fold-specific configurations, not C* itself. Only 3/5 folds are feasible. Full 12-attribute guards and unchanged official fANOVA/PED-ANOVA are in V18_FINAL_COMPARISON.md; alpha remains most important. Seven labels absent from validation remain a separate preregistered test stratum: small, big, mix, real, volume, stereo, clip. Prior pilot exposure and missingness limitations remain disclosed.', '',
        '## Fixed-B1 S2 stop', '',
        'The first failure was an incorrect path-equality check on three byte-identical VAE cache aliases. Full metadata verification covered 1,400 samples and 39,200 request references; seven generated-content tests passed. After committing the check-only repair, the one rerun failed on `Immutable controller document differs`: its new checker hash conflicts with the retained immutable analysis binding. This was an avoidable preflight omission. It happened before numerical imports, collection verification or group calculation. The outer wrapper records FAIL; no inner result was fabricated, binding replaced or third attempt launched.', '',
        'Both B1-0 and B1-C: all seven criteria **NA**, not scientific FAIL. All, Single/Double/Triple, all 19 types, strongest/weakest type CIs, Holm results and comparisons against residual lambda=1 and blend 0.5 are unavailable. There are no S2 figures/groups to review. B1_TEST_REPORT.md records this boundary; FIDELITY_BUDGET.md preserves baseline numbers and marks each B1 recovery cell NA. The 23 groups, 1,000 source resamples, Holm 4,600, amendment and tolerances remain unchanged.', '',
        '## Deviations and resources', '',
        'Disclosed deviations: approved third unavailable request; diagnostic NPY-container hash check corrected once; final validation resource-report serialization recovered from durable metadata without reselection; retention parent directory fixed before one recovery; S2 path-alias repair followed by mandatory second-failure stop; scratch quoting/path/publication preparation errors. Original failure receipts are preserved. Detailed causes and tests: OPERATIONAL_DEVIATIONS.md.', '',
        f"Measured v18 CPU lower bound: **{cpu['measured_cpu_hours_lower_bound']:.9f} hours** across disjoint instrumented stages. Exact CPU total is unavailable: failed initial diagnostic, imports/tests, watcher, shell/Git and reporting overhead are not fully instrumented. This is not historical B1 campaign CPU time. New GPU: **0 hours**. Ledger unchanged: **{cpu['gpu_ledger_t4_hours_unchanged']} / {cpu['gpu_gate_t4_hours']} T4-hours**, including historical provisional reservations.", '',
        f"Watcher stopped through STOP_WATCHER; exit and unlocked singleton observed. Maximum snapshot gap {max(tick_gaps, default=0):.1f} seconds; maximum committed handoff gap through final audit {max(gaps):.1f} seconds. No kill signal was sent. PR #4 remains private/open/draft; no merge, comment, message or PR metadata update occurred. Unrelated worktree changes are preserved.", '',
        '## Acceptance and next boundary', '',
        'ACCEPTANCE_v18.json reports PASS only for the amended completion contract, explicitly accepting the specified S2 stop alternative. Original unamended A2 is FAIL; numerical S2 completion is FAIL; scientific fixed-B1 verdicts are NA. Self-grade: 7/10. A1–A8 explanations and evidence are retained individually. Final audit: `outputs/v16_20261108T162135Z/v18/final-audit.json`.', '',
        'Có duyệt PREREG C* đã khóa và chấm C* trên test đúng một lần không?', '',
        'No approval is inferred from earlier validation-continuation approval. The frozen artifact requires a separate exact-once Mac test authorization. v18 also does not authorize a third fixed-B1 S2 attempt.', '']
    fresh(DOCS/'REPORT_v18.md', '\n'.join(lines))
    handoff = DOCS/'HANDOFF_v18.md'
    prior = handoff.read_text()
    heading = '# v18 handoff — completed at the authorized second-S2-failure stop\n\n'
    latest = f"## Final checkpoint — {now()}\n\nValidation is closed (147 EVALUATED + 3 approved UNAVAILABLE; slots 148 COMPLETE + 2 FAIL). Compression is a real effect under the locked metric. C* is committed/frozen as EXPLORATORY. S2 exhausted its single rerun and stopped on the immutable checker binding before statistics; fixed-B1 criteria and comparisons remain NA. Watcher {daemon['pid']} is STOPPED_CLEANLY and its exit was observed. REPORT_v18.md and ACCEPTANCE_v18.json are generated from the durable receipts and await the final commit/push. Do not restart watcher or S2; §8 uses its explicit second-failure-stop alternative. No C* test score or approval exists. The only next scientific boundary is explicit user approval of the locked C* test pass; a third S2 attempt is separately unauthorized. RESUME_v18.txt retains the exact requested prompt, but §8 is now closed and does not authorize restarting work.\n\n"
    handoff.write_text(heading+latest+prior)
    with (DOCS/'V18_PROGRESS.md').open('a') as stream:
        stream.write(f"| {now()} | v18 completion boundary reached | 150/150 slots and final indexes; 1/1 S2 rerun exhausted; rate 0; no remaining authorized compute ETA | Watcher cleanly exited; report/acceptance generated; final publication next. Fixed-B1 verdict NA; C* test approval pending. |\n")
    print(json.dumps(dict(status='FINAL_REPORTS_READY', cpu_hours_lower_bound=cpu['measured_cpu_hours_lower_bound'], self_grade=7)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['stop-watcher', 'report'])
    args = parser.parse_args()
    stop_watcher() if args.stage == 'stop-watcher' else finish()
