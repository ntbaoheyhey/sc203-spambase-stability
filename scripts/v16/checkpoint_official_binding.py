"""Preserve the inherited metadata audit and short TA status without rerunning it."""
from common import *


def git(*args):
    return subprocess.check_output(['git', *args], text=True).strip()


def main():
    ctx = launch('official-binding-checkpoint', __file__, device='document-audit',
                 parameters=dict(metric_calls=0, waveform_reads=0, new_gpu_hours=0, final_z=False))
    dest = OUT / 'official-binding-checkpoint'
    dest.mkdir()
    head = git('rev-parse', 'HEAD')
    assert git('branch', '--show-current') == 'research-v5-panel'
    assert not git('diff', '--cached', '--name-only')
    assert git('ls-remote', 'origin', 'refs/heads/research-v5-panel').split()[0] == head
    old = subprocess.check_output(['git', 'show', 'HEAD:' + str(REGISTRY)])
    assert REGISTRY.read_bytes().startswith(old)
    new = [json.loads(line) for line in REGISTRY.read_bytes()[len(old):].splitlines() if line]
    assert [r['run_id'] for r in new] == ['v16_official_plan_binding_audit']
    audit = OUT / 'official-plan-binding-audit'
    result = read(audit / 'result.json')
    assert result['passed'] == result['total'] == 42
    assert result['official_scores'] == result['model_calls'] == result['waveform_payload_reads'] == 0
    assert result['gate_status'] == 'BLOCKED' and not result['execution_adapter_complete']
    for pin in new[0]['artifacts']:
        assert artifact(pin['path']) == pin
    intent = read(audit / 'intent.json')
    for name in ('implementation', 'audit', 'inherited_manifest_result'):
        assert artifact(intent[name]['path']) == intent[name]
    for name in ('TA_ADDENDUM_DIRECTION_B.md', 'TA_ADDENDUM_DIRECTION_B.pdf'):
        assert (DOCS / name).read_bytes() == subprocess.check_output([
            'git', 'show', '7e97845e:docs/v16/' + name])
    put(dest / 'intent.json', dict(utc=now(), head_before=head, parameters=ctx['parameters'],
                                 inherited_audit=artifact(audit / 'result.json')))
    (dest / 'HANDOFF.previous.md').write_bytes((DOCS / 'HANDOFF_v16.md').read_bytes())
    handoff = f'''# v16 handoff — continuing, not Final Z

Semantic checkpoint: {now()}. Branch: research-v5-panel. Previous local/remote
HEAD: {head}. Continue until 2026-11-09 13:00Z or a real root STOP.

## Verified

- Preserved the inherited 23:02:31Z official-plan audit: 42/42 metadata/refusal
  controls, 1,400 test samples / 200 sources and 64 val samples / 64 sources;
  5,856 original waveform descriptions; no cross-split source overlap or aliases.
  No waveform payload, model, metric or real selection trial was run by it.
- The bridge requires committed metadata, original preregistration ancestry and
  actual gate evidence. Both entry points refuse before numerical imports/audio
  IO while the original gates fail. This is not successful official execution.
- Added OFFICIAL_PLAN_BINDING.md and TA_QUICK_STATUS_20261109.md. The latter is a
  short Vietnamese reporting aid with baseline CIs, B1's unscored status and all
  three technical blockers. D1 Markdown/PDF remain byte-identical to 7e97845e.
- Private repository and PR4 open/draft/unmerged verified at this continuation.
  No inference/scoring process was live; inherited reminder PID56534 continues.
  The home clone is on a different dirty branch; use this active worktree only.
- Earlier evidence remains: 5,600 test WAVs and 256 val WAVs verified; 98 exact
  overlap pairs; clipping implementations agree on identical support; FAD gap
  unresolved. Fifteen new full-text sources read; scientific rubric 14/21 FAIL.
  Bounded selection fixture 17/17 is software evidence, not real trials.

## Scientific blockers and assumptions

Raw lag: 387/1,400 flags, maximum 14. External scalar parity: 139 KL failures.
External PQ parity: 4/150 failures. The combined proposal in
PROPOSED_GATE_AMENDMENT.md and PROPOSED_GATE_AMENDMENT_PQ_ADDENDUM.md remains
pending. No approval has arrived. Preserve every FAIL; generic continuation is
not approval to weaken the locks. No official B1 score, freeze, learned pilot
or method win exists. Val64 covers single EQ/Dynamics only.

Assumed/unproven: B1 efficacy and novelty, full-music throughput, learned/B2
feasibility. Baseline codec decomposition does not establish causal recovery.
Interim acceptance remains incomplete; historical cadence/path deviations stay.

## Exact next steps

1. Verify this checkpoint's remote SHA and update PR4 body; retain draft status.
2. Connect a prospective official fixed controller to the exact metadata plans,
   with gates before imports/IO, immutable run identity, resumable per-sample
   receipts and no caller gate override. Test refusal without official payloads.
   Do not rename official data into synthetic fixture identities.
3. Review statistical/report requirements and independent source evidence.
   Do not repeat completed numerical probes without a new causal reason.
4. If explicit amendment arrives, preserve its exact scope and commit it before
   dependent execution. Otherwise continue permitted independent work.
5. Check STOP before launches and at most every 15 minutes. Semantic handoff,
   commit and push at most every 60 minutes. Final Z only at cutoff or STOP;
   audit every backlog item and report incomplete B1 work honestly.

Ledger: 35.495520382 encumbered T4-h, including provisional run1400 and the full
1h WS4 reservation. No new allocation. F4 up to 2h remains conditional.

Resume from this file and {OUT}/local-only/user-request.txt.
Prior handoff is preserved at {dest}/HANDOFF.previous.md.
'''
    (DOCS / 'HANDOFF_v16.md').write_text(handoff)
    docs = [DOCS / n for n in ('HANDOFF_v16.md', 'OFFICIAL_PLAN_BINDING.md',
                              'TA_QUICK_STATUS_20261109.md')]
    for p in docs:
        q = dest / 'documents' / p.name
        q.parent.mkdir(exist_ok=True)
        q.write_bytes(p.read_bytes())
    put(dest / 'audit.json', dict(utc=now(), status='PASS_DOCUMENT_AND_METADATA_ONLY',
        inherited_result=artifact(audit / 'result.json'), no_experiment_repeated=True,
        D1_bytes_unchanged=True, original_gates_unchanged=True, documents=[artifact(p) for p in docs]))
    record(ctx, 'v16_official_binding_checkpoint', [dest / 'intent.json', dest / 'audit.json'],
           status='PASS', split='metadata_and_documents_only')
    chosen = set(docs + [REGISTRY, Path(__file__), Path(ctx['receipt']),
                         Path('scripts/v16/b1_official_plan.py'), Path('scripts/v16/audit_official_plan.py'),
                         OUT / 'official-plan-binding-audit-launch.json'])
    chosen.update(p for directory in (dest, audit) for p in directory.rglob('*') if p.is_file())
    chosen = {Path(portable_path(p)) for p in chosen}
    for p in chosen:
        assert p.is_file() and not p.is_symlink()
        raw = p.read_bytes()
        assert not re.search(rb'/' + rb'Users' + rb'/[A-Za-z0-9_.-]+/', raw), str(p)
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}', raw), str(p)
        assert len(raw) < 8_000_000, str(p)
    subprocess.run(['git', 'add', '--', *sorted(map(str, chosen))], check=True)
    assert set(git('diff', '--cached', '--name-only').splitlines()) <= set(map(str, chosen))
    subprocess.run(['git', 'diff', '--cached', '--check'], check=True)
    stop()
    for label, args in [('commit', ['git', 'commit', '-m',
                                    'research(v16): bind official metadata and summarize TA status']),
                        ('push', ['git', 'push', 'origin', 'HEAD:refs/heads/research-v5-panel'])]:
        run = subprocess.run(args, text=True, capture_output=True)
        (dest / (label + '.redacted.log')).write_text(redact(run.stdout + '\n' + run.stderr))
        assert run.returncode == 0, label + ' failed; inspect before retry'
    current = git('rev-parse', 'HEAD')
    assert git('ls-remote', 'origin', 'refs/heads/research-v5-panel').split()[0] == current
    result = dict(utc=now(), status='PASS', head=current, pr_body_update_pending=True,
                  new_metric_calls=0, new_gpu_hours=0, final_z=False)
    put(dest / 'result.json', result)
    print(json.dumps(result))


if __name__ == '__main__':
    main()
