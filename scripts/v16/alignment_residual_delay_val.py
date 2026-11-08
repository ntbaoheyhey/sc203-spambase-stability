"""Fit a delay-only residual after the known filter phase, on official val.

This is a descriptive model check, never an audio correction or gate change.
Known synthetic delays must be recovered before any real pair is examined.
"""
from common import *
import traceback
import numpy as np
import soundfile as sf
from scipy.signal import csd, welch, sosfreqz, sosfilt
from threadpoolctl import threadpool_limits

SR = 44100
DELAYS = np.arange(-64., 64.+.125, .125)
FREQUENCIES = np.fft.rfftfreq(4096,1/SR)
PHASE = 2*np.pi*np.outer(DELAYS,FREQUENCIES)/SR
COS, SIN = np.cos(PHASE), np.sin(PHASE)


def spectrum(a, b, sections):
    kw = dict(fs=SR, window='hann', nperseg=4096, noverlap=2048)
    f, cross = csd(a,b,**kw)
    _, pa = welch(a,**kw)
    _, pb = welch(b,**kw)
    assert np.array_equal(f,FREQUENCIES)
    _, h = sosfreqz(sections,worN=f,fs=SR)
    coherence = np.clip(abs(cross)**2/np.maximum(pa*pb,1e-40),0,1)
    use = (f>=50)&(f<=16000)&(coherence>=.8)&(pa>=pa.max()*1e-6)&(pb>=pb.max()*1e-6)&(abs(h)>abs(h).max()*1e-8)
    weights = np.where(use,abs(cross),0.)
    if weights.sum() == 0:
        return None
    weights /= weights.sum()
    return dict(weights=weights,raw=np.angle(cross),residual=np.angle(cross*h),bins=int(use.sum()),
        coherent_power_fraction=float(abs(cross)[use].sum()/max(abs(cross).sum(),1e-40)))


