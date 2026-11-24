"""Publish verified selected statistics without touching active scorers."""
from common import *
from collections import Counter


def main():
    ctx = launch('selected-parallel-checkpoint-v2', __file__, device='git-network',
                 parameters=dict(new_metrics=0, new_trials=0, new_gpu_hours=0))
    dest = OUT / 'selected-parallel-checkpoint-v2'; dest.mkdir()
    assert subprocess.check_output(['git', 'branch', '--show-current'], text=True).strip() == 'research-v5-panel'
    assert not subprocess.check_output(['git', 'diff', '--cached', '--name-only'], text=True).strip()
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    remote = subprocess.check_output(['git', 'ls-remote', 'origin', 'refs/heads/research-v5-panel'], text=True).split()[0]
    subprocess.run(['git', 'merge-base', '--is-ancestor', remote, head], check=True)
    assert not Path('FROZEN_SELECTION_v16.json').exists()
    checks = [('selected-parallel-controls', 20),
              ('selected-parallel-controls-statistical-runtime', 20),
              ('parallel-aggregate-controls-v2-statistical-runtime', 18)]
    for name, total in checks:
        result = read(OUT / name / 'result.json')
        assert result['status'] == 'PASS' and result['total'] == result['passed'] == total
        assert result['new_model_calls'] == result['new_gpu_hours'] == 0
        source = read(OUT / (name + '-launch.json'))
        source_path = (OUT / 'parallel-statistical-runtime-source-before/test_b1_selected_parallel.py'
                       if name == 'selected-parallel-controls' else Path(source['script']))
        assert sha(source_path) == source['script_sha256_at_launch']
    for name in ('TA_ADDENDUM_DIRECTION_B.md', 'TA_ADDENDUM_DIRECTION_B.pdf'):
        assert (DOCS / name).read_bytes() == subprocess.check_output(['git', 'show', '7e97845e:docs/v16/' + name])
    old_registry = subprocess.check_output(['git', 'show', 'HEAD:' + str(REGISTRY)])
    assert REGISTRY.read_bytes().startswith(old_registry)
    events = [json.loads(line) for line in (OUT / 'local-only/b1-official-validation/study/journal/events.jsonl').read_text().splitlines()]
    slots = {e['details']['slot_id']: e['details'] for e in events if 'slot_id' in e['details']}
    states = dict(Counter(s['status'] for s in slots.values()))
    fixed = len(list((OUT / 'local-only/b1-official-fixed/campaign/samples').glob('*.json')))
    snapshot = dict(utc=now(), fixed_completed=fixed, validation_allocated=len(slots),
        validation_states=states, head_before=head, remote_before=remote,
        new_gpu_hours=0, scientific_verdict=None,
        verification=[artifact(OUT / n / 'result.json') for n, _ in checks])
    put(dest / 'intent.json', snapshot)
    handoff = DOCS / 'HANDOFF_v16.md'
    text = handoff.read_text()
    text = re.sub(r'Semantic checkpoint [^\n]+?\. Continue', 'Semantic checkpoint ' + snapshot['utc'] + '. Continue', text, count=1)
    text = re.sub(r'with \d+/1400 durable sample receipts', f'with {fixed}/1400 durable sample receipts', text, count=1)
    text = re.sub(r'Original validation now has \d+ allocated slots: [^\n]+\.',
                  f'Original validation now has {len(slots)} allocated slots: {states}.', text, count=1)
    text = text.replace('The selected family2300 slots stays separate; no joint-family claim.',
        'The selected family2300 slots stays separate; no joint-family claim.\n'
        'Its parallel adapter passed20/20 controls in each of the two runtimes;\n'
        'fixed controls passed18/18 in the report runtime too. Equivalence is\n'
        'within each runtime, not across NumPy/SciPy versions. No scorer changed.')
    handoff.write_text(text)
    report = DOCS / 'B1_TEST_REPORT.md'
    text = report.read_text()
    text = re.sub(r'Current status [^\n]+?fixed sample receipts are durable\.',
                  f'Current status {snapshot["utc"]}: {fixed}/1,400 fixed sample receipts are durable.', text, count=1)
    report.write_text(text)
    ws5 = DOCS / 'WS5_IMPLEMENTATION_STATUS.md'
    text = ws5.read_text()
    text = re.sub(r'Current [^\n]+?Slot10 reused',
        f'Current {snapshot["utc"]}: original selection continues; {len(slots)} slots allocated, states {states}. Slot10 reused', text, count=1)
    ws5.write_text(text)
    body = (OUT / 'parallel-statistics-checkpoint/pr-body.md').read_text()
    body = re.sub(r'Current checkpoint \([^\n]+?Both scoring controllers',
        f'Current checkpoint ({snapshot["utc"]}): {fixed}/1400 fixed B1 sample receipts are durable. '
        f'The original validation study has {len(slots)} allocated slots: {states}. Both scoring controllers', body, count=1)
    body += ('\nSelected-test statistics now also support bounded parallel groups. '
        'Twenty generated controls passed in each environment, with bit-identical sequential/parallel reports within each runtime. '
        'The fixed controls passed 18/18 in the report runtime. Cross-version numerical equivalence is not claimed. '
        'Frozen validation denominators and the separate 2300-slot selected family stay unchanged; '
        'the new module is pinned before any future freeze. Neither active scorer was changed.\n')
    (dest / 'pr-body.md').write_text(body)
    selected = [Path(__file__), REGISTRY, Path(ctx['receipt']), dest / 'intent.json', dest / 'pr-body.md']
    selected += [DOCS / name for name in ('B1_PARALLEL_STATISTICS.md', 'WS5_SELECTED_TEST_EXECUTION.md',
        'HANDOFF_v16.md', 'B1_TEST_REPORT.md', 'WS5_IMPLEMENTATION_STATUS.md')]
    selected += [Path('scripts/v16') / (name + '.py') for name in ('b1_official_freeze',
        'b1_selected_analysis', 'b1_selected_statistics', 'b1_selected_parallel',
        'test_b1_selected_parallel', 'test_b1_parallel_aggregates')]
    for name, _ in checks:
        selected.append(OUT / (name + '-launch.json'))
        for file in ('intent.json', 'result.json', 'runtime.json', 'tables.json', 'sequential-before.py'):
            p = OUT / name / file
            if p.exists(): selected.append(p)
    prior = OUT / 'selected-parallel-checkpoint'
    selected += [p for p in prior.iterdir() if p.is_file()]
    selected.append(OUT / 'selected-parallel-checkpoint-launch.json')
    selected += list((OUT / 'parallel-statistical-runtime-source-before').glob('*.py'))
    record(ctx, 'v16_selected_parallel_checkpoint_failure_ingestion',
        [prior / 'result.json'], status='FAIL', post_execution_ingestion=True,
        original_launch=artifact(OUT / 'selected-parallel-checkpoint-launch.json'))
    record(ctx, 'v16_selected_parallel_checkpoint_v2', [dest / 'intent.json'], status='VERIFIED_FOR_PUBLICATION')
    selected = sorted(set(portable_path(p) for p in selected))
    for name in selected:
        p = Path(name); raw = p.read_bytes()
        assert not p.is_symlink() and len(raw) < 8_000_000, name
        assert ('/' + 'Users' + '/').encode() not in raw, name
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}', raw), name
    subprocess.run(['git', 'add', '--', *selected], check=True)
    subprocess.run(['git', 'diff', '--cached', '--check'], check=True)
    stop()
    for name, cmd in [('commit', ['git', 'commit', '-m', 'perf(v16): verify selected parallel analysis in report runtime']),
                      ('push', ['git', 'push', 'origin', 'HEAD:refs/heads/research-v5-panel'])]:
        r = subprocess.run(cmd, capture_output=True, text=True)
        (dest / (name + '.redacted.log')).write_text(redact(r.stdout + '\n' + r.stderr))
        if r.returncode: raise RuntimeError(name + ' failed; inspect preserved log')
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    assert subprocess.check_output(['git', 'ls-remote', 'origin', 'refs/heads/research-v5-panel'], text=True).split()[0] == head
    put(dest / 'result.json', dict(utc=now(), status='PASS', head=head, files=len(selected),
        fixed_completed=fixed, validation_states=states, new_gpu_hours=0, pr_body_update_pending=True))
    print(json.dumps(dict(status='PASS', head=head, fixed_completed=fixed, validation_states=states)))


if __name__ == '__main__': main()
