"""Kaggle-only controlled distortions for new v33 attribute/LSD wrappers."""
import json
from pathlib import Path
import time


def main(spec):
    assert (Path('/') / 'kaggle/input').is_dir()
    from .c1_runtime import materialize
    base = Path('src/lanes/c3/eval')
    materialize(json.loads((base/'c1_sources.json').read_text()), Path.cwd())
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(spec['offline_bootstrap'])
    import numpy as np
    from scipy.signal import butter, sosfilt, lfilter
    from .sonicmaster_types import TYPES, evaluate, official_functions, SOURCE_SHA256
    from .lsd import log_spectral_distance
    started = time.monotonic()
    rate = 44100
    t = np.arange(rate*4, dtype=np.float64)/rate
    rng = np.random.default_rng(20261120)
    tones = sum(np.sin(2*np.pi*f*t + i*0.11) for i,f in enumerate([60,120,300,900,2500,5000,9000,14000,18000])) / 12
    envelope = (0.35+0.35*np.sin(2*np.pi*1.7*t)**2)*(0.2+0.8*((t % 0.5)<0.08))
    left = tones*envelope + rng.normal(0, 1e-5, len(t))
    clean = np.stack([left, 0.75*np.roll(left, 9)+0.02*np.sin(2*np.pi*711*t)], axis=1).astype(np.float32)
    bands = dict(clarity=(4000,22000), bright=(6000,22000), dark=(6000,22000),
                 airy=(10000,22000), warm=(20,400), boom=(20,150), mud=(200,500), vocal=(350,3500))
    rows, failures = [], []

    def run(name, operation):
        try:
            detail = operation()
            rows.append(dict(name=name, status='PASS', detail=detail))
        except Exception as error:
            failures.append(dict(name=name, error_type=type(error).__name__))
            rows.append(dict(name=name, status='FAIL', error_type=type(error).__name__))

    def attribute_control(kind):
        reference = clean
        if kind in bands:
            sos = butter(4, bands[kind], btype='bandpass', fs=rate, output='sos')
            degraded = clean + 0.8*sosfilt(sos, clean, axis=0)
        elif kind in {'xband','mic'}:
            degraded = sosfilt(butter(4, 2000, fs=rate, output='sos'), clean, axis=0)
        elif kind in {'small','big','mix','real'}:
            noise = rng.normal(0,0.1,clean.shape)
            reference = (noise*np.exp(-t[:,None]/0.06)).astype(np.float32)
            degraded = noise*np.exp(-t[:,None]/0.25)
        elif kind == 'volume':
            degraded = clean*0.4
        elif kind == 'clip':
            degraded = np.clip(clean,-0.02,0.02)
        elif kind == 'comp':
            degraded = np.tanh(clean*6)/6
        elif kind == 'punch':
            degraded = lfilter(np.ones(300)/300, [1.0], clean, axis=0)
        elif kind == 'stereo':
            mid = clean.mean(axis=1)
            side = (clean[:,0]-clean[:,1])*0.5*0.2
            degraded = np.stack([mid+side,mid-side],axis=1)
        else:
            raise AssertionError('Uncovered type')
        degraded = degraded.astype(np.float32)
        restored = evaluate(reference,degraded,reference,[kind])['metrics'][kind]
        unchanged = evaluate(reference,degraded,degraded,[kind])['metrics'][kind]
        assert restored['status']==unchanged['status']=='VALID'
        a, b = restored['values'], unchanged['values']
        fields = [key for key in a if key.endswith('abs_error_after')]
        assert fields
        details = {}
        for after in fields:
            before = after.removesuffix('after')+'before'
            assert abs(a[after])<=1e-10
            assert abs(b[after]-b[before])<=1e-10
            details[after] = dict(restored=a[after], uncorrected=b[after])
        assert any(b[field]>1e-12 for field in fields), 'Distortion failed to exercise proxy'
        return details

    for kind in TYPES:
        run('attribute_'+kind, lambda kind=kind: attribute_control(kind))

    def gain_order():
        values = [evaluate(clean,clean*gain,clean*gain,['volume'])['metrics']['volume']['values']['abs_error_after'] for gain in (0.8,0.4)]
        assert 0<values[0]<values[1]
        return dict(errors=values)
    run('volume_error_order',gain_order)

    def decay_order():
        estimates = [official_functions()['estimate_rt60'](np.exp(-t/tau), rate) for tau in (0.04,0.12)]
        assert 0<estimates[0]<estimates[1]
        return dict(rt60_estimates=estimates)
    run('rt60_impulse_decay_order',decay_order)

    def lsd_controls():
        identity = log_spectral_distance(clean,clean)['value']
        gain = log_spectral_distance(clean,clean*0.5)['value']
        anti = np.stack([left,-left],axis=1).astype(np.float32)
        antiphase = log_spectral_distance(anti,anti*0.5)['value']
        assert identity==0 and gain>0 and antiphase>0
        return dict(identity=identity,gain=gain,antiphase_gain=antiphase)
    run('lsd_identity_gain_stereo',lsd_controls)

    def guards():
        rejected = []
        for name, candidate, rate_ in [('support',clean[:-1],rate),('rate',clean,48000),
                                      ('nonfinite',clean*np.nan,rate)]:
            try:
                evaluate(clean,clean,candidate,['volume'],sample_rate=rate_)
            except AssertionError:
                rejected.append(name)
        assert rejected==['support','rate','nonfinite']
        silence=evaluate(clean*0,clean*0,clean*0,['volume'])['metrics']['volume']['status']
        assert silence=='UNDEFINED_SILENT_MONO'
        return dict(rejected=rejected,silence=silence)
    run('input_missingness_guards',guards)
    result=dict(status='PASS' if not failures else 'FAIL',campaign='v33',task='D.3',
                source_sha256=SOURCE_SHA256,controls=rows,failures=failures,
                n_controls=len(rows),n_pass=sum(r['status']=='PASS' for r in rows),
                scientific_data_used=False,synthetic_seed=20261120,wall_s=time.monotonic()-started,
                runtime=json.loads(Path('runtime-lock.json').read_text()),
                scope='Implementation controls; no perceptual-validity or full-harness certification')
    out=Path('c3-v33-metric-controls');out.mkdir(exist_ok=True)
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps(dict(status=result['status'],n_controls=len(rows),n_pass=result['n_pass'])),flush=True)
    assert not failures, 'Preserve failed controls and diagnose without changing metric arithmetic'
