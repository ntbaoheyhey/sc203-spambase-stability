"""Independent validation lag audit and known-delay controls, no method scores."""
from common import *
import numpy as np
import soundfile as sf
from threadpoolctl import threadpool_limits
from step0_stream import lag
from alignment_shared_shift_probe import advance, measure


def main():
    ctx = launch('alignment-val-diagnostic', __file__, parameters={
        'common_frames': 1320960, 'lag_limit_samples': 2048,
        'synthetic_delays': [0, 8, -8], 'synthetic_control_frames': 88200,
        'clean_used': False, 'new_methods_scored': False,
        'gate_abs_lag_samples': 1, 'gate_max_flagged_fraction': 0.01})
    guard = mutex('alignment-val-diagnostic')
    limits = threadpool_limits(limits=2)
    root = OUT/'local-only/kaggle-val64-collected-v2/val64'
    source = read(root/'result.json')
    assert source['status'] == 'COMPLETE'
    dest = OUT/'alignment-val-diagnostic'; dest.mkdir()
    put(dest/'intent.json', dict(utc=now(), parameters=ctx['parameters'],
        validation=artifact(root/'result.json'), script=artifact(__file__),
        lag_implementation=artifact('scripts/v16/step0_stream.py')))
    results = []
    for row in source['rows']:
        stop(); sid = row['sample_id']; waves = {}; hashes = {}
        assert row['official_split'] == 'val'
        for branch in ['input', 'vae', 'sonicmaster']:
            p = root/'audio'/f'{sid}_{branch}.wav'
            assert sha(p) == row['hashes'][branch], 'H9 validation hash mismatch'
            w, sr = sf.read(p, dtype='float64', always_2d=True)
            assert sr == 44100 and w.shape[1] == 2 and len(w) >= 1320960
            waves[branch] = w[:1320960]; hashes[branch] = artifact(p)
        checks = {a+'_'+b: measure(waves[a], waves[b])
                  for a, b in [('input', 'vae'), ('vae', 'sonicmaster')]}
        controls = []
        a = waves['input'][44100:132300].mean(1)
        for delay in [0, 8, -8]:
            rec = lag(a, advance(a, -delay), limit=128)
            controls.append(dict(expected_delay=delay, **rec,
                passed=rec['lag_samples'] == delay and not rec['silent']))
        flag = any(abs(c['lag_samples']) > 1 or c['silent'] or c['search_edge']
                   for p in checks.values() for c in p.values())
        intervals = {p: dict(lower=max(c['lag_samples']-1 for c in cc.values()),
                              upper=min(c['lag_samples']+1 for c in cc.values()))
                     for p, cc in checks.items()}
        result = dict(sample_id=sid, source_id=row['source_id'], specifics=row['specifics'],
                      hashes=hashes, checks=checks, controls=controls,
                      flagged=flag, shared_shift_intervals=intervals)
        put(dest/f'{sid}.json', result); results.append(result)
        if len(results) % 8 == 0:
            print(json.dumps(dict(completed=len(results), flags=sum(r['flagged'] for r in results))), flush=True)
    summary = dict(utc=now(), samples=len(results), sources=len({r['source_id'] for r in results}),
        original_flagged=sum(r['flagged'] for r in results),
        allowed_flagged=int(0.01*len(results)),
        synthetic_controls_passed=sum(c['passed'] for r in results for c in r['controls']),
        synthetic_controls_total=sum(len(r['controls']) for r in results),
        no_shared_shift={p: sum(r['shared_shift_intervals'][p]['lower'] >
            r['shared_shift_intervals'][p]['upper'] for r in results) for p in checks},
        alignment_applied=False, clean_used=False, method_scoring_authorized=False,
        status='DIAGNOSTIC_COMPLETE')
    put(dest/'result.json', summary)
    record(ctx, 'v16_alignment_val_diagnostic', [dest/'intent.json', dest/'result.json'],
           status=summary['status'], split='official_val', seed=None,
           input_manifest=artifact(root/'result.json'))
    print(json.dumps(summary), flush=True)


if __name__ == '__main__':
    main()
