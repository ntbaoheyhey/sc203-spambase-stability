"""Finish the interrupted publication; never rerun its completed experiments."""
from common import *


def output(args):
    return subprocess.check_output(args, text=True).strip()


def main():
    ctx = launch('validation-memory-publication-recovery', __file__, device='git-network',
                 parameters=dict(official_scores=0, real_trials=0, new_gpu_hours=0))
    dest = OUT/'validation-memory-publication-recovery'
    dest.mkdir()
    stop()
    assert output(['git', 'branch', '--show-current']) == 'research-v5-panel'
    before = output(['git', 'rev-parse', 'HEAD'])
    assert output(['git', 'ls-remote', 'origin', 'refs/heads/research-v5-panel']).split()[0] == before
    repo = 'ntbaoheyhey/sc203-spambase-stability'
    pr = json.loads(output(['gh', 'pr', 'view', '4', '--repo', repo,
                           '--json', 'state,isDraft,headRefName,headRefOid']))
    assert pr['state'] == 'OPEN' and pr['isDraft'] and pr['headRefOid'] == before
    assert json.loads(output(['gh', 'api', 'repos/'+repo, '--jq', '{private:.private}']))['private']
    old = subprocess.check_output(['git', 'show', 'HEAD:'+str(REGISTRY)])
    assert REGISTRY.read_bytes().startswith(old)
    pending = [json.loads(line) for line in REGISTRY.read_bytes()[len(old):].splitlines()]
    assert len(pending) == 5
    for row in pending:
        for pin in row['artifacts']:
            assert artifact(pin['path']) == pin, pin['path']
        receipt = read(row['artifacts'][0]['path'])
        assert sha(receipt['script']) == row['script_sha256_at_launch']
    put(dest/'intent.json', dict(utc=now(), previous_head=before,
        cause='git diff --check rejects generated SVG trailing whitespace',
        svg_bytes_preserved=True, scope='publication only; no experiment rerun'))
    put(dest/'previous-publication-failure.json', dict(status='FAIL',
        observed_utc=now(), original_attempt_time_not_available=True,
        source=artifact('scripts/v16/checkpoint_validation_memory.py'),
        original_audit=artifact(OUT/'validation-memory-checkpoint/audit.json'),
        stage='after staging, before commit; generated SVG whitespace',
        scientific_audit_status='PASS', commit_or_push_observed=False,
        recovery='Exact generated SVG receives a scoped -whitespace attribute'))
    put(dest/'audit.json', dict(utc=now(), status='PASS',
        pending_registered_runs_verified=len(pending), registry_append_only=True,
        svg=artifact(OUT/'b1-error-model-analysis/analytical_error_model.svg'),
        original_source_unchanged=True, new_metric_calls=0,
        official_scores=0, real_trials=0, new_gpu_hours=0))
    record(ctx, 'v16_validation_memory_publication_recovery',
           [dest/'intent.json', dest/'previous-publication-failure.json', dest/'audit.json'],
           status='PASS')
    subprocess.run(['git', 'add', '--', '.gitattributes', ctx['script'], ctx['receipt'],
                    str(REGISTRY), str(dest)], check=True)
    paths = output(['git', 'diff', '--cached', '--name-only']).splitlines()
    for path in paths:
        raw = subprocess.check_output(['git', 'show', ':'+path])
        assert not re.search(rb'/' + rb'Users' + rb'/[A-Za-z0-9_.-]+/', raw), path
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}', raw), path
        assert len(raw) < 8_000_000, path
    subprocess.run(['git', 'diff', '--cached', '--check'], check=True)
    stop()
    for name, cmd in [('commit', ['git', 'commit', '-m',
            'research(v16): bound validation storage with verified in-memory scoring']),
            ('push', ['git', 'push', 'origin', 'HEAD:refs/heads/research-v5-panel'])]:
        execution = subprocess.run(cmd, text=True, capture_output=True)
        (dest/(name+'.redacted.log')).write_text(redact(execution.stdout+'\n'+execution.stderr))
        assert execution.returncode == 0, name+' failed; inspect before retry'
    head = output(['git', 'rev-parse', 'HEAD'])
    assert output(['git', 'ls-remote', 'origin', 'refs/heads/research-v5-panel']).split()[0] == head
    result = dict(utc=now(), status='PASS', head=head, private=True,
                  pr_body_update_pending=True, new_metric_calls=0)
    put(dest/'result.json', result)
    print(json.dumps(result))


if __name__ == '__main__':
    main()
