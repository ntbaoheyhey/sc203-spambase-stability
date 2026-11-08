"""Recover a completed reporting artifact without rerendering or rescoring."""
from common import *
import ast
import csv


def main():
    ctx = launch('synthetic-report-receipt-recovery', __file__, parameters=dict(
        rerender=False, new_metric_calls=0, official_audio_read=False))
    dest = OUT/'synthetic-report-receipt-recovery'; dest.mkdir()
    root = OUT/'b1-synthetic-report'
    original = read(OUT/'b1-synthetic-report-launch.json')
    script = Path(original['script'])
    assert sha(script) == original['script_sha256_at_launch']
    original_result = read(root/'result.json')
    assert original_result['status'] == 'STRUCTURAL_PASS_PENDING_VISUAL_QA'
    assert all(original_result['checks'].values())
    # Verify the actual cause without running the script again. The local
    # assignment shadows common.record before its final attempted call.
    main_node = next(n for n in ast.parse(script.read_text()).body
                     if isinstance(n, ast.FunctionDef) and n.name == 'main')
    assignments = [n.lineno for n in ast.walk(main_node) if isinstance(n, ast.Name)
                   and n.id == 'record' and isinstance(n.ctx, ast.Store)]
    calls = [n.lineno for n in ast.walk(main_node) if isinstance(n, ast.Call)
             and isinstance(n.func, ast.Name) and n.func.id == 'record']
    assert len(assignments) == len(calls) == 1 and assignments[0] < calls[0]
    runs = [json.loads(x) for x in REGISTRY.read_text().splitlines() if x.strip()]
    assert not any(x['run_id'] == 'v16_b1_synthetic_report' for x in runs)
    snapshot = dest/'original_report_b1_synthetic.py'; snapshot.write_bytes(script.read_bytes())
    put(dest/'intent.json', dict(utc=now(), original_launch=artifact(OUT/'b1-synthetic-report-launch.json'),
        original_source=artifact(snapshot), original_result=artifact(root/'result.json'),
        cause='Local record dictionary shadows registry record function',
        assignment_line=assignments[0], call_line=calls[0],
        traceback_available=False, evidence='Source analysis; original process traceback not retained'))
    # Restore an append-only historical FAIL, with unknown run duration left
    # explicitly null instead of inventing an elapsed time from the resume.
    oldctx = dict(original, receipt=str(OUT/'b1-synthetic-report-launch.json'),
                  start=time.monotonic(), cpu_start=time.process_time())
    record(oldctx, 'v16_b1_synthetic_report',
        [snapshot, *sorted(p for p in root.iterdir() if p.is_file())],
        status='FAIL_REGISTRY_WRITE', wall_s=None, cpu_s=None,
        receipt_recovered_utc=now(), split='generated_synthetic_audio',
        failure='Verified local function-name shadow; reporting artifacts completed, registry append absent')
    means = list(csv.DictReader((root/'all_means.csv').open()))
    contrasts = list(csv.DictReader((root/'all_contrasts.csv').open()))
    assert len(means) == 5750 and len(contrasts) == 4600
    assert len({(r['group'],r['metric'],r['branch']) for r in means}) == len(means)
    assert len({(r['group'],r['metric'],r['method'],r['comparator']) for r in contrasts}) == len(contrasts)
    assert read(root/'rule-outcomes.json')['scientific_verdict'] is None
    visual = dict(utc=now(), status='PASS', image=artifact(root/'synthetic_pareto.png'),
        review_method='Agent viewed the full rendered PNG with view_image',
        observations=['All nine legend labels and point symbols are visible',
            'Axis titles, main title and explanatory text are legible and unclipped',
            'Synthetic-only scope and absence of method evidence are prominent',
            'Descriptive dominance line is labelled; no significance or benchmark claim'],
        new_render=False)
    put(dest/'visual-review.json', visual)
    result = dict(utc=now(), status='PASS', historical_failure_retained=True,
        metric_values_changed=False, means=len(means), contrasts=len(contrasts),
        report_visual_qa='PASS', new_metric_calls=0, new_embeddings=0, rerenders=0,
        new_gpu_hours=0, official_audio_read=False, original_duration='unavailable',
        scientific_verdict=None)
    put(dest/'result.json', result)
    record(ctx,'v16_synthetic_report_receipt_recovery',
        list(sorted(p for p in dest.iterdir() if p.is_file())),status='PASS',
        split='generated_synthetic_audio')
    print(json.dumps(result))


if __name__ == '__main__': main()
