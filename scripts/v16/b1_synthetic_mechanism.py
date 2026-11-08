"""Probe fixed B1 assumptions with analytical signals, not dataset scores."""
from common import *
import numpy as np
from b1_transfer import transfer, LOCK


def fingerprint(wave):
    return hashlib.sha256(np.asarray(wave,dtype='<f8').tobytes()).hexdigest()


def amplitude(wave, frequency, sr):
    t=np.arange(len(wave))/sr
    return np.abs(2/len(wave)*np.sum(wave*np.exp(-2j*np.pi*frequency*t)))


def main():
    ctx=launch('b1-synthetic-mechanism',__file__,parameters=dict(
        scope='analytical_synthetic_only',sample_rate=44100,frames=65536,
        stft_bin_indices=[20,320],amplitudes=[.12,.08],
        variants=['B1-0','B1-C'],discarded_diagnostic_edge_frames=2048,
        real_audio_read=False,real_method_scored=False,constants_changed=False))
    dest=OUT/'b1-synthetic-mechanism';dest.mkdir()
    n=65536;sr=44100;t=np.arange(n)/sr
    f0,f1=np.array([20,320])*sr/2048
    def tone(a,b,phase0=0.,phase1=0.):
        left=a*np.sin(2*np.pi*f0*t+phase0)+b*np.sin(2*np.pi*f1*t+phase1)
        right=.8*a*np.sin(2*np.pi*f0*t+phase0+.1)+1.2*b*np.sin(2*np.pi*f1*t+phase1-.2)
        return np.stack([left,right],1)
    x=tone(.12,.08)
    cases=[dict(name='shared_scalar_codec_no_edit',x=x,v=.6*x,s=.6*x,target=x),
           dict(name='missing_codec_band_no_edit',x=x,v=tone(.12,0),s=tone(.12,0),target=x),
           dict(name='shared_frequency_codec_magnitude_and_phase_edit',x=x,
                v=tone(.12*.6,.08*.25),s=tone(.12*.6*1.5,.08*.25*.8,.4,-.6),
                target=tone(.12*1.5,.08*.8,.4,-.6))]
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],implementation=artifact('scripts/v16/b1_transfer.py'),
        input_sha256=[dict(case=c['name'],**{k:fingerprint(c[k]) for k in ['x','v','s','target']}) for c in cases],
        interpretation='Synthetic mechanism diagnostic; neither a test-set result nor a validation selection; interior crop is diagnostic only.'))
    records=[]
    for case in cases:
        stop()
        for variant in ['B1-0','B1-C']:
            y,diagnostics=transfer(case['x'],case['v'],case['s'],variant)
            middle=slice(2048,-2048);yy=y[middle];target=case['target'][middle];xx=case['x'][middle]
            relative=float(np.linalg.norm(yy-target)/np.linalg.norm(target))
            record_row=dict(case=case['name'],variant=variant,
                full_output_sha256=fingerprint(y),relative_interior_rms_error=relative,
                interior_max_abs_error=float(np.max(abs(yy-target))),
                low_band_gain_vs_input=[float(amplitude(yy[:,c],f0,sr)/amplitude(xx[:,c],f0,sr)) for c in range(2)],
                high_band_gain_vs_input=[float(amplitude(yy[:,c],f1,sr)/amplitude(xx[:,c],f1,sr)) for c in range(2)],
                transfer_diagnostics=diagnostics)
            records.append(record_row)
    identity=[r for r in records if r['case']=='shared_scalar_codec_no_edit']
    edit=[r for r in records if r['case']=='shared_frequency_codec_magnitude_and_phase_edit']
    checks=dict(scalar_codec_identity=all(r['interior_max_abs_error']<1e-9 for r in identity),
        constructed_complex_edit_recovered=next(r for r in edit if r['variant']=='B1-C')['relative_interior_rms_error']<1e-8,
        finite_outputs=all(np.isfinite(r['relative_interior_rms_error']) for r in records))
    result=dict(utc=now(),status='DIAGNOSTIC_COMPLETE' if all(checks.values()) else 'CONTROL_FAIL',
        cases=3,outputs=6,checks=checks,records=records,
        parameters_unchanged=True,real_audio_read=False,real_method_scores=False,
        limitations=['Exact stationary two-tone construction is not a realistic VAE or population result.',
                     'No-edit identity can fail in near-zero V bins under the registered floor/clamp.',
                     'No alternative epsilon, clamp, smoothing, delay or routing is selected.'])
    put(dest/'result.json',result)
    record(ctx,'v16_b1_synthetic_mechanism',[dest/'intent.json',dest/'result.json'],status=result['status'],split='synthetic')
    print(json.dumps(dict(status=result['status'],checks=checks,rows=[{k:r[k] for k in ['case','variant','relative_interior_rms_error','high_band_gain_vs_input']} for r in records])))
    assert all(checks.values())


if __name__=='__main__':main()
