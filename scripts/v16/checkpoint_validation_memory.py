"""Publish completed continuation evidence, without any experiment reruns."""
from common import *


def output(args):
    return subprocess.check_output(args, text=True).strip()


def main():
    ctx = launch('validation-memory-checkpoint', __file__, device='git-network',
        parameters=dict(branch='research-v5-panel', pr=4, official_scores=0,
                        real_trials=0, new_gpu_hours=0))
    dest = OUT/'validation-memory-checkpoint'
    dest.mkdir()
    assert output(['git', 'branch', '--show-current']) == 'research-v5-panel'
    assert not output(['git', 'diff', '--cached', '--name-only'])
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
    chosen, audit = set(), []
    for row in pending:
        for pin in row['artifacts']:
            assert artifact(pin['path']) == pin, pin['path']
            chosen.add(Path(pin['path']))
        receipt = read(row['artifacts'][0]['path'])
        assert sha(receipt['script']) == row['script_sha256_at_launch']
        chosen.add(Path(receipt['script']))
        audit.append(dict(run_id=row['run_id'], status=row['status'],
                          all_artifact_and_source_hashes_verified=True))
    assert len(pending) == 4
    for phase, count in [('b1-streaming-campaign-controls', 16), ('b1-memory-selection-controls', 25)]:
        result = read(OUT/phase/'result.json')
        assert result['status'] == 'PASS' and result['passed'] == count
    assert not Path('FROZEN_SELECTION_v16.json').exists()
    for name in ('TA_ADDENDUM_DIRECTION_B.md', 'TA_ADDENDUM_DIRECTION_B.pdf'):
        assert (DOCS/name).read_bytes() == subprocess.check_output(['git', 'show', '7e97845e:docs/v16/'+name])
    old_protocol = subprocess.check_output(['git', 'show', 'HEAD:docs/v16/WS5_PROSPECTIVE_SELECTION.md'])
    original = dest/'WS5_PROSPECTIVE_SELECTION.pre-memory.md'
    original.write_bytes(old_protocol)
    storage_intent = read(OUT/'selection-storage-budget/intent.json')
    assert sha(original) == storage_intent['protocol']['sha256']
    put(dest/'retention-change.json', dict(utc=now(), changed_before_any_real_trial=True,
        original=artifact(original), original_commit=before,
        prospective=artifact(DOCS/'WS5_PROSPECTIVE_SELECTION.md'),
        operational_design=artifact(DOCS/'WS5_STREAMING_RETENTION.md'),
        scientific_gates_changed=False, existing_output_deleted=False,
        full_float_fixed_test_retention_changed=False))
    put(dest/'analytical-visual-review.json', dict(utc=now(), status='PASS',
        image=artifact(OUT/'b1-error-model-analysis/analytical_error_model.png'),
        reviewer='authoring agent, direct visual inspection',
        observed=['All three panels, axes and legends readable',
                  'Analytical-only limitation visible', 'No clipped labels',
                  'Coincident ideal and a=1 curves explained in companion text'],
        interpretation=artifact(DOCS/'B1_CONDITIONAL_ERROR_MODEL.md'),
        new_numeric_or_audio_computation=False, scientific_efficacy_claim=False))
    put(dest/'intent.json', dict(utc=now(), head_before=before, private=True,
        pr_before=pr, parameters=ctx['parameters']))
    put(dest/'audit.json', dict(utc=now(), status='PASS', runs=audit,
        registry_append_only=True, D1_bytes_unchanged=True,
        original_scientific_failures_preserved=True, new_official_scores=0))
    docs = ['HANDOFF_v16.md', 'B1_STREAMING_EXECUTION.md', 'WS5_PROSPECTIVE_SELECTION.md',
            'WS5_STORAGE_AND_EXECUTION_BUDGET.md', 'WS5_STREAMING_RETENTION.md',
            'WS5_MEMORY_EXECUTION.md', 'WS5_IMPLEMENTATION_STATUS.md',
            'B1_CONDITIONAL_ERROR_MODEL.md']
    for name in docs:
        path = dest/'documents'/name
        path.parent.mkdir(exist_ok=True)
        path.write_bytes((DOCS/name).read_bytes())
        chosen.add(DOCS/name)
    for name in ['b1_streaming_campaign.py', 'b1_memory_selection.py']:
        chosen.add(Path('scripts/v16')/name)
    record(ctx, 'v16_validation_memory_checkpoint',
        [dest/'intent.json', dest/'audit.json', dest/'retention-change.json',
         dest/'analytical-visual-review.json', original], status='PASS')
    chosen.update([REGISTRY, Path(ctx['script']), Path(ctx['receipt'])])
    chosen.update(p for p in dest.rglob('*') if p.is_file())
    for path in chosen:
        assert path.is_file() and not path.is_symlink()
        raw = path.read_bytes()
        assert not re.search(rb'/' + rb'Users' + rb'/[A-Za-z0-9_.-]+/', raw), str(path)
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}', raw), str(path)
        assert len(raw) < 8_000_000, str(path)
    subprocess.run(['git', 'add', '--', *sorted(map(str, chosen))], check=True)
    assert set(output(['git', 'diff', '--cached', '--name-only']).splitlines()) <= set(map(str, chosen))
    subprocess.run(['git', 'diff', '--cached', '--check'], check=True)
    stop()
    for name, cmd in [('commit', ['git', 'commit', '-m',
            'research(v16): bound validation audio storage with verified in-memory scoring']),
            ('push', ['git', 'push', 'origin', 'HEAD:refs/heads/research-v5-panel'])]:
        execution = subprocess.run(cmd, text=True, capture_output=True)
        (dest/(name+'.redacted.log')).write_text(redact(execution.stdout+'\n'+execution.stderr))
        assert execution.returncode == 0, name+' failed; inspect before retry'
    head = output(['git', 'rev-parse', 'HEAD'])
    assert output(['git', 'ls-remote', 'origin', 'refs/heads/research-v5-panel']).split()[0] == head
    result = dict(utc=now(), status='PASS', head=head, private=True,
        pr_body_update_pending=True, official_scores=0, real_trials=0, new_gpu_hours=0)
    put(dest/'result.json', result)
    print(json.dumps(result))


if __name__ == '__main__':
    main()
