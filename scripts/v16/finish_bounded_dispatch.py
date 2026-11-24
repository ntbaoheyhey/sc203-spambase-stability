"""Finish the stopped Git phase after retaining an immutable log locally."""
from common import *


def main():
    stop()
    dest = OUT / 'bounded-validation-dispatch'
    assert not (dest / 'launch-intent.json').exists() and not (dest / 'dispatch.json').exists()
    controls = read(OUT / 'conservative-release-runtime-audit/result.json')
    assert controls['status'] == 'PASS'
    from continue_validation_bounded import inspect_resolved_pending
    from b1_val_protocol import ROOT
    lock = (ROOT / '.controller.lock').open('a')
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    try: proof = inspect_resolved_pending()
    finally: fcntl.flock(lock, fcntl.LOCK_UN); lock.close()
    assert proof == read(dest / 'intent.json')['preflight']
    ctx = launch('bounded-validation-dispatch-git-repair', __file__, device='git-network',
                 parameters=dict(new_gpu_hours=0, original_study=True, maximum_new_slots=141))
    put(dest / 'git-check-failure.json', dict(utc=now(), status='FAIL_RETAINED',
        reason='Immutable generated commit log ends with a blank line; diff-check refused before commit/launch',
        retained_local_log=artifact(OUT / 'allocation-guard-checkpoint/commit.redacted.log'),
        action='Exclude only the generated log from this commit; preserve its bytes locally', new_metrics=0))
    record(ctx, 'v16_bounded_dispatch_git_repair', [dest / 'git-check-failure.json'], status='RECOVERY')
    subprocess.run(['git', 'add', '--', __file__, str(REGISTRY), ctx['receipt'], str(dest / 'git-check-failure.json')], check=True)
    subprocess.run(['git', 'diff', '--cached', '--check'], check=True)
    for name, command in [('commit', ['git', 'commit', '-m', 'perf(v16): reuse conservative verified storage proofs for validation']),
                          ('push', ['git', 'push', 'origin', 'HEAD:refs/heads/research-v5-panel'])]:
        stop(); result = subprocess.run(command, text=True, capture_output=True)
        (dest / (name + '.redacted.log')).write_text(redact(result.stdout + '\n' + result.stderr).rstrip() + '\n')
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
    put(dest / 'dispatch.json', dict(utc=now(), head=head, pid=process.pid, command=command, new_gpu_hours=0))
    print(json.dumps(read(dest / 'dispatch.json')), flush=True)


if __name__ == '__main__': main()
