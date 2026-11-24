"""Test a fixed shared-stereo delay repair on baseline signals only.

No clean target, method outputs, score optimization, or sample exclusions.
The original Step0 receipts and WAVs remain unchanged.
"""
from common import *
import csv
import numpy as np
import soundfile as sf
from threadpoolctl import threadpool_limits
from step0_stream import lag


def advance(wave, amount):
    out = np.zeros_like(wave)
    if amount > 0:
        out[:-amount] = wave[amount:]
    elif amount < 0:
        out[-amount:] = wave[:amount]
    else:
        out[:] = wave
    return out


def measure(a, b):
    return {channel: lag(a.mean(1) if channel == 'mono' else a[:, index],
                         b.mean(1) if channel == 'mono' else b[:, index])
            for index, channel in [(0, 'mono'), (0, 'left'), (1, 'right')]}


def main():
    ctx = launch('alignment-shared-shift-probe', __file__, parameters={
        'policy': 'advance V by original mono X-V lag; advance S by sum of original mono X-V and V-S lags',
        'common_frames': 1320960, 'padding': 'zero, no wraparound',
        'shared_LR_shift': True, 'clean_used': False, 'new_methods_scored': False,
        'gate_abs_lag_samples': 1, 'gate_max_flagged_files': 14})
    guard = mutex('alignment-shared-shift-probe')
    limits = threadpool_limits(limits=2)
    dest = OUT/'alignment-shared-shift-probe'; dest.mkdir()
    manifest = list(csv.DictReader((OUT/'local-only/run1400_handoff_light/manifest1400.csv').open()))
    put(dest/'intent.json', dict(utc=now(), parameters=ctx['parameters'],
        step0=artifact(OUT/'step0/result.json'), script=artifact(__file__)))
    results = []
    for row in manifest:
        stop(); sid = row['sample_id']
        original = read(OUT/'step0'/f'{sid}-result.json')
        shifts = {'input': 0, 'vae': original['lags']['input_vae']['mono']['lag_samples']}
        shifts['sonicmaster'] = shifts['vae'] + original['lags']['vae_sonicmaster']['mono']['lag_samples']
        if not original['lag_gate_flag'] and all(v == 0 for v in shifts.values()):
            checks = original['lags']; reused = True
        else:
            root = OUT/f"local-only/run1400-wavs-sdkfix/k{int(row['execution_shard'])+1}/audio"
            waves = {}
            for branch in shifts:
                path = root/f'{sid}_{branch}.wav'
                assert sha(path) == original['audio'][branch]['sha256'], 'H9 baseline hash mismatch'
                wave, sr = sf.read(path, dtype='float64', always_2d=True)
                assert sr == 44100
                waves[branch] = advance(wave[:1320960], shifts[branch])
            checks = {a+'_'+b: measure(waves[a], waves[b])
                      for a, b in [('input', 'vae'), ('vae', 'sonicmaster')]}
            reused = False
        flag = any(abs(checks[pair][channel]['lag_samples']) > 1
                   or checks[pair][channel]['silent'] or checks[pair][channel]['search_edge']
                   for pair in checks for channel in ['mono', 'left', 'right'])
        rec = dict(sample_id=sid, source_id=row['source_id'], original_flag=original['lag_gate_flag'],
                   shifts=shifts, after=checks, flagged=flag, reused_unchanged=reused)
        put(dest/f'{sid}.json', rec); results.append(rec)
        if len(results) % 50 == 0:
            print(json.dumps(dict(completed=len(results), flags=sum(r['flagged'] for r in results))), flush=True)
    result = dict(utc=now(), completed=len(results), expected=1400,
        original_flagged=sum(r['original_flag'] for r in results),
        repaired_flagged=sum(r['flagged'] for r in results),
        newly_flagged=sum(r['flagged'] and not r['original_flag'] for r in results),
        allowed_flagged=14, clean_used=False, new_methods_scored=False,
        alignment_adopted=False, originals_modified=False)
    result['status'] = 'PASS_DIAGNOSTIC_ONLY' if result['repaired_flagged'] <= 14 else 'FAIL_SHARED_DELAY_REPAIR'
    put(dest/'result.json', result)
    record(ctx, 'v16_alignment_shared_shift_probe', [dest/'intent.json', dest/'result.json'],
           status=result['status'], split='official_test')
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
