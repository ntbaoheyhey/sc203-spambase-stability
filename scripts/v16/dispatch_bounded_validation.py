"""Commit reviewed operational fixes, then launch the same validation study once."""
from common import *


def main():
    stop()
    ctx = launch('bounded-validation-dispatch', __file__, device='git-network',
                 parameters=dict(maximum_new_slots=141, total_cap=150, new_gpu_hours=0))
    dest = OUT / 'bounded-validation-dispatch'; dest.mkdir()
    assert subprocess.check_output(['git', 'branch', '--show-current'], text=True).strip() == 'research-v5-panel'
    assert not subprocess.check_output(['git', 'diff', '--cached', '--name-only'], text=True).strip()
    controls = read(OUT / 'conservative-release-budget-controls/result.json')
    audit = read(OUT / 'conservative-release-runtime-audit/result.json')
    assert controls['status'] == 'PASS' and controls['passed'] == 13
    assert audit['status'] == 'PASS' and audit['preflight_ast_unchanged'] and audit['conservative_path_fits']
    for name in ('conservative-release-budget-controls', 'conservative-release-runtime-audit'):
        info = read(OUT / name / 'intent.json')
        for pin in info.get('sources', [info.get('implementation')]):
            assert pin and artifact(pin['path']) == pin
    from b1_val_protocol import ROOT
    from continue_validation_bounded import inspect_resolved_pending
    lock = (ROOT / '.controller.lock').open('a')
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    try: proof = inspect_resolved_pending()
    finally: fcntl.flock(lock, fcntl.LOCK_UN); lock.close()
    fixed = len(list((OUT / 'local-only/b1-official-fixed/campaign/samples').glob('*.json')))
    put(dest / 'intent.json', dict(utc=now(), preflight=proof,
        budget_controls=artifact(OUT / 'conservative-release-budget-controls/result.json'),
        budget_runtime_audit=artifact(OUT / 'conservative-release-runtime-audit/result.json'),
        fixed_samples=fixed, parameters=ctx['parameters']))
    handoff = DOCS / 'HANDOFF_v16.md'
    (dest / 'HANDOFF.previous.md').write_bytes(handoff.read_bytes())
    with handoff.open('a') as stream:
        stream.write(f'''\n## Continuation ready at {now()}\n\nSlot8 has completed:9allocated,7complete,2failed,0pending. Its historical wrapper\nthen raised the anticipated invocation-bound assertion. Original ambiguous calls\nremain unchanged; fixed PID68544 is preserved with{fixed} durable samples.\nConservative storage fast path passed13controls and a read-only runtime audit:\n0.097–0.102s versus2.28–2.81s per proof;1,324,709,824 additional bytes reserved.\nSee CONSERVATIVE_STORAGE_FASTPATH.md. Original numeric/budget bindings unchanged.\nThis checkpoint commits before dispatching continue_validation_bounded.py once.\nCheck bounded-validation-dispatch/dispatch.json and its local-only/controller.log\nfor the actual PID/status; do not launch a duplicate. Remaining study slots141.\n''')
    previous = subprocess.check_output(['git', 'show', 'HEAD:' + str(REGISTRY)])
    assert REGISTRY.read_bytes().startswith(previous)
    record(ctx, 'v16_bounded_validation_dispatch_preflight', [dest / 'intent.json'], status='PASS')
    selected = [REGISTRY, Path(ctx['receipt']), handoff, DOCS / 'CONSERVATIVE_STORAGE_FASTPATH.md']
    selected += [Path('scripts/v16') / name for name in ('b1_conservative_release_budget.py',
        'test_conservative_release_budget.py', 'audit_conservative_release_runtime.py',
        'continue_validation_bounded.py', 'dispatch_bounded_validation.py')]
    for name in ('conservative-release-budget-controls', 'conservative-release-runtime-audit',
                 'bounded-validation-dispatch'):
        selected += [p for p in (OUT / name).rglob('*') if p.is_file()]
        selected.append(OUT / (name + '-launch.json'))
    for name in ('result.json', 'commit.redacted.log', 'push.redacted.log'):
        selected.append(OUT / 'allocation-guard-checkpoint' / name)
    # Completed original attempt/wrapper receipts stay distinct from trial status.
    selected += [OUT / 'validation-pending-resume/result.json',
                 OUT / 'b1-official-validation/attempts/0004/result.json']
    for path in selected:
        raw = path.read_bytes()
        assert ('/' + 'Users' + '/').encode() not in raw, str(path)
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}', raw), str(path)
        assert len(raw) < 8_000_000 and path.suffix not in {'.wav', '.pickle'}
    subprocess.run(['git', 'add', '--', *sorted(set(map(str, selected)))], check=True)
    subprocess.run(['git', 'diff', '--cached', '--check'], check=True)
    for name, command in [('commit', ['git', 'commit', '-m', 'perf(v16): reuse conservative verified storage proofs for validation']),
                          ('push', ['git', 'push', 'origin', 'HEAD:refs/heads/research-v5-panel'])]:
        stop(); result = subprocess.run(command, text=True, capture_output=True)
        (dest / (name + '.redacted.log')).write_text(redact(result.stdout + '\n' + result.stderr))
        if result.returncode: raise RuntimeError(name + ' failed; no launch')
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    assert subprocess.check_output(['git', 'ls-remote', 'origin', 'refs/heads/research-v5-panel'], text=True).split()[0] == head
    stop()
    command = ['.qa/v16-metrics311/bin/python', '-u', 'scripts/v16/continue_validation_bounded.py']
    local = OUT / 'local-only/bounded-validation-dispatch'; local.mkdir()
    put(dest / 'launch-intent.json', dict(utc=now(), head=head, command=command,
        parameters=ctx['parameters'], original_study=True, preflight=artifact(dest / 'intent.json')))
    with (local / 'controller.log').open('x') as stream:
        process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=stream,
                                   stderr=stream, start_new_session=True)
    put(dest / 'dispatch.json', dict(utc=now(), head=head, pid=process.pid, command=command,
                                    new_gpu_hours=0))
    print(json.dumps(read(dest / 'dispatch.json')), flush=True)


if __name__ == '__main__': main()
