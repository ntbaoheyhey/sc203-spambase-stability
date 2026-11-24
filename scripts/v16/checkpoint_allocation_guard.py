"""Commit the tested prospective allocation guard without altering live bindings."""
from common import *
from collections import Counter


def main():
    ctx = launch('allocation-guard-checkpoint', __file__, device='git-network',
                 parameters=dict(new_metrics=0, new_real_trials=0, new_gpu_hours=0))
    dest = OUT / 'allocation-guard-checkpoint'; dest.mkdir()
    assert subprocess.check_output(['git', 'branch', '--show-current'], text=True).strip() == 'research-v5-panel'
    assert not subprocess.check_output(['git', 'diff', '--cached', '--name-only'], text=True).strip()
    old = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    assert subprocess.check_output(['git', 'ls-remote', 'origin', 'refs/heads/research-v5-panel'], text=True).split()[0] == old
    for name, count in [('validation-allocation-guard-controls', 11), ('bounded-validation-preflight-controls-v2', 7)]:
        result = read(OUT / name / 'result.json')
        assert result['status'] == 'PASS' and result.get('passed', result.get('tests_run')) == count
        pin = read(OUT / name / 'intent.json')['implementation']
        assert artifact(pin['path']) == pin
    failed_test = read(OUT / 'bounded-validation-preflight-controls-launch.json')
    assert sha(OUT / 'bounded-validation-preflight-controls/test-at-launch.py') == failed_test['script_sha256_at_launch']
    from b1_val_protocol import MODULES
    for name in MODULES:
        path = 'scripts/v16/' + name + '.py'
        assert Path(path).read_bytes() == subprocess.check_output(['git', 'show', 'HEAD:' + path])
    for name in ('TA_ADDENDUM_DIRECTION_B.md', 'TA_ADDENDUM_DIRECTION_B.pdf'):
        assert (DOCS / name).read_bytes() == subprocess.check_output(['git', 'show', '7e97845e:docs/v16/' + name])
    events = [json.loads(x) for x in (OUT / 'local-only/b1-official-validation/study/journal/events.jsonl').read_text().splitlines()]
    slots = {e['details']['slot_id']: e['details'] for e in events if 'slot_id' in e['details']}
    counts = dict(Counter(s['status'] for s in slots.values()))
    fixed = len(list((OUT / 'local-only/b1-official-fixed/campaign/samples').glob('*.json')))
    (dest / 'HANDOFF.previous.md').write_bytes((DOCS / 'HANDOFF_v16.md').read_bytes())
    (DOCS / 'HANDOFF_v16.md').write_text(f'''# v16 handoff — allocation guard reviewed; continue original B1 studies

Semantic checkpoint {now()}. Work until 2026-11-09 13:00Z or root STOP.
Branch research-v5-panel, PR4 open/draft; private repository verified by connector.
The KL/PQ/lag amendment is explicitly authorized. Do not ask permission again.
Preserve139 KL mismatches,4 PQ mismatches,387 lag flags and all seven criteria.

## Verified

Fixed PID68544 preserved, {fixed}/1400 durable samples at this checkpoint.
Original validation study: {len(slots)} slots, {counts}; failures0/4 remain counted.
Pending-only PID85277 completed slot7 and erroneously allocated slot8. Preserve
slot8 and its results. This is an invocation-bound deviation, not an excess of
the total150/per-fold30 budgets. No sampler reset or test-dependent selection.
See OPERATIONAL_DEVIATIONS.md and pending-allocation-deviation/.

Prospective bounded_runner clamps the inherited per-call allowance against the
remaining invocation allowance before any new slot.11 synthetic journal controls
PASS, including pending-only, failed-slot counting and stored-result recovery.
New one-use continue_validation_bounded.py keeps every original source/binding,
sampler, scorer and budget. It accepts only the diagnosed completed9-slot state,
checks both historical ambiguous calls unchanged and refuses any new ambiguity,
then permits at most141 new slots. Its7 metadata preflight controls PASS. The
initial fixture-format FAIL is retained with launch-source bytes; corrected
fixture uses JSONL, with no real metrics or trial allocations from these tests.
No live pinned controller source was edited. No duplicate controller launched.

Selected-test/lag report adapters already reviewed (selected statistics25/25,
rules25/25, lag26/26); original1400 and150-slot prerequisites still apply.
Real B1-0 listening kit delivered:24 main+2 training and7 separate previously
heard test items,217 WAVs,8 VI/EN configs,228 browser checks. No human sessions.
Research15 new full texts/11recent; rubric14/21 FAIL. No learned pilot recommended.
D1 at7e97845e unchanged; ledger35.495520382 encumbered T4h; no new GPU use.

## Assumed / pending

No complete fixed analysis, validation selection/importance, frozen selection,
selected test or scientific B1 verdict. Val72 has64sources,12labels, EQ/Dynamics
only. Unseen routes retain S. No completion-time promise. Preserve whole-study
storage constraints and15GiB headroom. Prior historical deviations remain.

## Exact next steps

1. Observe PID85277/slot8. Expected underlying attempt PARTIAL with9 allocated,
   7complete,2failed,0pending, then wrapper FAIL on its original8-slot assertion.
   Do not call this a failed metric or replace slot8. If this exact state holds,
   launch committed continue_validation_bounded.py once using
   .qa/v16-metrics311/bin/python; write a dispatch intent first. Its preflight
   rejects anything else. Keep fixed PID68544 running. No blind retries.
2. After150 slots resolve, inspect selection/importance; a nonpositive/infeasible
   outcome is negative selection, no freeze. Otherwise retain validation, commit,
   freeze/commit, then one selected test pass after original fixed1400 completes.
3. After1400 fixed samples, run full official analysis, durable group recovery,
   unchanged4600-slot Holm family and387-flag strata. Selected family2300 slots
   is separate. Show every comparator/group and seven criteria; no tuning on test.
4. While core waits, continue bounded validation-only C-oracle/paper work. No
   learned-scale work without research support. User recruits listeners; no contact.
5. STOP before launches/every15min; semantic handoff/commit/push<=60min, PR body
   only. At13:00Z perform honest FinalZ, A1–A20 and line-by-line backlog review.

Resume from this handoff and promptv16. Active execution; not FinalZ.
''')
    with (DOCS / 'VALIDATION_PENDING_RECOVERY.md').open('a') as stream:
        stream.write(f'\n## Allocation correction, {now()}\n\n'
            'The pending-only controller completed slot7 then allocated slot8 despite its zero-new-trial request. '
            'The total150 and fold30 caps were not exceeded. The original execution remains intact. '
            'A prospective invocation guard passed11 synthetic journal controls; the new continuation preflight '
            'passed7 metadata cases. It refuses unresolved/new ambiguous calls and resumes only the original '
            'study with141 remaining slots after slot8 completes. The first preflight test fixture used pretty '
            'JSON instead of JSONL; its FAIL and launch source are preserved, and the corrected fixture PASS '
            'does not rerun any official metric. See validation-allocation-guard-controls/, '
            'bounded-validation-preflight-controls{,-v2}/ and scripts/v16/continue_validation_bounded.py.\n')
    put(dest / 'intent.json', dict(utc=now(), head_before=old, counts=counts, fixed_samples=fixed,
        tests=dict(allocation_guard=11, preflight=7), original_sources_unchanged=True,
        numerical_protocol_changed=False, parameters=ctx['parameters']))
    previous = subprocess.check_output(['git', 'show', 'HEAD:' + str(REGISTRY)])
    assert REGISTRY.read_bytes().startswith(previous)
    record(ctx, 'v16_allocation_guard_checkpoint', [dest / 'intent.json'], status='PASS')
    scripts = ['b1_validation_allocation_guard.py', 'test_b1_validation_allocation_guard.py',
               'continue_validation_bounded.py', 'test_bounded_validation_preflight.py', 'checkpoint_allocation_guard.py']
    selected = [Path('scripts/v16') / n for n in scripts] + [REGISTRY, Path(ctx['receipt'])]
    selected += [DOCS / n for n in ('HANDOFF_v16.md', 'OPERATIONAL_DEVIATIONS.md', 'VALIDATION_PENDING_RECOVERY.md')]
    for name in ('pending-allocation-deviation', 'validation-allocation-guard-controls',
                 'bounded-validation-preflight-controls', 'bounded-validation-preflight-controls-v2',
                 'allocation-guard-checkpoint'):
        selected += [p for p in (OUT / name).rglob('*') if p.is_file()]
        path = OUT / (name + '-launch.json')
        if path.exists(): selected.append(path)
    for path in selected:
        raw = path.read_bytes()
        assert ('/' + 'Users' + '/').encode() not in raw, str(path)
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}', raw), str(path)
        assert len(raw) < 8_000_000 and path.suffix not in {'.wav', '.pickle'}
    subprocess.run(['git', 'add', '--', *sorted(set(map(str, selected)))], check=True)
    subprocess.run(['git', 'diff', '--cached', '--check'], check=True)
    stop()
    for name, command in [('commit', ['git', 'commit', '-m', 'fix(v16): bound validation allocations before resuming pending trials']),
                          ('push', ['git', 'push', 'origin', 'HEAD:refs/heads/research-v5-panel'])]:
        result = subprocess.run(command, text=True, capture_output=True)
        (dest / (name + '.redacted.log')).write_text(redact(result.stdout + '\n' + result.stderr))
        if result.returncode: raise RuntimeError(name + ' failed; inspect preserved log')
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    assert subprocess.check_output(['git', 'ls-remote', 'origin', 'refs/heads/research-v5-panel'], text=True).split()[0] == head
    report = dict(utc=now(), status='PASS', head=head, fixed_samples=fixed, validation_states=counts,
                  new_metrics=0, new_real_trials=0, new_gpu_hours=0)
    put(dest / 'result.json', report)
    print(json.dumps(report))


if __name__ == '__main__': main()
