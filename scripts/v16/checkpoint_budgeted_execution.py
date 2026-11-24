"""Ingest finished work and publish a bounded checkpoint; never rerun scores."""
from common import *
import ast


def git(*args):
    return subprocess.check_output(['git', *args], text=True).strip()


def main():
    ctx = launch('budgeted-execution-checkpoint', __file__, device='git-network',
        parameters=dict(official_audio_reads=0, metric_calls=0, real_trials=0,
                        new_gpu_hours=0, branch='research-v5-panel', pr=4))
    dest = OUT/'budgeted-execution-checkpoint'
    dest.mkdir()
    before = git('rev-parse', 'HEAD')
    assert git('branch', '--show-current') == 'research-v5-panel'
    assert not git('diff', '--cached', '--name-only')
    assert git('ls-remote', 'origin', 'refs/heads/research-v5-panel').split()[0] == before
    remote = read(OUT/'split-runtime-source-label-preservation/github-preflight.json')
    assert remote['head_sha'] == before and remote['draft'] and not remote['merged']
    assert remote['state'] == 'open' and remote['visibility'] == 'private'
    put(dest/'intent.json', dict(utc=now(), head_before=before, remote=remote,
        parameters=ctx['parameters'], handoff_before=artifact(DOCS/'HANDOFF_v16.md')))

    old = subprocess.check_output(['git', 'show', 'HEAD:'+str(REGISTRY)])
    assert REGISTRY.read_bytes().startswith(old)
    pending = [json.loads(line) for line in REGISTRY.read_bytes()[len(old):].splitlines()]
    assert len(pending) == 6
    chosen, audited = set(), []
    phases = [OUT/r['phase'] for r in pending]
    preserved = OUT/'split-runtime-source-label-preservation'
    candidates = [p for root in [*phases, preserved] for p in root.rglob('*') if p.is_file()]
    for row in pending:
        for pin in row['artifacts']:
            assert artifact(pin['path']) == pin, pin['path']
            chosen.add(Path(pin['path']))
        receipt = read(row['artifacts'][0]['path'])
        source = Path(receipt['script'])
        source_at_launch = next((p for p in [source, *candidates]
            if sha(p) == row['script_sha256_at_launch']), None)
        assert source_at_launch is not None, row['run_id']
        chosen.update([source, source_at_launch])
        audited.append(dict(run_id=row['run_id'], phase=row['phase'], status=row['status'],
            source_at_launch=artifact(source_at_launch), artifacts_verified=True))

    result = read(OUT/'b1-split-runtime-selection-controls-v2/result.json')
    assert result['status'] == 'PASS' and result['passed'] == result['total'] == 17
    assert result['fixture_allocations']['allocated'] == 150
    assert result['new_generated_scalar_PQ_calls'] == 600 and result['real_trials'] == 0
    assert not result['official_audio_read'] and not Path('FROZEN_SELECTION_v16.json').exists()
    original = preserved/'test_b1_split_runtime_selection.py.source-at-launch'
    current = Path('scripts/v16/test_b1_split_runtime_selection.py')
    expected = original.read_text().replace("for name,value in [('synthetic-final',final)",
        "for artifact_name,value in [('synthetic-final',final)").replace(
        "put(dest/(name+'.json'),value)", "put(dest/(artifact_name+'.json'),value)")
    assert current.read_text() == expected
    ast.parse(current.read_text())
    put(dest/'registry-label-mapping.json', dict(utc=now(), status='CORRECTED_LABEL_ONLY',
        original_run_id='v16_worker_statistics',
        intended_run_id='v16_b1_split_runtime_selection_controls_v2',
        phase='b1-split-runtime-selection-controls-v2',
        reason='Artifact loop shadowed the phase variable before registration',
        original_registry_row_retained=True, source_at_launch=artifact(original),
        corrected_source=artifact(current), scientific_or_score_change=False,
        repeated_experiment=False))
    for name in ('TA_ADDENDUM_DIRECTION_B.md','TA_ADDENDUM_DIRECTION_B.pdf'):
        assert (DOCS/name).read_bytes() == subprocess.check_output([
            'git','show','7e97845e:docs/v16/'+name])
    for phase in ('b1-budgeted-selection-controls','b1-split-runtime-selection-controls'):
        assert read(OUT/phase/'result.json')['status'] == 'FAIL'
    research = read(OUT/'geometry-literature-supplement/result.json')
    for pin in research['source_files']:
        assert artifact(pin['path']) == {k:pin[k] for k in ('path','sha256')}

    old_handoff = DOCS/'HANDOFF_v16.md'
    (dest/'HANDOFF.previous.md').write_bytes(old_handoff.read_bytes())
    update = f'''# v16 handoff — continuing, not Final Z

Latest semantic checkpoint: {now()}. Branch `research-v5-panel`;
previous local/remote HEAD `{before}`. D1 already delivered; continue until
09 Nov 13:00Z or a real root STOP. No original scientific gate changed.

## Latest verified continuation

- Ingested the completed split-runtime validation integration: 17/17 checks,
  150 fixture allocations, 600 generated-signal scalar/PQ calls. No call was
  repeated in this checkpoint. The two signals' ten aliases are not independent
  data. Final comparison, retention and completed resume reused scores.
- Whole-study writer budget is connected: 175.41 GiB fixed test, 16 GiB
  validation and 15 GiB headroom. Fixture allocation 113,519,520 bytes;
  15,138 pre-write checks and 310 audits. This is not an OS quota or an official
  launch. See `WS5_BUDGETED_EXECUTION.md` for limitations and retained failures.
- Existing environments remain unchanged. The initial Optuna mismatch and later
  immutable runtime-binding failure remain with exact source snapshots. The
  verified Torch-first worker order resolved the latter without changing scores.
- The successful receipt's run_id was accidentally `v16_worker_statistics`.
  Its phase and hashes were correct. The original row remains; this checkpoint's
  `registry-label-mapping.json` supplies the intended identity. Source saved
  before a loop-variable rename; no numerical code or completed run was changed.
- New full-text ISMIR 2026 latent-arithmetic precedent is archived and added to
  the direction comparison. It uses a train-estimated global latent shift and
  still decodes the result. B1 uses per-sample S/V transfer on X, still requiring
  SonicMaster inference. No broad novelty or method efficacy follows. Rubric
  remains 14/21. See `LIT_REVIEW_v16_SUPPLEMENT.md`.
- Baseline-only lag profile retains every sample and all 23 groups. Flags are
  387/1400: single21.38%, double33.75%, triple40.50%. These are descriptive,
  composition-confounded strata, not causal timing effects or a selection rule.
- PR4 verified open/draft/unmerged and repository private through the connector.
  D1 MD/PDF bytes remain exactly those delivered at7e97845e.

## Current constraints and exact next steps

Original Step0/parity gates remain FAIL: 387 raw lag flags versus14 allowed,
139 KL parity failures, separate4/150 PQ failures. The explicit combined
amendment is still unanswered; continuation is not approval. No real B1 score,
real trial, frozen configuration, learned pilot or new GPU allocation exists.
Do not repeat completed downloads, inference, synthetic model calls, phase
probes or CPU dispatch checks without a new causal reason.

1. Verify this checkpoint's remote SHA and update PR4 body, preserving draft.
2. Continue independent work: integrate the newly read latent-arithmetic source
   into the paper with a fresh source/claim review, and audit the remaining
   requirement/evidence map. Preserve the already-delivered D1 bytes.
3. Official fixed/validation controllers still need a permitted scientific-gate
   binding and one-to-one official identities. If explicit amendment approval
   arrives, preserve and commit its exact scope before connecting official data.
   Otherwise remain on independent research/implementation; do not manufacture
   an alignment or evaluator PASS and do not run trained pilots.
4. Keep semantic handoff/commit/push<=60min and root STOP checks<=15min. No
   Final Z before09Nov13:00Z unless real STOP; do not declare the task complete.

Ledger unchanged:35.495520382T4-h encumbered, including provisional run1400
and the full1hWS4reservation. Read all three ledgers/account quota before any
permitted GPU launch. F4<=2h remains conditional. ReminderPID56534 is inherited;
no model/score job is live at ingestion. Do not restart or duplicate controllers.
Home clone is on an unrelated branch with unrelated changes; active worktree
is this research-v5-panel checkout. The historical absolute-path publication
deviation remains in OPERATIONAL_DEVIATIONS and must remain in FinalZ.

Assumed: B1 recovery, novelty and full-music runtime remain unproven. Original
64-source validation has only single EQ/Dynamics; no official-test source may
fill that gap. The pipeline checks do not make a method result.

The previous semantic handoff is preserved in
`outputs/v16_20261108T162135Z/budgeted-execution-checkpoint/HANDOFF.previous.md`.
Full request: `outputs/v16_20261108T162135Z/local-only/user-request.txt`.
'''
    old_handoff.write_text(update)
    docs = ['HANDOFF_v16.md','WS5_BUDGETED_EXECUTION.md','WS5_IMPLEMENTATION_STATUS.md',
        'NOVELTY_AND_DIRECTION_DECISION.md','LIT_REVIEW_v16_SUPPLEMENT.md',
        'LAG_FLAG_BASELINE_PROFILE.md']
    for name in docs:
        p = DOCS/name
        q = dest/'documents'/name
        q.parent.mkdir(exist_ok=True)
        q.write_bytes(p.read_bytes())
        chosen.add(p)
    put(dest/'audit.json', dict(utc=now(), status='PASS', runs=audited,
        registry_append_only=True, D1_bytes_unchanged=True,
        source_change='Loop variable label only; exact two replacements verified',
        original_failures_retained=True, official_scores=0, metric_calls=0,
        real_trials=0, new_gpu_hours=0))
    record(ctx, 'v16_budgeted_execution_checkpoint',
        [dest/'intent.json',dest/'audit.json',dest/'registry-label-mapping.json'], status='PASS')
    chosen.update([REGISTRY,Path(ctx['script']),Path(ctx['receipt'])])
    chosen.update(p for root in [*phases,preserved,dest] for p in root.rglob('*') if p.is_file())
    chosen.update(Path('scripts/v16')/n for n in (
        'b1_study_budget.py','b1_budgeted_selection.py','b1_budgeted_journal.py',
        'b1_remote_memory_provider.py','b1_memory_worker.py','b1_selection_runner.py'))
    for p in chosen:
        assert p.is_file() and not p.is_symlink()
        raw = p.read_bytes()
        assert not re.search(rb'/' + rb'Users' + rb'/[A-Za-z0-9_.-]+/',raw), str(p)
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}',raw), str(p)
        assert len(raw)<8_000_000, str(p)
    subprocess.run(['git','add','--',*sorted(map(str,chosen))],check=True)
    assert set(git('diff','--cached','--name-only').splitlines()) == set(map(str,chosen)) - {
        p for p in map(str,chosen) if subprocess.run(['git','diff','--cached','--quiet','--',p]).returncode==0}
    subprocess.run(['git','diff','--cached','--check'],check=True)
    stop()
    for name,cmd in [('commit',['git','commit','-m',
        'research(v16): integrate bounded validation execution and latent arithmetic precedent']),
        ('push',['git','push','origin','HEAD:refs/heads/research-v5-panel'])]:
        run = subprocess.run(cmd,text=True,capture_output=True)
        (dest/(name+'.redacted.log')).write_text(redact(run.stdout+'\n'+run.stderr))
        assert run.returncode==0, name+' failed; inspect before retry'
    head = git('rev-parse','HEAD')
    assert git('ls-remote','origin','refs/heads/research-v5-panel').split()[0] == head
    final = dict(utc=now(),status='PASS',head=head,pr_body_update_pending=True,
        new_metric_calls=0,new_gpu_hours=0,official_data_scored=False)
    put(dest/'result.json',final)
    print(json.dumps(final))


if __name__ == '__main__':
    main()