def fit(records, phase_key):
    if not records or any(r is None for r in records):
        return dict(status='NO_COHERENT_BINS')
    # Equal contribution from each available channel. Cosine loss avoids phase
    # unwrapping across spectral gaps; no polarity or free intercept is fitted.
    vc = np.mean([r['weights']*np.cos(r[phase_key]) for r in records],axis=0)
    vs = np.mean([r['weights']*np.sin(r[phase_key]) for r in records],axis=0)
    losses = 1-(COS@vc-SIN@vs)
    best = int(np.argmin(losses))
    delay = float(DELAYS[best])
    mae = float(np.mean([np.sum(r['weights']*abs(np.angle(np.exp(1j*(r[phase_key]+2*np.pi*FREQUENCIES*delay/SR))))) for r in records]))
    return dict(status='FITTED',delay_samples=delay,search_edge=best in (0,len(DELAYS)-1),
        cosine_loss_at_zero=float(losses[len(DELAYS)//2]),cosine_loss_at_fit=float(losses[best]),
        phase_mae_at_fit_rad=mae)


def shifted(wave, delay):
    if delay == 0:
        return wave.copy()
    y = np.zeros_like(wave)
    if delay>0:
        y[delay:] = wave[:-delay]
    else:
        y[:delay] = wave[-delay:]
    return y


def main():
    ctx = launch('alignment-residual-delay-val',__file__,parameters=dict(
        scope='official_val_diagnostic',seed=20261108,threads=2,
        eligibility='All29 previously verified known-filter operators',
        segments_seconds=[[1,9],[10,18],[20,28]],nperseg=4096,noverlap=2048,
        frequency_range_hz=[50,16000],coherence_min=.8,power_floor_db=-60,
        transfer_floor_relative=1e-8,delay_grid_samples=[-64,64,.125],
        objective='Mean channel-normalized circular cosine error; no free phase intercept',
        synthetic_delays=[-8,0,8],synthetic_max_error_samples=.25,
        clean_dataset_audio_read=False,audio_shift_applied=False,new_method_scores=0,gate_changed=False))
    guard = mutex('alignment-residual-delay-val')
    limits = threadpool_limits(limits=2)
    dest = OUT/'alignment-residual-delay-val'
    dest.mkdir()
    op_path = OUT/'operator-provenance-val/records.json'
    extra_path = OUT/'alignment-filter-phase-val/records.json'
    root = OUT/'local-only/kaggle-val64-collected-v2/val64'
    sources = [(op_path,'v16_operator_provenance_val'),(extra_path,'v16_alignment_filter_phase_val')]
    registry = [json.loads(line) for line in REGISTRY.read_text().splitlines()]
    for path, run_id in sources:
        pin = next(p for r in registry if r['run_id']==run_id for p in r['artifacts'] if p['path']==str(path))
        assert artifact(path)==pin
    ops = [r for r in read(op_path) if r['status']=='OPERATOR_CHECKED']
    ops += read(extra_path)
    assert len(ops)==29 and len({r['sample_id'] for r in ops})==29
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],
        inputs=[artifact(op_path),artifact(extra_path),artifact(root/'result.json')],
        hypothesis='If residual phase behaves as a shared physical delay after intended EQ phase, fitted delay should be consistent across L/R and three fixed windows. A fit alone is not physical-delay proof.'))
    controls, records = [], []
    result = {}
    try:
        rng = np.random.default_rng(20261108)
        noise = rng.normal(0,.1,10*SR)
        clean = noise+.1*np.sin(2*np.pi*700*np.arange(len(noise))/SR)
        for row in ops:
            stop()
            sections = np.asarray(row['sections'])
            degraded = sosfilt(sections,clean)
            for delay in [-8,0,8]:
                restored = shifted(clean,delay)
                rec = spectrum(degraded[SR:9*SR],restored[SR:9*SR],sections)
                fitted = fit([rec],'residual')
                error = abs(fitted['delay_samples']-delay) if fitted['status']=='FITTED' else None
                controls.append(dict(sample_id=row['sample_id'],known_delay=delay,fit=fitted,
                    absolute_error_samples=error,passed=error is not None and error<=.25 and not fitted['search_edge']))
        put(dest/'synthetic-controls.json',controls)
        if not all(c['passed'] for c in controls):
            raise RuntimeError('Known-delay controls failed; real-audio diagnostic not started')
        audio = {r['sample_id']:r for r in read(root/'result.json')['rows']}
        for row in ops:
            stop()
            sid = row['sample_id']
            assert audio[sid]['official_split']=='val'
            waves, pins = {}, []
            for branch in ('vae','sonicmaster'):
                path = root/'audio'/f'{sid}_{branch}.wav'
                assert sha(path)==audio[sid]['hashes'][branch], 'H9 hash mismatch'
                wave,sr = sf.read(path,dtype='float64',always_2d=True)
                assert sr==SR and wave.shape[1]==2 and len(wave)>=28*SR
                waves[branch]=wave
                pins.append(artifact(path))
            windows = []
            sections = np.asarray(row['sections'])
            for start,end in ctx['parameters']['segments_seconds']:
                specs = [spectrum(waves['vae'][start*SR:end*SR,c],waves['sonicmaster'][start*SR:end*SR,c],sections) for c in range(2)]
                windows.append(dict(seconds=[start,end],raw_shared=fit(specs,'raw'),
                    inverse_phase_shared=fit(specs,'residual'),channels=[dict(channel=c,
                        bins=0 if rec is None else rec['bins'],
                        coherent_power_fraction=0 if rec is None else rec['coherent_power_fraction'],
                        raw=fit([rec],'raw'),inverse_phase=fit([rec],'residual')) for c,rec in enumerate(specs)]))
            original = read(OUT/'alignment-val-diagnostic'/f'{sid}.json')
            records.append(dict(sample_id=sid,source_id=row['source_id'],specifics=row['specifics'],
                original_flagged=original['flagged'],audio=pins,windows=windows))
        put(dest/'records.json',records)
        groups=[]
        for flag in (False,True):
            group=[r for r in records if r['original_flagged']==flag]
            for phase in ('raw','inverse_phase'):
                windows=[w for r in group for w in r['windows'] if w[phase+'_shared']['status']=='FITTED']
                per_source_spans=[]
                for r in group:
                    delays=[w[phase+'_shared']['delay_samples'] for w in r['windows'] if w[phase+'_shared']['status']=='FITTED']
                    if len(delays)==3:
                        per_source_spans.append(max(delays)-min(delays))
                groups.append(dict(flagged=flag,phase_reference=phase,sources=len(group),fitted_windows=len(windows),
                    median_abs_shared_delay_samples=float(np.median([abs(w[phase+'_shared']['delay_samples']) for w in windows])) if windows else None,
                    windows_abs_delay_over_one=sum(abs(w[phase+'_shared']['delay_samples'])>1 for w in windows),
                    search_edge_windows=sum(w[phase+'_shared']['search_edge'] for w in windows),
                    source_window_span_median_samples=float(np.median(per_source_spans)) if per_source_spans else None,
                    source_window_span_over_one=sum(s>1 for s in per_source_spans),
                    source_window_span_available=len(per_source_spans)))
        result=dict(status='DIAGNOSTIC_COMPLETE',samples=len(records),sources=len(records),groups=groups,
            synthetic_controls=len(controls),synthetic_controls_passed=sum(c['passed'] for c in controls),
            max_synthetic_delay_error_samples=max(c['absolute_error_samples'] for c in controls),
            clean_dataset_audio_read=False,audio_shift_applied=False,new_method_scores=0,gate_changed=False,
            limitation='An inverse-EQ phase is a reference, not the exact SonicMaster operator. A best-fit slope may absorb phase/edit mismatch; no corrected alignment or physical-delay claim follows.')
    except BaseException as exc:
        result=dict(status='FAIL',synthetic_controls=len(controls),synthetic_controls_passed=sum(c['passed'] for c in controls),
            real_pairs_completed=len(records),error_type=type(exc).__name__,message=redact(str(exc)),
            traceback=redact(traceback.format_exc()),gate_changed=False,new_method_scores=0)
    finally:
        result.update(utc=now())
        put(dest/'result.json',result)
        record(ctx,'v16_alignment_residual_delay_val',[p for p in sorted(dest.iterdir()) if p.is_file()],
            status=result['status'],split='official_val_diagnostic',seed=20261108)
    print(json.dumps({k:v for k,v in result.items() if k!='traceback'}),flush=True)


if __name__=='__main__':
    main()
