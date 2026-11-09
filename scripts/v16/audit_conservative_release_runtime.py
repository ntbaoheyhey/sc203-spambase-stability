"""Read-only real storage timing and proof check before the continuation."""
from common import *
import ast
from b1_realized_storage import RealizedSavings, FIXED_ROOTS, VALIDATION_ROOTS, allocation
from b1_conservative_release_budget import conservative_required


def main():
    ctx = launch('conservative-release-runtime-audit', __file__, device='metadata-audit',
                 parameters=dict(new_metrics=0, new_trials=0, new_gpu_hours=0))
    dest = OUT / 'conservative-release-runtime-audit'; dest.mkdir()
    put(dest / 'intent.json', dict(utc=now(), parameters=ctx['parameters'],
        sources=[artifact('scripts/v16/' + n + '.py') for n in
                 ('b1_conservative_release_budget', 'continue_validation_bounded')]))
    old = subprocess.check_output(['git', 'show', '539d8d33:scripts/v16/continue_validation_bounded.py'], text=True)
    current = Path('scripts/v16/continue_validation_bounded.py').read_text()
    def preflight(source):
        return ast.dump(next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef)
                             and n.name == 'inspect_resolved_pending'))
    assert preflight(old) == preflight(current)
    savings = RealizedSavings()
    initial = time.monotonic(); full = savings.capacity(); initial_s = time.monotonic() - initial
    repeats = []
    for _ in range(3):
        start = time.monotonic(); proof = savings.capacity()
        repeats.append(time.monotonic() - start)
    used_validation = proof['used_validation_bytes']
    fast_times = []
    for _ in range(3):
        start = time.monotonic(); savings.verify_unchanged()
        released = sum(r['upper_bytes'] for r in savings.branches.values())
        actual = sum(r['actual_bytes'] for r in savings.branches.values())
        required = conservative_required(released, used_validation)
        free = __import__('shutil').disk_usage('.').free
        fast_times.append(time.monotonic() - start)
    assert proof['used_fixed_bytes'] >= actual
    assert required >= proof['required_free_bytes']
    result = dict(utc=now(), status='PASS', initialization_s=initial_s,
        full_repeated_s=repeats, conservative_repeated_s=fast_times,
        complete_branches=len(savings.branches), signatures=len(savings.signatures),
        conservative_required_free=required, original_required_free=proof['required_free_bytes'],
        current_free=free, conservative_path_fits=free >= required,
        extra_reserve_bytes=required-proof['required_free_bytes'],
        preflight_ast_unchanged=True, new_metrics=0, new_trials=0, new_gpu_hours=0)
    put(dest / 'result.json', result)
    record(ctx, 'v16_conservative_release_runtime_audit', [dest / 'intent.json', dest / 'result.json'], status='PASS')
    print(json.dumps(result), flush=True)


if __name__ == '__main__': main()
