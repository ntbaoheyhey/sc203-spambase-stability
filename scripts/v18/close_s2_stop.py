"""Document the permitted second-failure stop; never execute or repair S2."""
import json
from pathlib import Path

from common import OUT, artifact, now, read
from close_validation import committed, fresh


def main():
    root = OUT / 'b1-official-analysis'
    execution = OUT / 'v18/s2-execution'
    old = read(root / 'binding.json')
    intent = read(root / 'attempts/0001/intent.json')
    result = read(execution / 'result.json')
    error = json.loads((execution / 'stdout.log').read_text())
    assert result['status'] == 'FAIL' and result['exit_code'] == 3
    assert error == dict(status='REFUSED_OR_FAILED',
        error='Immutable controller document differs', scientific_verdict=None)
    assert sorted(p.name for p in (root/'attempts').iterdir()) == ['0000', '0001']
    assert set(old) == {'sources', 'controller_binding', 'parameters'}
    assert old['controller_binding'] == intent['controller_binding']
    assert old['parameters'] == intent['parameters']
    assert len(old['sources']) == len(intent['sources'])
    differences = [(a, b) for a, b in zip(old['sources'], intent['sources']) if a != b]
    assert len(differences) == 1
    a, b = differences[0]
    assert a['path'] == b['path'] == 'scripts/v16/b1_collected_evidence.py'
    assert artifact(b['path']) == b
    forbidden = ['groups', 'statistical-runtime.json', 'attempts/0001/result.json',
                 'attempts/0001/analysis.json', 'attempts/0001/decisions.json',
                 'attempts/0001/collection-evidence.json', 'attempts/0001/report']
    assert not any((root/p).exists() for p in forbidden)
    for name in ['docs/v16/PREREG_v18_CSTAR.md', 'FROZEN_SELECTION_v18.json',
                 'docs/v16/V18_S2_DIAGNOSIS.md', 'docs/v16/OPERATIONAL_DEVIATIONS.md']:
        committed(name)
    record = dict(utc=now(), status='SECOND_FAILURE_STOP',
        classification='Immutable analysis binding rejects the committed provenance-check repair',
        error=error['error'], reruns=1, total_attempt_intents=2,
        old_source=a, repaired_source=b,
        old_binding=artifact(root/'binding.json'),
        second_intent=artifact(root/'attempts/0001/intent.json'),
        wrapper_result=artifact(execution/'result.json'),
        log=artifact(execution/'stdout.log'),
        failure_location='b1_official_analysis.run: atomic_document(DEST/binding.json), before its try/finally',
        absent_outputs=[str(root/p) for p in forbidden],
        original_attempt_preserved=True, numerical_analysis_started=False,
        fixed_B1_verdict=None, criteria={str(i):'NA' for i in range(1, 8)},
        metric_calls=0, model_calls=0, new_gpu_hours=0, cstar_test_scored=False,
        third_attempt_authorized=False,
        explanation='The attempt intent was durable before binding refusal. The inner result writer was not reached; the outer wrapper durably records FAIL. No replacement inner receipt is fabricated.',
        preflight_omission='The full cache-alias audit did not check that a repaired source pin conflicts with the retained immutable analysis binding. This avoidable omission consumed the permitted rerun.')
    fresh(OUT/'v18/s2-second-failure.json', record)
    lines = ['# Fixed B1 test report — second-failure stop', '',
        'The fixed scoring campaign has 1,400/1,400 stored sample receipts, but **no confirmatory fixed-B1 verdict is available**. S2 failed twice; the one permitted v18 rerun is exhausted. This is an execution failure, not evidence that B1 fails the seven scientific criteria.', '',
        'The original attempt 0000 rejected three content-addressed VAE cache aliases because their paths differed. After the committed check repair and seven passing generated-content controls, attempt 0001 refused the changed checker hash in the immutable analysis binding. The wrapper records exit code 3 and `Immutable controller document differs`. The refusal happened before collection verification and statistical imports; no group analysis, figures, CIs or decisions were generated. The inner failure receipt is absent because the binding write precedes its try/finally; the durable outer receipt is retained.', '',
        '| Locked criterion | B1-0 | B1-C |', '|---|---|---|',
        '| 1: mel-SSIM lower CI > 0 versus S | NA | NA |',
        '| 2: PQ delta >= -0.10 | NA | NA |',
        '| 3: KL <= 1.05 times S | NA | NA |',
        '| 4: one fidelity metric improves over X and blend 0.5 with CI | NA | NA |',
        '| 5: every registered group retained and reported | NA | NA |',
        '| 6: mean/per-attribute target guard | NA | NA |',
        '| 7: SSIM/guard point dominance over residual lambda=1 | NA | NA |', '',
        'All, Single/Double/Triple and all 19 types remain NOT EVALUABLE. Strongest/weakest types, source-clustered CIs, Holm results, B1 versus residual lambda=1, and B1 versus the 0.5 blend cannot be reported. No partial or validation number substitutes for a fixed-test result. Figure/group review is NA because no S2 output exists.', '',
        'The original 23 groups, 1,000 source resamples, 4,600 Holm slots, seven criteria, approved KL/PQ/lag amendment and 1e-6 tolerances are unchanged. External parity and lag failures remain disclosed in GATE_AMENDMENT_AUTHORIZED.md. No score, metric call, trial or GPU work was added by S2.', '',
        'C* is separately frozen as EXPLORATORY after validation; its test scoring is still unauthorized and absent. No third S2 attempt is allowed by v18. The old binding and both attempt intents remain untouched.', '',
        'Evidence: `outputs/v16_20261108T162135Z/v18/s2-second-failure.json`, `v18/s2-execution/`, `b1-official-analysis/attempts/0001/intent.json`, and `docs/v16/V18_S2_DIAGNOSIS.md`.', '']
    Path('docs/v16/B1_TEST_REPORT.md').write_text('\n'.join(lines))
    budget = Path('docs/v16/FIDELITY_BUDGET.md')
    text = budget.read_text()
    old_paragraph = next(p for p in text.split('\n\n') if p.startswith('B1 recovery awaits'))
    text = text.replace(old_paragraph,
        'B1 recovery is NOT EVALUABLE: S2 reached the explicit second-failure stop, before generating any statistics. The fixed campaign has 1,400 stored receipts, but no reviewed B1 recovery result or CI exists. The original baseline numbers and support below are unchanged; they are not a common-support B1 comparison. See B1_TEST_REPORT.md and v18/s2-second-failure.json. The approved KL/PQ/lag amendment remains unchanged; original external parity and lag checks remain FAIL.')
    assert text.count('| NOT SCORED |') == 23
    text = text.replace('| NOT SCORED |', '| NA — S2 STOP |')
    budget.write_text(text)
    print(json.dumps({'status':record['status'], 'reruns':record['reruns'], 'metric_calls':0}))


if __name__ == '__main__':
    main()
