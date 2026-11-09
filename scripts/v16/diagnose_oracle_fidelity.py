"""Post-result, validation-only energy and spectral decomposition; no correction."""
from common import *
import traceback


def main():
    stop()
    dest = OUT / 'oracle-fidelity-diagnostic'; dest.mkdir()
    ctx = launch('oracle-fidelity-diagnostic', __file__, parameters=dict(
        scope='official_val_post_result_diagnostic', samples=21, threads=2,
        low_reference_db=-60, new_model_calls=0, new_gpu_hours=0,
        audio_modified=False, fitted_gain=False, test_audio_read=False))
    plan_path = OUT / 'c-partial-oracle-plan/plan.json'
    plan = read(plan_path)
    pilot = OUT / 'c-partial-oracle-runtime-repair'
    assert read(pilot / 'result.json')['status'] == 'COMPLETE_PARTIAL_ORACLE'
    pins = [artifact(p) for p in (plan_path, pilot / 'result.json', __file__,
        'src/sonic_panel/metrics.py', 'scripts/v16/upstream_runtime.py',
        'vendor/sonicmaster/evaluation/extract_kl_ssim_mass.py')]
    put(dest / 'intent.json', dict(utc=now(), sources=pins, parameters=ctx['parameters'],
        predeclared_outputs=['direct RMSE/SNR/RMS level difference and DC error',
            'unchanged MR-STFT convergence and log components',
            'log-error fraction in reference bins below -60 dB relative to each channel maximum',
            'synthetic scalar-gain invariance using unchanged upstream mel evaluator'],
        interpretation='Diagnostic after observing oracle results; no confirmatory method claim'))
    rows = []; result = None
    try:
        import torch
        import numpy as np
        import soundfile as sf
        import librosa
        from threadpoolctl import threadpool_limits
        from upstream_runtime import MEL, logmel
        from lossless_float_archive import decode_verified
        limits = threadpool_limits(limits=2); torch.set_num_threads(2)
        rng = np.random.default_rng(20261109)
        t = np.arange(44100) / 44100
        signal = 0.05 * rng.normal(size=(44100, 2))
        signal += (0.1 * np.sin(2*np.pi*440*t))[:, None]
        baseline = logmel(signal)
        controls = []
        for gain in (0.25, 0.5, 1.0, 2.0):
            spectrum = logmel(signal * gain)
            ssim = float(MEL['compute_ssim'](spectrum, baseline))
            kl = float(MEL['compute_kl'](spectrum, baseline))
            controls.append(dict(gain=gain, ssim=ssim, kl=kl,
                level_difference_db=float(20*np.log10(gain)),
                pass_invariance=abs(ssim-1) < 1e-5 and abs(kl) < 1e-6))
        put(dest / 'synthetic-controls.json', controls)
        assert all(c['pass_invariance'] for c in controls)
        for entry in plan['rows']:
            stop(); sid = entry['row']['sample_id']
            assert entry['row']['official_split'] == 'val'
            refpath = Path(entry['paths']['C'])
            assert sha(refpath) == entry['pins']['C']
            target, sr = sf.read(refpath, dtype='float64', always_2d=True)
            target = target[:plan['support_frames']]
            renderpath = pilot / 'renders' / (sid + '-O.json'); render = read(renderpath)
            assert artifact(render['audio']['path']) == render['audio']
            assert artifact(render['float_receipt']['path']) == render['float_receipt']
            floats = read(render['float_receipt']['path'])
            raw = decode_verified(floats['archive']['path'], floats)
            oracle, osr = sf.read(render['audio']['path'], dtype='float64', always_2d=True)
            assert sr == osr == 44100 and oracle.shape == raw.shape == target.shape
            energy = float(np.mean(target**2)); assert energy > 0
            error = oracle-target
            mse = float(np.mean(error**2)); assert mse > 0
            record_row = dict(sample_id=sid, source_id=entry['row']['source_id'],
                label=entry['row']['attributes'][0], missing_normalization=entry['missing_normalization_branch'],
                reference=artifact(refpath), render=artifact(renderpath),
                rmse=float(np.sqrt(mse)), snr_db=float(10*np.log10(energy/mse)),
                rms_level_difference_db=float(10*np.log10(np.mean(oracle**2)/energy)),
                dc_error_by_channel=error.mean(axis=0).tolist(),
                maximum_absolute_waveform_error=float(np.abs(error).max()),
                export_rmse=float(np.sqrt(np.mean((oracle-raw)**2))),
                raw_rmse=float(np.sqrt(np.mean((raw-target)**2))))
            conv = []; logs = []; low_contribution = []; low_fraction = []
            for size in (512, 1024, 2048):
                a = np.abs(librosa.stft(oracle.T, n_fft=size, hop_length=size//4,
                    window='hann', center=True, pad_mode='reflect'))
                b = np.abs(librosa.stft(target.T, n_fft=size, hop_length=size//4,
                    window='hann', center=True, pad_mode='reflect'))
                for ch in range(2):
                    aa, bb = np.maximum(a[ch],1e-7), np.maximum(b[ch],1e-7)
                    diff = np.abs(np.log(aa)-np.log(bb))
                    low = b[ch] < b[ch].max()*10**(-60/20)
                    conv.append(float(np.linalg.norm(aa-bb)/np.linalg.norm(bb)))
                    logs.append(float(np.mean(diff)))
                    low_contribution.append(float(np.mean(np.where(low,diff,0))))
                    low_fraction.append(float(np.mean(low)))
            cm, lm = float(np.mean(conv)), float(np.mean(logs))
            old_score = read(pilot / 'scores' / (sid + '-O.json'))['scores']
            recovered = (cm+lm)/2
            if abs(recovered-old_score['mr_stft']) > 1e-10:
                raise RuntimeError('Spectral decomposition differs from unchanged pilot metric')
            record_row.update(convergence_component=cm, log_component=lm,
                recovered_mr_stft=recovered, reference_low_bin_fraction=float(np.mean(low_fraction)),
                log_error_share_in_low_bins=float(np.mean(low_contribution)/lm),
                original_ssim=old_score['ssim'], original_lsd=old_score['lsd'],
                original_score=artifact(pilot / 'scores' / (sid + '-O.json')))
            put(dest / 'samples' / (sid + '.json'), record_row); rows.append(record_row)
            print(json.dumps(dict(completed=len(rows),total=21)),flush=True)
        assert len(rows) == 21
        groups = dict(All=rows)
        groups.update({label:[r for r in rows if r['label']==label] for label in sorted({r['label'] for r in rows})})
        groups.update({f'normalization_{value}':[r for r in rows if r['missing_normalization']==value] for value in (False,True)})
        metrics = ('rmse','snr_db','rms_level_difference_db','export_rmse','raw_rmse',
            'convergence_component','log_component','recovered_mr_stft',
            'reference_low_bin_fraction','log_error_share_in_low_bins')
        aggregates = {name:dict(sources=len(items),
            means={k:float(np.mean([r[k] for r in items])) for k in metrics},
            ranges={k:[min(r[k] for r in items),max(r[k] for r in items)] for k in metrics})
            for name,items in groups.items()}
        put(dest / 'summary.json', dict(groups=aggregates, samples=rows,
            controls=artifact(dest / 'synthetic-controls.json'), audio_corrected=False,
            no_gain_fit=True, new_learned_metric_calls=0, new_official_test_scores=0))
        assert all(artifact(p['path']) == p for p in pins)
        result = dict(status='COMPLETE_DIAGNOSTIC', samples=21, groups=len(groups),
            synthetic_controls=4, original_mr_stft_decompositions_matched=21,
            summary=artifact(dest / 'summary.json'), new_gpu_hours=0)
    except BaseException as exc:
        result = dict(status='FAIL', error=redact(str(exc)), traceback=redact(traceback.format_exc()),
            completed=len(rows), new_gpu_hours=0, automatic_retry=False)
        raise
    finally:
        put(dest / 'result.json', dict(utc=now(), **result))
        record(ctx,'v16_oracle_fidelity_diagnostic',[dest/'intent.json',dest/'result.json'],
            status=result['status'],split='official_val',seed=20261109)
    print(json.dumps(result))


if __name__ == '__main__': main()
