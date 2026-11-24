"""Clean-free phase/delay diagnostic on official validation only.

No correction is adopted and no method score is calculated. The original
Step0 cross-correlation gate remains unchanged, regardless of these findings.
"""
from common import *
import numpy as np
import soundfile as sf
from scipy.signal import csd, welch, butter, sosfiltfilt
from threadpoolctl import threadpool_limits
from step0_stream import lag
from alignment_shared_shift_probe import advance

SR = 44100
BANDS = [(50, 200), (200, 1000), (1000, 4000), (4000, 16000)]


def phase_summary(a, b, delay):
    settings = dict(fs=SR, window='hann', nperseg=4096, noverlap=2048)
    f, cross = csd(a, b, **settings)
    _, pa = welch(a, **settings)
    _, pb = welch(b, **settings)
    coherence = np.clip(abs(cross)**2 / np.maximum(pa*pb, 1e-40), 0, 1)
    use = ((f >= 50) & (f <= 16000) & (coherence >= .8) &
           (pa >= pa.max()*1e-6) & (pb >= pb.max()*1e-6))
    residual = np.angle(cross*np.exp(2j*np.pi*f*delay/SR))
    weights = abs(cross)[use]
    if weights.sum() == 0:
        return dict(eligible_bins=0, phase_mae_rad=None, circular_spread=None,
                    coherent_power_fraction=0.)
    weights = weights/weights.sum()
    return dict(eligible_bins=int(use.sum()),
                phase_mae_rad=float(np.sum(weights*abs(residual[use]))),
                circular_spread=float(1-abs(np.sum(weights*np.exp(1j*residual[use])))),
                coherent_power_fraction=float(abs(cross)[use].sum()/max(abs(cross).sum(), 1e-30)))


def pair_diagnostic(a, b):
    # Eight seconds, fixed location before inspecting any phase result.
    aa, bb = a[SR:9*SR], b[SR:9*SR]
    channels = []
    for ch in range(2):
        raw = lag(aa[:, ch], bb[:, ch])
        bands = []
        for low, high in BANDS:
            sos = butter(4, [low, high], btype='bandpass', fs=SR, output='sos')
            fa = sosfiltfilt(sos, aa[:, ch])[SR:-SR]
            fb = sosfiltfilt(sos, bb[:, ch])[SR:-SR]
            bands.append(dict(low_hz=low, high_hz=high, **lag(fa, fb, 128)))
        channels.append(dict(channel=['left', 'right'][ch], raw=raw, bands=bands,
                             after_raw_delay_phase=phase_summary(aa[:, ch], bb[:, ch], raw['lag_samples'])))
    return channels


def main():
    ctx = launch('alignment-phase-val', __file__, parameters={
        'split': 'official_val', 'segment_seconds': [1, 9],
        'bands_hz': BANDS, 'bandpass_order': 4, 'filter_phase': 'zero',
        'bandpass_trim_each_end_s': 1, 'lag_limits': {'raw': 2048, 'bands': 128},
        'welch_nperseg': 4096, 'welch_hop': 2048,
        'phase_coherence_min': .8, 'phase_power_floor_db': -60,
        'phase_range_hz': [50, 16000], 'clean_used': False,
        'correction_adopted': False, 'gate_changed': False, 'new_methods_scored': False})
    guard = mutex('alignment-phase-val')
    limits = threadpool_limits(limits=2)
    root = OUT/'local-only/kaggle-val64-collected-v2/val64'
    source = read(root/'result.json')
    dest = OUT/'alignment-phase-val'; dest.mkdir()
    put(dest/'intent.json', dict(utc=now(), parameters=ctx['parameters'],
        inputs=[artifact(root/'result.json'), artifact(OUT/'alignment-val-diagnostic/result.json')]))
    results = []
    for row in source['rows']:
        stop(); assert row['official_split'] == 'val'
        sid = row['sample_id']; waves = {}
        for b in ['input', 'vae', 'sonicmaster']:
            p = root/'audio'/f'{sid}_{b}.wav'
            assert sha(p) == row['hashes'][b], 'H9 input hash mismatch'
            w, sr = sf.read(p, dtype='float64', always_2d=True)
            assert sr == SR and w.shape[1] == 2
            waves[b] = w
        original = read(OUT/'alignment-val-diagnostic'/f'{sid}.json')
        rec = dict(sample_id=sid, source_id=row['source_id'], specifics=row['specifics'],
                   original_flag=original['flagged'],
                   pairs={a+'_'+b: pair_diagnostic(waves[a], waves[b])
                          for a, b in [('input', 'vae'), ('vae', 'sonicmaster')]})
        # A known common delay must produce the expected cross-spectrum slope.
        # Pure delay controls use each file, not favorable hand-picked signals.
        control = waves['input'][SR:9*SR, 0]
        rec['controls'] = [dict(delay=d, measured=lag(control, advance(control, -d), 128),
            phase=phase_summary(control, advance(control, -d), d)) for d in [0, -8, 8]]
        put(dest/f'{sid}.json', rec); results.append(rec)
        if len(results) % 8 == 0:
            print(json.dumps(dict(utc=now(), completed=len(results), expected=64)), flush=True)
    summary = dict(utc=now(), status='DIAGNOSTIC_COMPLETE', samples=len(results),
                   phase_metrics='Residual phase after raw cross-correlation delay; no clean target',
                   controls_correct_lag=sum(c['measured']['lag_samples'] == c['delay']
                       for r in results for c in r['controls']), controls_total=len(results)*3,
                   correction_adopted=False, gate_changed=False, new_methods_scored=False)
    summary['groups'] = []
    for flagged in [False, True]:
        for pair in ['input_vae', 'vae_sonicmaster']:
            records = [c for r in results if r['original_flag'] == flagged for c in r['pairs'][pair]]
            phase = [c['after_raw_delay_phase']['phase_mae_rad'] for c in records
                     if c['after_raw_delay_phase']['phase_mae_rad'] is not None]
            spans = [max(b['lag_samples'] for b in c['bands'])-min(b['lag_samples'] for b in c['bands'])
                     for c in records]
            summary['groups'].append(dict(original_flag=flagged, pair=pair, channels=len(records),
                residual_phase_median_rad=float(np.median(phase)) if phase else None,
                band_lag_span_median_samples=float(np.median(spans)),
                band_search_edge_channels=sum(any(b['search_edge'] for b in c['bands']) for c in records)))
    put(dest/'result.json', summary)
    record(ctx, 'v16_alignment_phase_val', [dest/'intent.json', dest/'result.json'],
           split='official_val', input_manifest=artifact(root/'result.json'), status='DIAGNOSTIC_COMPLETE')
    print(json.dumps(summary), flush=True)


if __name__ == '__main__':
    main()
