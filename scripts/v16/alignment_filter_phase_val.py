"""Check phase-only references for the eight noninvertible validation filters.

No inverse waveform, baseline score, B1 output or alignment is computed.
"""
from common import *
import ast
import numpy as np
import soundfile as sf
from scipy.signal import cheby2, butter, sosfilt, lfilter, tf2sos, sosfreqz, csd, welch
from threadpoolctl import threadpool_limits


def sections_for(kind,parameters,source):
    names={'lower_vocals3','increase_muddiness','remove_clarity','lowpass_filter','butter_lowpass'}
    nodes=[n for n in ast.parse(source.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in names]
    captured=[]
    def capture_sos(sections,wave):
        captured.append(np.asarray(sections,dtype=np.float64));return sosfilt(sections,wave)
    def capture_ba(b,a,wave):
        captured.append(tf2sos(b,a));return lfilter(b,a,wave)
    env=dict(np=np,cheby2=cheby2,butter=butter,sosfilt=capture_sos,lfilter=capture_ba)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),'pinned-noninvertible-EQ-AST','exec'),env)
    dummy=np.zeros((2,8192))
    if kind=='vocal':env['lower_vocals3'](dummy,44100,parameters[0])
    elif kind=='mud':env['increase_muddiness'](dummy,44100,parameters[0])
    elif kind=='clarity':env['remove_clarity'](dummy,parameters[0],44100)
    else:raise ValueError('Only the three previously unexamined filter families')
    assert len(captured)==1
    return captured[0]


