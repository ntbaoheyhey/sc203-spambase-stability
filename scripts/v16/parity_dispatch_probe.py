"""Controlled CPU arithmetic diagnostics on the same locked 50 baselines."""
from common import *
import csv
import sys
import numpy as np
from threadpoolctl import threadpool_info, threadpool_limits
from upstream_runtime import MEL


def main():
    label = sys.argv[1]
    assert re.fullmatch('[a-z0-9-]+', label)
    name = 'parity-dispatch-' + label
    ctx = launch(name, __file__, parameters=dict(
        new_methods_scored=False, relative_tolerance=1e-6, absolute_floor=1e-12,
        threads=1, numpy_disable_cpu_features=os.environ.get('NPY_DISABLE_CPU_FEATURES', ''),
        openblas_coretype=os.environ.get('OPENBLAS_CORETYPE', 'default')))
    guard = mutex(name)
    limits = threadpool_limits(limits=1)
    dest = OUT/name
    dest.mkdir()
    light = OUT/'local-only/run1400_handoff_light'
    manifest_path = light/'manifest1400.csv'
    score_path = light/'raw_metrics/evaluation/per_sample.csv'
    rows = list(csv.DictReader(manifest_path.open(encoding='utf-8-sig')))
    selected = sorted(rows, key=lambda r: hashlib.sha256((r['sample_id']+'v16-parity').encode()).hexdigest())[:50]
    scores = {(r['sample_id'], r['branch'], r['metric']): float(r['value'])
        for r in csv.DictReader(score_path.open(encoding='utf-8-sig'))}
    runtime = [dict(user_api=r['user_api'], internal_api=r['internal_api'],
        version=r['version'], architecture=r.get('architecture'), num_threads=r['num_threads'])
        for r in threadpool_info()]
    put(dest/'intent.json', dict(parameters=ctx['parameters'], runtime=runtime,
        inputs=[artifact(manifest_path), artifact(score_path)],
        samples=[r['sample_id'] for r in selected], source=artifact(__file__)))
    checks = []
    vectors = {}
    for row in selected:
        stop()
        sid = row['sample_id']
        original = read(OUT/'step0'/f'{sid}-result.json')
        root = OUT/f"local-only/run1400-wavs-sdkfix/k{int(row['execution_shard'])+1}/audio"
        mels = {}
        for branch in ['input', 'vae', 'sonicmaster', 'clean']:
            path = root/f'{sid}_{branch}.wav'
            assert sha(path) == original['audio'][branch]['sha256'], 'H9 hash mismatch'
            mels[branch] = MEL['get_log_mel'](str(path))
            vectors[sid+'_'+branch] = mels[branch].mean(1)
        for branch in ['input', 'vae', 'sonicmaster']:
            values = dict(kl_x1000=float(MEL['compute_kl'](mels[branch], mels['clean'])*1000),
                ssim=float(MEL['compute_ssim'](mels[branch], mels['clean'])))
            for metric, actual in values.items():
                expected = scores[(sid, branch, metric)]
                tolerance = max(abs(expected)*1e-6, 1e-12)
                checks.append(dict(sample_id=sid, branch=branch, metric=metric,
                    actual=actual, expected=expected, error=abs(actual-expected),
                    tolerance=tolerance, passed=abs(actual-expected)<=tolerance))
        if len(checks) % 60 == 0:
            print(json.dumps(dict(completed=len(checks)//6, expected=50)), flush=True)
    put(dest/'checks.json', checks)
    np.savez(dest/'mean_mel_vectors.npz', **vectors)
    result = dict(utc=now(), status='PASS' if all(c['passed'] for c in checks) else 'FAIL',
        samples=50, total_checks=len(checks), runtime=runtime, new_methods_scored=False,
        failed_by_metric={m: sum(not c['passed'] for c in checks if c['metric']==m)
            for m in ['kl_x1000', 'ssim']},
        max_kl_abs_error=max(c['error'] for c in checks if c['metric']=='kl_x1000'))
    put(dest/'result.json', result)
    record(ctx, 'v16_'+name.replace('-', '_'), [dest/'intent.json', dest/'result.json',
        dest/'checks.json', dest/'mean_mel_vectors.npz'], split='official_test',
        status=result['status'], seed=None)
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
