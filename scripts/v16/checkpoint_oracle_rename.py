"""Publish the completed partial oracle and original-study recovery evidence."""
from common import *
from collections import Counter


def main():
    ctx = launch('oracle-rename-publication', __file__, device='git-network',
                 parameters=dict(new_metrics=0, new_trials=0, new_gpu_hours=0))
    dest = OUT / 'oracle-rename-publication'; dest.mkdir()
    assert subprocess.check_output(['git', 'branch', '--show-current'], text=True).strip() == 'research-v5-panel'
    assert not subprocess.check_output(['git', 'diff', '--cached', '--name-only'], text=True).strip()
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    remote = subprocess.check_output(['git', 'ls-remote', 'origin', 'refs/heads/research-v5-panel'], text=True).split()[0]
    subprocess.run(['git', 'merge-base', '--is-ancestor', remote, head], check=True)
    for name in ('TA_ADDENDUM_DIRECTION_B.md', 'TA_ADDENDUM_DIRECTION_B.pdf'):
        assert (DOCS / name).read_bytes() == subprocess.check_output(['git', 'show', '7e97845e:docs/v16/' + name])
    oracle = read(OUT / 'c-partial-oracle-analysis/result.json')
    assert oracle['status'] == 'COMPLETE' and oracle['samples'] == oracle['sources'] == 21
    assert artifact(oracle['report']['path']) == oracle['report']
    assert artifact(oracle['summary']['path']) == oracle['summary']
    paper = read('paper/v16/review.json')
    assert paper['status'] == 'PASS'
    old_registry = subprocess.check_output(['git', 'show', 'HEAD:' + str(REGISTRY)])
    assert REGISTRY.read_bytes().startswith(old_registry)
    events = [json.loads(line) for line in (OUT / 'local-only/b1-official-validation/study/journal/events.jsonl').read_text().splitlines()]
    slots = {e['details']['slot_id']: e['details'] for e in events if 'slot_id' in e['details']}
    states = dict(Counter(s['status'] for s in slots.values()))
    fixed = len(list((OUT / 'local-only/b1-official-fixed/campaign/samples').glob('*.json')))
    snapshot = dict(utc=now(), fixed_completed=fixed, validation_allocated=len(slots),
        validation_states=states, processes_preserved=[68544, 3761], head_before=head,
        remote_before=remote, oracle=oracle['summary'], new_gpu_hours=0,
        protocol_amendment_authorized=True, scientific_verdict=None)
    put(dest / 'intent.json', snapshot)
    handoff = DOCS / 'HANDOFF_v16.md'
    text = handoff.read_text()
    text = re.sub(r'Semantic checkpoint [^.]+\.\d+\+00:00\.', 'Semantic checkpoint ' + snapshot['utc'] + '.', text, count=1)
    text = text.replace('215/1400 durable sample receipts.', f'{fixed}/1400 durable sample receipts.')
    text = text.replace("12 allocated slots: {'FAIL': 2, 'COMPLETE': 9, 'INTENT': 1}.", f'{len(slots)} allocated slots: {states}.')
    handoff.write_text(text)
    selected = [Path(__file__), REGISTRY, Path(ctx['receipt'])]
    selected += [DOCS / name for name in ('B1_TEST_REPORT.md', 'C_ORACLE_PILOT.md',
        'HANDOFF_v16.md', 'PAPER_ROADMAP_v3.md', 'REQUIREMENT_EVIDENCE_MAP.md',
        'WS5_IMPLEMENTATION_STATUS.md')]
    selected += [Path('paper/v16') / name for name in ('METHOD_B1.md', 'FIDELITY_BUDGET.md', 'review.json')]
    for name in ('c-partial-oracle-analysis', 'c-partial-oracle-runtime-repair',
                 'c-partial-oracle-runtime-repair-dispatch', 'paper-authorization-refresh',
                 'validation-rename-dispatch', 'validation-rename-continuation',
                 'oracle-rename-checkpoint', 'oracle-rename-publication'):
        selected += [p for p in (OUT / name).rglob('*') if p.is_file()]
        receipt = OUT / (name + '-launch.json')
        if receipt.exists(): selected.append(receipt)
    record(ctx, 'v16_oracle_rename_publication', [dest / 'intent.json'], status='VERIFIED_FOR_PUBLICATION')
    selected = sorted(set(portable_path(p) for p in selected))
    for name in selected:
        p = Path(name); raw = p.read_bytes()
        assert not p.is_symlink() and len(raw) < 8_000_000, name
        assert p.suffix not in {'.wav', '.pickle', '.npy', '.npz'}, name
        assert ('/' + 'Users' + '/').encode() not in raw, name
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}', raw), name
    subprocess.run(['git', 'add', '--', *selected], check=True)
    subprocess.run(['git', 'diff', '--cached', '--check'], check=True)
    stop()
    for name, cmd in [('commit', ['git', 'commit', '-m', 'docs(v16): publish measured EQ oracle and validation recovery']),
                      ('push', ['git', 'push', 'origin', 'HEAD:refs/heads/research-v5-panel'])]:
        r = subprocess.run(cmd, capture_output=True, text=True)
        (dest / (name + '.redacted.log')).write_text(redact(r.stdout + '\n' + r.stderr))
        if r.returncode: raise RuntimeError(name + ' failed; inspect preserved log')
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    assert subprocess.check_output(['git', 'ls-remote', 'origin', 'refs/heads/research-v5-panel'], text=True).split()[0] == head
    result = dict(utc=now(), status='PASS', head=head, files=len(selected),
                  fixed_completed=fixed, validation_states=states, new_gpu_hours=0,
                  pr_body_update_pending=True)
    put(dest / 'result.json', result)
    print(json.dumps(result))


if __name__ == '__main__': main()
