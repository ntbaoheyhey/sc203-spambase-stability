"""Synthetic waveform and PCM export controls, never a validation trial."""
from common import *
import io
import itertools
import numpy as np
import soundfile as sf
from b1_transfer import transfer
from b1_selection_transform import SelectionConfig, render, smooth_ratio


def wav_bytes(wave):
    stream = io.BytesIO()
    sf.write(stream, np.clip(wave, -1, 1), 44100, format='WAV', subtype='PCM_16')
    return stream.getvalue()


def main():
    ctx = launch('b1-selection-transform-controls', __file__, parameters=dict(
        scope='synthetic_only', seed=20261108, frames=10001, trials_started=0,
        official_val_audio_read=False, official_test_audio_read=False))
    dest = OUT/'b1-selection-transform-controls'; dest.mkdir()
    put(dest/'intent.json', dict(utc=now(), parameters=ctx['parameters'],
        implementation=artifact('scripts/v16/b1_selection_transform.py'),
        locked_implementation=artifact('scripts/v16/b1_transfer.py'),
        specification=artifact(DOCS/'WS5_PROSPECTIVE_SELECTION.md')))
    checks = []
    def check(name, value): checks.append(dict(name=name, passed=bool(value)))
    def reject(name, fn):
        try: fn(); good=False
        except (ValueError, RuntimeError): good=True
        check(name, good)
    rng = np.random.default_rng(20261108)
    x = rng.normal(0, .05, (10001, 2)); v = .6*x
    s = v*np.array([.7, 1.8])
    for variant in ('B1-0', 'B1-C'):
        original, _ = transfer(x, v, s, variant)
        full = SelectionConfig(variant, 1., 1, 1, 30)
        actual, _ = render(x, v, s, full, scope='synthetic')
        check(variant+'_reduces_exactly_to_fixed_b1', np.array_equal(original, actual))
        config = SelectionConfig(variant, .25, 1, 1, 30)
        actual, _ = render(x, v, s, config, scope='synthetic')
        check(variant+'_alpha_mixes_in_waveform_domain', np.array_equal(actual, .25*original+.75*s))
    # PCM16 edge values and out-of-range values: alpha0 is byte-identical after export.
    edges = np.resize(np.array([-2., -1., -1+2**-15, -2**-16, 0., 2**-16, 1-2**-15, 1., 2.]), (10001, 2))
    for mode in ('B1-0', 'B1-C', 'route'):
        config = SelectionConfig(mode, 0., 9, 9, 5)
        y, diag = render(x, v, edges, config, scope='synthetic',
                         resolved_route='B1-C' if mode == 'route' else None)
        check(mode+'_alpha0_waveform_identity', np.array_equal(y, edges))
        check(mode+'_alpha0_pcm16_identity', wav_bytes(y) == wav_bytes(edges))
    config = SelectionConfig('route', .9, 9, 9, 5)
    y, _ = render(x, v, s, config, scope='synthetic', resolved_route='S')
    check('S_route_exact_identity', np.array_equal(y, s))
    # Uniform geometric gain remains fixed under every prospective smoothing width/clamp.
    for tw, fw, clamp in itertools.product((1, 3, 5, 9), (1, 3, 5, 9), (5, 10, 20, 30)):
        config = SelectionConfig('B1-C', 1., tw, fw, clamp)
        ratio, _ = smooth_ratio(np.ones((17, 23)), np.full((17, 23), 2.), config)
        check(f'constant_gain_{tw}_{fw}_{clamp}', np.max(abs(ratio-2.)) < 1e-12)
    raw = np.exp(rng.uniform(-20, 20, (17, 23)))
    ratio, _ = smooth_ratio(np.ones_like(raw), raw, SelectionConfig('B1-0', 1., 9, 9, 5))
    check('smoothed_ratio_stays_bounded', ratio.min() >= .2-1e-12 and ratio.max() <= 5+1e-12)
    constant = np.ones((5, 5)); delta = constant.copy(); delta[2, 2] = np.exp(3.)
    ratio, _ = smooth_ratio(constant, delta, SelectionConfig('B1-0', 1., 3, 1, 30))
    expected = constant.copy(); expected[2, 1:4] = np.e
    check('time_axis_and_log_smoothing', np.max(abs(ratio-expected)) < 1e-12)
    ratio, _ = smooth_ratio(constant, delta, SelectionConfig('B1-0', 1., 1, 3, 30))
    check('frequency_axis_and_log_smoothing', np.max(abs(ratio-expected.T)) < 1e-12)
    reject('test_split_rejected', lambda: render(x, v, s, config, scope='official_test'))
    reject('val_gates_still_closed', lambda: render(x, v, s, config, scope='official_val'))
    reject('route_must_be_explicit', lambda: render(x, v, s, SelectionConfig('route', 1., 1, 1, 30), scope='synthetic'))
    for name, config in [('nan_alpha', SelectionConfig('B1-0', float('nan'), 1, 1, 30)),
                         ('bool_width', SelectionConfig('B1-0', 1., True, 1, 30)),
                         ('off_grid', SelectionConfig('B1-0', 1., 2, 1, 30)),
                         ('bad_clamp', SelectionConfig('B1-0', 1., 1, 1, 31))]:
        reject(name+'_rejected', config.validate)
    result = dict(utc=now(), status='PASS' if all(c['passed'] for c in checks) else 'FAIL',
        total=len(checks), passed=sum(c['passed'] for c in checks), checks=checks,
        real_audio_read=False, trials_started=0, selected_configuration=None,
        original_gates_unchanged=True)
    put(dest/'result.json', result)
    record(ctx, 'v16_b1_selection_transform_controls', [dest/'intent.json', dest/'result.json'],
           status=result['status'], split='synthetic', seed=20261108)
    print(json.dumps({k:v for k,v in result.items() if k != 'checks'}))
    assert result['status'] == 'PASS'


if __name__ == '__main__': main()
