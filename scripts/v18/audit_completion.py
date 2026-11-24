"""Verify final validation coverage and unchanged scientific bindings, without scoring."""
import collections
import json
from pathlib import Path
import subprocess

from common import OUT, artifact, now, read, stop
from comp_audit import STUDY, index


def main():
    stop()
    initial = read(OUT/'v18/state-check.json')
    assert artifact(STUDY/'journal/events.jsonl') == initial['journal']
    events = [json.loads(line) for line in (STUDY/'journal/events.jsonl').read_text().splitlines()]
    slots = {e['details']['slot_id']:e['details'] for e in events if 'slot_id' in e['details']}
    union = index('final-candidate-union.json')['configurations']
    final = [index(p.name) for p in STUDY.glob('final-*.json') if len(p.stem)==70]
    assert len(final)==150 and {r['config_sha256']:r['config'] for r in final}==union
    counts = collections.Counter(r['status'] for r in final)
    assert counts=={'EVALUATED':147,'UNAVAILABLE':3}
    assert collections.Counter(r['status'] for r in slots.values())=={'COMPLETE':148,'FAIL':2}
    unavailable = sorted(r['config_sha256'] for r in final if r['status']=='UNAVAILABLE')
    assert unavailable==sorted(slots[s]['config_sha256'] for s in (0,4,37))
    metrics = OUT/'local-only/b1-official-validation/execution/metrics'
    missing = sorted((artifact(p) for p in metrics.glob('*/intent.json')
                      if not (p.parent/'result.json').exists()),key=lambda p:p['path'])
    assert missing==sorted((r['intent'] for r in initial['unresolved_requests']),key=lambda p:p['path'])
    binding = read(OUT/'b1-official-validation/binding.json')
    for pin in binding['sources']:
        assert artifact(pin['path'])==pin
    policy = ['docs/v16/PREREG_v16_B1.md','docs/v16/PREREG_v16_B1_SUPPORT_AMENDMENT.md',
              'docs/v16/WS5_PROSPECTIVE_SELECTION.md','docs/v16/WS5_VALIDATION_COVERAGE_EXTENSION.md',
              'docs/v16/GATE_AMENDMENT_AUTHORIZED.md','docs/v16/GATE_AMENDMENT_AUTHORIZED.json']
    paths = [p['path'] for p in binding['sources']]+policy
    unchanged = subprocess.check_output(['git','diff','7f354354','--',*paths])
    assert not unchanged
    absent = [OUT/'b1-selected-test',OUT/'local-only/b1-selected-test']
    assert not any(p.exists() for p in absent)
    result = dict(utc=now(),status='PASS',journal_unchanged=initial['journal'],
                  slots=150,complete=148,fail=2,final_counts=dict(counts),unavailable_slots=[0,4,37],
                  metric_intents=len(list(metrics.glob('*/intent.json'))),
                  metric_results=len(list(metrics.glob('*/result.json'))),
                  unresolved_intents=missing,scientific_binding=artifact(OUT/'b1-official-validation/binding.json'),
                  binding_and_policy_diff_against='7f354354',binding_and_policy_diff_empty=True,
                  checked_paths=paths,cstar_test_directories_absent=[str(p) for p in absent],
                  new_gpu_hours=0,official_metric_calls_in_this_audit=0)
    with (OUT/'v18/completion-boundaries.json').open('x') as stream:
        json.dump(result,stream,indent=2)
        stream.write('\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('checked_paths','unresolved_intents')}))


if __name__=='__main__':
    main()