def main():
    ctx=launch('alignment-filter-phase-val',__file__,parameters=dict(scope='official_val_diagnostic',
        eligibility=['clarity','mud','vocal'],segment_seconds=[1,9],nperseg=4096,noverlap=2048,
        frequency_range_hz=[50,16000],coherence_min=.8,power_floor_db=-60,
        transfer_magnitude_floor_relative=1e-8,clean_used=False,alignment_applied=False,
        new_methods_scored=False,gate_changed=False))
    guard=mutex('alignment-filter-phase-val');limits=threadpool_limits(limits=2)
    dest=OUT/'alignment-filter-phase-val';dest.mkdir()
    exact=OUT/'local-only/degradation-source-exact/deg_functions.py'
    audit=read(OUT/'operator-source-audit/result.json')
    pin=next(r['exact'] for r in audit['sources'] if r['filename']=='deg_functions.py')
    assert artifact(exact)==pin
    meta=OUT/'val64-parameters-headerfix/result.json'
    root=OUT/'local-only/kaggle-val64-collected-v2/val64'
    audio={r['sample_id']:r for r in read(root/'result.json')['rows']}
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],source=pin,
        metadata=artifact(meta),audio=artifact(root/'result.json'),
        hypothesis='Previously unexamined noninvertible filters have known forward phase. Compare its inverse phase with V/S only where defined; no unstable inverse is applied.'))
    records=[];controls=[]
    for p in read(meta)['records']:
        stop();assert sha(p['path'])==p['sha256']
        row=read(p['path']);m=row['meta'];assert row['official_split']==m['split']=='val'
        if len(m['degradations_specifics'])!=1 or m['degradations_specifics'][0] not in ctx['parameters']['eligibility']:continue
        sid=row['sample_id'];kind,parameters=m['degradation_tracking']['EQ']
        sections=sections_for(kind,parameters,exact)
        stable=all(np.max(abs(np.roots(s[3:])))<1 for s in sections)
        assert stable
        # Capture defines the forward filter only. Zeros on the unit circle
        # prevent a stable exact inverse, but not a phase reference away from them.
        zero_radii=[float(abs(z)) for s in sections for z in np.roots(s[:3])]
        impulse=np.zeros(131072);impulse[0]=1.
        response=sosfilt(sections,impulse)
        freq=np.fft.rfftfreq(len(response),1/44100)
        _,analytic=sosfreqz(sections,worN=freq,fs=44100)
        response_error=float(np.max(abs(np.fft.rfft(response)-analytic)))
        controls.append(dict(sample_id=sid,stable_forward=stable,
            impulse_vs_analytic_max_abs=response_error,pass_check=response_error<1e-8))
        assert response_error<1e-8
        waves={}
        for branch in ['vae','sonicmaster']:
            path=root/'audio'/f'{sid}_{branch}.wav'
            assert sha(path)==audio[sid]['hashes'][branch],'H9 hash mismatch'
            w,sr=sf.read(path,always_2d=True,dtype='float64');assert sr==44100
            waves[branch]=w[44100:9*44100]
        original=read(OUT/'alignment-val-diagnostic'/f'{sid}.json')
        channels=[]
        for channel in range(2):
            a,b=waves['vae'][:,channel],waves['sonicmaster'][:,channel]
            kw=dict(fs=44100,nperseg=4096,noverlap=2048)
            f,cross=csd(a,b,**kw);_,pa=welch(a,**kw);_,pb=welch(b,**kw)
            _,h=sosfreqz(sections,worN=f,fs=44100)
            coh=np.clip(abs(cross)**2/np.maximum(pa*pb,1e-40),0,1)
            spectral=(f>=50)&(f<=16000)&(coh>=.8)&(pa>=pa.max()*1e-6)&(pb>=pb.max()*1e-6)
            use=spectral&(abs(h)>abs(h).max()*1e-8)
            if not np.any(use):
                channels.append(dict(channel=channel,status='NO_DEFINED_COHERENT_BINS',eligible_bins=0));continue
            weights=abs(cross)[use];weights/=weights.sum()
            raw=float(np.sum(weights*abs(np.angle(cross[use]))))
            residual=float(np.sum(weights*abs(np.angle(np.exp(1j*(np.angle(cross[use])+np.angle(h[use])))))))
            channels.append(dict(channel=channel,eligible_bins=int(use.sum()),
                excluded_undefined_transfer_bins=int(np.sum(spectral&~use)),raw_phase_mae_rad=raw,
                inverse_phase_residual_mae_rad=residual,inverse_phase_reduces_error=residual<raw,
                original_xcorr_lag=original['checks']['vae_sonicmaster'][['left','right'][channel]]['lag_samples']))
        records.append(dict(sample_id=sid,source_id=row['source_id'],specifics=kind,parameters=parameters,
            sections=sections.tolist(),zero_radii=zero_radii,original_flagged=original['flagged'],channels=channels))
    assert len(records)==8 and len({r['source_id'] for r in records})==8
    groups=[]
    for flag in [False,True]:
        channels=[c for r in records if r['original_flagged']==flag for c in r['channels'] if c['eligible_bins']]
        groups.append(dict(flagged=flag,samples=sum(r['original_flagged']==flag for r in records),channels=len(channels),
            inverse_phase_reduces_error=sum(c['inverse_phase_reduces_error'] for c in channels),
            median_raw_phase_mae_rad=float(np.median([c['raw_phase_mae_rad'] for c in channels])) if channels else None,
            median_inverse_residual_mae_rad=float(np.median([c['inverse_phase_residual_mae_rad'] for c in channels])) if channels else None))
    put(dest/'records.json',records);put(dest/'operator-controls.json',controls)
    result=dict(utc=now(),status='DIAGNOSTIC_COMPLETE',samples=len(records),sources=8,groups=groups,
        forward_operator_controls=sum(c['pass_check'] for c in controls),clean_used=False,
        inverse_waveform_computed=False,alignment_applied=False,new_methods_scored=False,gate_changed=False,
        limitation='Known phase is not an estimate of physical delay. Nulls make an exact inverse unstable; reduced phase residual does not demonstrate full time alignment or waive the raw-lag gate.')
    put(dest/'result.json',result)
    record(ctx,'v16_alignment_filter_phase_val',[dest/'intent.json',dest/'records.json',dest/'operator-controls.json',dest/'result.json'],status=result['status'],split='official_val')
    print(json.dumps(result))


if __name__=='__main__':main()
