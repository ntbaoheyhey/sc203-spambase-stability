"""Generate v19 acceptance and summary from terminal receipts; no experiment IO."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
from common import OUT, artifact, now, read
from metadata import fresh

ROOT = OUT / 'v19'
DOCS = Path('docs/v16')


def fmt(v):
    return 'NA' if v is None else f'{v:.6f}'


def delta(r):
    return ' / '.join(fmt(r.get(k)) for k in ('delta_method_minus_comparator', 'ci_low', 'ci_high'))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--closed', action='store_true')
    args = parser.parse_args()
    a = read(ROOT/'part-a-result.json')
    scoring = read(ROOT/'selected-run-result.json')
    analysis_path = ROOT/'selected-analysis-result.json'
    b = read(analysis_path) if analysis_path.exists() else scoring
    complete = b['status'] == 'COMPLETE_PENDING_VISUAL_QA'
    assert a['status'] in ('COMPLETE', 'STOPPED')
    assert complete or b['status'] == 'STOPPED_PART_B', 'Part B is still pending'
    if complete:
        qa = read(ROOT/'selected-review.json')
        assert qa['status'] == 'PASS' and qa['groups_reviewed'] == 23
        assert len(qa['figure_reviews']) >= 2
        for pin in qa['evidence']:
            assert artifact(pin['path']) == pin
    stamp = now()
    auth = read(ROOT/'authorization.json')
    since = datetime.fromisoformat(auth['utc'])
    s2_intent = read(ROOT/'s2-official-intent.json')
    s2 = read(ROOT/'s2-run-result.json')
    b_intent = read(ROOT/'selected-official-intent.json')
    s2_attempts = [p for p in (OUT/'b1-official-analysis/attempts').glob('*/intent.json')
                   if datetime.fromisoformat(read(p)['utc']) >= since]
    assert len(s2_attempts) == 1 and s2['official_v19_attempts'] == 1
    assert len(list((OUT/'b1-selected-test/attempts').glob('*/intent.json'))) == 1
    assert b_intent['selected_test_passes'] == 1
    diff = read(ROOT/'s2-binding-diff.json')
    assert diff['scientific_diff_empty'] and len(diff['changes']) == 1
    for pin in diff['unchanged_paths']:
        assert artifact(pin['path']) == pin
    assert read(ROOT/'s2-preflight/0001/result.json')['status'] == 'PASS'
    assert read(ROOT/'s2-fixtures/0000/result.json')['status'] == 'PASS'
    assert read(ROOT/'selected-preflight/0000/result.json')['status'] == 'PASS'
    assert datetime.fromisoformat(a['utc']) < datetime.fromisoformat(b_intent['utc'])
    # Receipts retain commit references from before execution; verify their ancestry.
    provenance = []
    for intent in (s2_intent, b_intent):
        pins = list(intent.get('prerequisites', []))
        pins += [intent[key] for key in ('preflight', 'part_a') if key in intent]
        for pin in pins:
            if pin and 'commit' in pin:
                subprocess.run(['git','merge-base','--is-ancestor',pin['commit'],'HEAD'], check=True)
                committed_at = subprocess.check_output(['git','show','-s','--format=%cI',pin['commit']], text=True).strip()
                assert datetime.fromisoformat(committed_at) < datetime.fromisoformat(intent['utc'])
                raw = subprocess.check_output(['git','show',pin['commit']+':'+pin['path']])
                import hashlib
                assert hashlib.sha256(raw).hexdigest() == pin['sha256']
                provenance.append(pin)
    ledgers = read(OUT/'v18/cpu-accounting.json')['gpu_ledger_evidence']
    assert all(artifact(p['path']) == p for p in ledgers)
    cpu = []
    for stage, path in (
        ('S2 attempt', ROOT/'s2-run-result.json'),
        ('Fixed RMS', ROOT/'rms-fixed/result.json'),
        ('Selected scoring', ROOT/'selected-run-result.json'),
        ('Selected analysis', ROOT/'selected-analysis-result.json'),
        ('Selected RMS', ROOT/'rms-selected/result.json')):
        if path.exists():
            row = read(path)
            if 'cpu_seconds_lower_bound' in row:
                cpu.append(dict(stage=stage, seconds=row['cpu_seconds_lower_bound'], evidence=artifact(path)))
    cpu_hours = sum(r['seconds'] for r in cpu)/3600
    snapshots = [json.loads(s) for s in (OUT/'watch/status.jsonl').read_text().splitlines() if s.strip()]
    snapshots = [r for r in snapshots if datetime.fromisoformat(r['utc']) >= since]
    watch_times = [datetime.fromisoformat(r['utc']) for r in snapshots]
    max_watch_gap = max([(b-a).total_seconds() for a,b in zip(watch_times,watch_times[1:])], default=0)
    handoff_times = subprocess.check_output(['git','log','--format=%cI','7001cd5f..HEAD','--',
        'docs/v16/HANDOFF_v19.md'], text=True).splitlines()
    handoff_times = sorted([since, *[datetime.fromisoformat(t) for t in handoff_times], datetime.fromisoformat(stamp)])
    max_handoff_gap = max((b-a).total_seconds() for a,b in zip(handoff_times,handoff_times[1:]))
    clean_stop = snapshots[-1].get('watcher_status') == 'STOPPED_CLEANLY'
    watcher_pid = read(OUT/'watch/daemon.json')['pid']
    p = subprocess.run(['ps','-p',str(watcher_pid),'-o','stat=,command='], capture_output=True, text=True)
    watcher_alive = p.returncode == 0 and 'tools/v16_watch.py' in p.stdout and not p.stdout.lstrip().startswith('Z')
    if args.closed:
        assert clean_stop and not watcher_alive
        assert (OUT/'watch/STOP_WATCHER').exists()
    else:
        assert watcher_alive
    rows = []
    def add(key, status, explanation, evidence):
        rows.append(dict(id=key, status=status, explanation=explanation, evidence=evidence))
    add('V1','PASS','Checker-only binding diagnosis/amendment committed before the sole S2 run; scientific diff empty.',
        ['docs/v16/V19_S2_BINDING_DIAGNOSIS.md','docs/v16/S2_BINDING_AMENDMENT_v19.md',str(ROOT/'s2-binding-diff.json'),str(ROOT/'s2-official-intent.json')])
    add('V2','PASS','Zero-numerical preflight and synthetic entry-point fixture passed before S2. Their downstream schema-coverage limitation is disclosed.',
        [str(ROOT/'s2-preflight/0001/result.json'),str(ROOT/'s2-fixtures/0000/result.json'),'docs/v16/V19_S2_STOP_DIAGNOSIS.md'])
    add('V3','PASS','Exactly one official S2 attempt in v19 (0002); zero groups; no fourth attempt.',
        [str(ROOT/'s2-run-result.json')])
    add('V4','PASS','Documented Part A stop: all seven confirmatory criteria and all 23 groups are NA; recovery column remains NA.',
        ['docs/v16/B1_TEST_REPORT.md','docs/v16/FIDELITY_BUDGET.md',str(ROOT/'part-a-result.json')])
    add('V5','PASS','One C* pass, after Part A ended; frozen configuration, implementations, model and environment verified before scoring.',
        [str(ROOT/'selected-official-intent.json'),str(ROOT/'selected-preflight/0000/result.json'),str(ROOT/'selected-run-result.json')])
    add('V6','PASS' if complete else 'NA',
        'EXPLORATORY report covers every group and all seven criteria; seven validation-absent labels retain raw errors and unresolved normalization.' if complete else
        'Part B stopped after metric output; no complete exploratory seven-criterion assessment is available.',
        ['docs/v16/CSTAR_TEST_REPORT_v19.md',str(ROOT/'selected-review.json')] if complete else ['docs/v16/V19_CSTAR_STOP_DIAGNOSIS.md'])
    rms_done = (ROOT/'rms-selected/result.json').exists() and read(ROOT/'rms-selected/result.json')['status']=='PASS'
    add('V7','PASS' if rms_done else 'NA','Descriptive RMS and existing compression errors, without changing any criterion.',
        ['docs/v16/RMS_LEVEL_NOTE_v19.md',str(ROOT/'rms-fixed/result.json')]+([str(ROOT/'rms-selected/result.json')] if rms_done else []))
    add('V8', ('PASS' if max_handoff_gap <= 3600 and max_watch_gap <= 660 else 'FAIL') if args.closed else 'NA',
        f'Watcher clean exit observed: {clean_stop}; maximum snapshot gap {max_watch_gap:.1f}s; maximum committed handoff gap {max_handoff_gap:.1f}s.'+
        ('' if args.closed else 'Clean shutdown is pending; run is not closed.'),
        ['docs/v16/WATCH_STATUS.md','docs/v16/HANDOFF_v19.md',str(OUT/'watch/status.jsonl'),str(ROOT/'watcher-controls.json')])
    add('V9','PASS','Mac CPU only; zero new GPU/Kaggle; historical ledger bytes unchanged.',
        [p['path'] for p in ledgers]+[r['evidence']['path'] for r in cpu])
    grade = 8 if complete and all(r['status']=='PASS' for r in rows) else 7 if complete else 6
    acceptance = dict(utc=stamp, status='CLOSED' if args.closed else 'PENDING_WATCHER_SHUTDOWN',
        parts=dict(A=a['status'], B='COMPLETE' if complete else 'STOPPED'),
        scientific_labels=dict(fixed='CONFIRMATORY verdict unavailable', selected='EXPLORATORY'),
        checks=rows, V10=dict(self_grade_out_of_10=grade, lines=[r['id']+': '+r['status']+' — '+r['explanation'] for r in rows],
            reason='Operational acceptance is separate from method efficacy. S2 remains unavailable because the preflight/fixture missed a downstream schema assumption.'),
        measured_cpu_hours_lower_bound=cpu_hours, cpu_stages=cpu,
        cpu_exclusions=['Uninstrumented imports/fixtures/preflights, watcher, Git, report generation and orchestration'],
        gpu_ledger_t4_hours='35.495520381984445087', gpu_gate_t4_hours=58, new_gpu_hours=0,
        max_watch_gap_seconds=max_watch_gap, max_handoff_gap_seconds=max_handoff_gap,
        watcher_clean_exit_observed=bool(clean_stop and not watcher_alive), provenance=provenance)
    lines = ['# SC203 v19 report', '', 'Part A: **STOPPED**. Fixed B1-0/B1-C confirmatory C1–C7 are all **NA**. The third and final authorized attempt failed on missing Step 0 ready_for_B1 after verification/imports, before any group calculation. No strongest/weakest type, CI, residual comparison or blend comparison can be claimed. No fourth attempt was made.', '',
        'Complete fixed-B1 stop report: [B1_TEST_REPORT.md](B1_TEST_REPORT.md). Fidelity recovery remains NA in [FIDELITY_BUDGET.md](FIDELITY_BUDGET.md).', '']
    if complete:
        dest=OUT/'b1-selected-analysis/attempts/0000'
        analysis=read(dest/'analysis.json'); decisions=read(dest/'decisions.json')
        allrow=next(r for r in decisions['groups'] if r['group']=='All')
        contrasts={r['contrast_id']:r for r in analysis['contrasts']}
        guard=next(r for r in analysis['guard_groups'] if r['group']=='All')['branches']['B1-selected']
        comp=next(r for r in guard['attributes'] if r['attribute']=='comp')
        lines += ['Part B: **COMPLETE — EXPLORATORY C***. 1,400/1,400 samples, 200 sources; one test pass, 23 groups, 1,000 source resamples, seed 20261108, separate 2,300-slot Holm family. All-group machine verdict: **'+allrow['status']+'**. This is not confirmatory evidence.', '',
            '| Criterion | C* EXPLORATORY |','|---|---|']
        for i in range(1,8):
            lines.append('| C'+str(i)+' | '+allrow['criteria'][str(i)]['status']+' |')
        lines += ['', 'All delta SSIM / CI low / CI high: '+delta(contrasts['All|ssim|B1-selected|sonicmaster'])+
            '; delta PQ / CI low / CI high: '+delta(contrasts['All|pq|B1-selected|sonicmaster'])+'.',
            'Compression: raw C* error '+fmt(comp['candidate_mean_error'])+', S '+fmt(comp['baseline_mean_error'])+
            '; normalized worsening '+fmt(comp['normalized_deterioration'])+' versus locked 0.05. Overall mean guard: '+fmt(guard['average_normalized_deterioration'])+'.', '',
            'Small, big, mix, real, volume, stereo and clip lack frozen validation denominators. Raw absolute errors are reported separately; normalized guards remain NA. No test denominator is substituted.', '',
            'Every group, Holm value, CI, residual/blend comparison, supported guard, raw absent-label error and reviewed figure: [CSTAR_TEST_REPORT_v19.md](CSTAR_TEST_REPORT_v19.md). The optional C* / fixed B1-0 / S comparison is omitted because Part A produced no result.', '']
    else:
        lines += ['Part B: **STOPPED — EXPLORATORY**. '+b.get('error','See stop diagnosis')+'. No restart after metric output. See [V19_CSTAR_STOP_DIAGNOSIS.md](V19_CSTAR_STOP_DIAGNOSIS.md).', '']
    lines += ['Compression versus level: [RMS_LEVEL_NOTE_v19.md](RMS_LEVEL_NOTE_v19.md). These are descriptive means of linear frame RMS and existing compression errors; they change no criterion and imply no causal explanation.', '',
        'Deviations: checker-only binding amendment; repaired zero-numerical preflight import; synthetic fixture environment correction; third S2 stop on downstream Step 0 schema; read-only compatibility view for the immutable v18 freeze; preparation-only metadata utility syntax correction. Full record: [OPERATIONAL_DEVIATIONS.md](OPERATIONAL_DEVIATIONS.md). No scientific pin, threshold, normalizer, manifest, route or model changed.', '',
        f'Measured v19 CPU lower bound: **{cpu_hours:.6f} hours**. Nested counters are not summed twice. Uninstrumented preflight/fixture, import, watcher, Git and reporting overhead is excluded. New GPU: **0 hours**; no Kaggle. Historical ledger unchanged: **35.495520381984445087 / 58 T4-hours**, including prior provisional reservations.', '',
        f'Watcher clean exit observed: {clean_stop and not watcher_alive}. Maximum snapshot gap: {max_watch_gap:.1f}s; maximum committed handoff gap: {max_handoff_gap:.1f}s. Repository remains private; PR #4 remains open/draft. No merge, comment, message or PR metadata update.', '',
        f'Self-grade: **{grade}/10**. Acceptance is operational and does not mean a scientific pass.', '']
    lines += [r['id']+': **'+r['status']+'** — '+r['explanation'] for r in rows]
    lines += ['', 'Next step: retain the frozen results; any future study should preregister broader validation coverage and level-aware compression diagnostics on fresh validation data. No additional test attempt is authorized by v19.']
    (DOCS/'REPORT_v19.md').write_text('\n'.join(lines)+'\n')
    (DOCS/'ACCEPTANCE_v19.json').write_text(json.dumps(acceptance,indent=2,allow_nan=False)+'\n')
    fresh(ROOT/('final-audit.json' if args.closed else 'final-audit-prestop.json'), dict(
        utc=stamp, status=acceptance['status'], report=artifact(DOCS/'REPORT_v19.md'),
        acceptance=artifact(DOCS/'ACCEPTANCE_v19.json'), source=artifact(__file__)))
    print(json.dumps(dict(status=acceptance['status'], cpu_hours_lower_bound=cpu_hours, self_grade=grade)))


if __name__ == '__main__':
    main()
