"""Preserve completed diagnostic and freeze controls without repeating runs."""
from common import *


def output(args):
    return subprocess.check_output(args, text=True).strip()


def main():
    ctx = launch('fad-freeze-checkpoint', __file__, device='git-network', parameters=dict(
        branch='research-v5-panel', pr=4, new_real_trials=0, new_B1_scores=0, new_gpu_hours=0))
    dest = OUT/'fad-freeze-checkpoint'
    dest.mkdir()
    assert output(['git', 'branch', '--show-current']) == 'research-v5-panel'
    assert not output(['git', 'diff', '--cached', '--name-only'])
    head = output(['git', 'rev-parse', 'HEAD'])
    assert output(['git', 'ls-remote', 'origin', 'refs/heads/research-v5-panel']).split()[0] == head
    repo = 'ntbaoheyhey/sc203-spambase-stability'
    pr = json.loads(output(['gh', 'pr', 'view', '4', '--repo', repo, '--json', 'state,isDraft,headRefName,headRefOid']))
    assert pr['isDraft'] and pr['state'] == 'OPEN' and pr['headRefOid'] == head
    assert json.loads(output(['gh', 'api', 'repos/'+repo, '--jq', '{private:.private}']))['private']
    old = subprocess.check_output(['git', 'show', 'HEAD:'+str(REGISTRY)])
    assert REGISTRY.read_bytes().startswith(old)
    appended = [json.loads(line) for line in REGISTRY.read_bytes()[len(old):].splitlines()]
    selected = set()
    audit = []
    for row in appended:
        pins = []
        for pin in row['artifacts']:
            path = Path(pin['path'])
            if artifact(path) != pin:
                archived = OUT/'fad-reference-coupling-report/FAD_REFERENCE_COUPLING_v1.md'
                assert pin['path'] == 'docs/v16/FAD_REFERENCE_COUPLING.md' and sha(archived) == pin['sha256']
                pins.append(dict(original=pin, archived=artifact(archived)))
                selected.add(archived)
            else:
                pins.append(dict(original=pin, verified=True))
            selected.add(path)
        launch_receipt = read(row['artifacts'][0]['path'])
        source = Path(launch_receipt['script'])
        matches = sha(source) == row['script_sha256_at_launch']
        if not matches:
            assert row['run_id'] == 'v16_report_fad_coupling_dependency_failure'
            assert row['status'] == 'FAIL_MISSING_PLOTTING_DEPENDENCY'
        selected.add(source)
        audit.append(dict(run_id=row['run_id'], artifacts=pins, current_source_matches=matches,
            limitation=None if matches else 'Initial import-failure source snapshot unavailable; no metric ran. Failed receipt retained, no historical source-identity PASS claimed.'))
    controls = read(OUT/'b1-frozen-test-controls/result.json')
    assert controls['status'] == 'PASS' and controls['passed'] == controls['total'] == 30
    pin = read(OUT/'b1-frozen-test-controls/intent.json')['implementation']
    assert artifact(pin['path']) == pin
    selected.add(Path(pin['path']))
    assert read(OUT/'fad-reference-coupling-report-v2/visual-qa-pass.json')['status'] == 'PASS'
    protected = []
    for name in ['TA_ADDENDUM_DIRECTION_B.md', 'TA_ADDENDUM_DIRECTION_B.pdf']:
        path = DOCS/name
        assert path.read_bytes() == subprocess.check_output(['git', 'show', '7e97845e:docs/v16/'+name])
        protected.append(artifact(path))
    assert not Path('FROZEN_SELECTION_v16.json').exists()
    put(dest/'intent.json', dict(utc=now(), head_before=head, pr_before=pr, private=True,
        protected_d1=protected, parameters=ctx['parameters']))
    put(dest/'evidence-audit.json', dict(utc=now(), status='PASS_WITH_DISCLOSED_SOURCE_GAP', rows=audit,
        registry_append_only=True, original_failures_retained=True))
    docs = ['HANDOFF_v16.md', 'B1_STEP0_CHECKS.md', 'FAD_SAMPLE_SIZE.md', 'FAD_REFERENCE_COUPLING.md',
        'WS5_FROZEN_TEST_CONTRACT.md', 'WS5_IMPLEMENTATION_STATUS.md']
    for name in docs:
        saved = dest/'documents'/name
        saved.parent.mkdir(exist_ok=True)
        saved.write_bytes((DOCS/name).read_bytes())
        selected.add(DOCS/name)
    record(ctx, 'v16_fad_freeze_checkpoint', [dest/'intent.json', dest/'evidence-audit.json'],
        status='PASS_WITH_DISCLOSED_SOURCE_GAP')
    selected.update([REGISTRY, Path(ctx['script']), Path(ctx['receipt'])])
    selected.update(p for p in dest.rglob('*') if p.is_file())
    for path in selected:
        assert path.is_file() and not path.is_symlink()
        raw = path.read_bytes()
        assert ('/'+'Users'+'/').encode() not in raw, 'Local absolute path in '+str(path)
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}', raw)
        assert len(raw) < 8_000_000
    subprocess.run(['git', 'add', '--', *sorted(map(str, selected))], check=True)
    assert set(output(['git', 'diff', '--cached', '--name-only']).splitlines()) <= set(map(str, selected))
    subprocess.run(['git', 'diff', '--cached', '--check'], check=True)
    stop()
    for name, cmd in [('commit', ['git', 'commit', '-m', 'research(v16): preserve phase and FAD sensitivity, verify committed test lock']),
                      ('push', ['git', 'push', 'origin', 'HEAD:refs/heads/research-v5-panel'])]:
        run = subprocess.run(cmd, text=True, capture_output=True)
        (dest/(name+'.redacted.log')).write_text(redact(run.stdout+'\n'+run.stderr))
        assert run.returncode == 0, name+' failed; retained redacted log'
    head = output(['git', 'rev-parse', 'HEAD'])
    assert output(['git', 'ls-remote', 'origin', 'refs/heads/research-v5-panel']).split()[0] == head
    result = dict(utc=now(), status='PASS_WITH_DISCLOSED_SOURCE_GAP', head=head, private=True,
        pr_update_pending=True, new_real_trials=0, new_B1_scores=0, new_gpu_hours=0)
    put(dest/'result.json', result)
    print(json.dumps(result))


if __name__ == '__main__':
    main()
