"""Diagnostic features; E9/E10 first, music/human validity remains unproven."""
import argparse
import json
from pathlib import Path
import numpy as np
from scipy.fft import rfft, irfft
try:
    from align import stereo, window_lags, estimate_lag
except ImportError:
    from src.v25.toolkit.align import stereo, window_lags, estimate_lag


def common_support(candidate, reference, valid_frames=None):
    x, y = stereo(candidate), stereo(reference)
    if x.shape[1] != y.shape[1]:
        raise ValueError('Channel mismatch')
    n = min(len(x), len(y))
    if valid_frames is not None:
        if not 0 < valid_frames <= n:
            raise ValueError('Invalid support')
        n = int(valid_frames)
    return x[:n], y[:n], dict(common_frames=n, candidate_trim=len(x)-n,
                              reference_trim=len(y)-n)


def real_cepstrum(wave):
    """Average channel cepstra, avoiding cancellation from a mono downmix."""
    wave = stereo(wave)
    wave = wave-wave.mean(axis=0)
    if np.max(np.abs(wave)) < 1e-10:
        return None
    magnitude = np.abs(rfft(wave*np.hanning(len(wave))[:, None], axis=0))
    floor = np.maximum(magnitude.max(axis=0)*1e-12, 1e-30)
    return irfft(np.log(np.maximum(magnitude, floor)), n=len(wave), axis=0).mean(axis=1)


def comb_features(candidate, reference, sr=44100, window_s=1., hop_s=1.,
                  target_delay_s=2040/44100, valid_frames=None):
    x, y, support = common_support(candidate, reference, valid_frames)
    width, hop = round(sr*window_s), round(sr*hop_s)
    if sr <= 0 or hop <= 0 or width <= 2*int(.060*sr)+2:
        raise ValueError('Window too short for 5–60 ms cepstrum')
    lo, hi = max(1, int(np.ceil(.005*sr))), int(np.floor(.060*sr))
    target = round(target_delay_s*sr)
    tolerance = max(1, round(.001*sr))
    if not lo <= target <= hi:
        raise ValueError('Target outside 5–60 ms')
    records = []
    for start in range(0, len(x)-width+1, hop):
        a, b = real_cepstrum(x[start:start+width]), real_cepstrum(y[start:start+width])
        row = dict(start_s=start/sr, end_s=(start+width)/sr)
        if a is None or b is None:
            row.update(available=False, reason='silence_or_constant')
        else:
            delta = a-b
            peak = lo+int(np.argmax(delta[lo:hi+1]))
            left, right = max(lo, target-tolerance), min(hi, target+tolerance)
            row.update(available=True, peak_delay_samples=peak, peak_delay_ms=peak*1000/sr,
                peak_excess=float(delta[peak]), target_excess=float(delta[left:right+1].max()),
                candidate_peak=float(a[peak]), reference_at_peak=float(b[peak]))
        records.append(row)
    valid = [r for r in records if r['available']]
    summary = {k: float(np.median([r[k] for r in valid])) if valid else None
               for k in ['peak_excess', 'target_excess']}
    return dict(code='E9', definition='candidate_minus_reference_real_cepstrum',
        valid_windows=len(valid), windows=records, summary=summary, support=support,
        settings=dict(sr=sr,window_s=window_s,hop_s=hop_s,quefrency_ms=[5,60],
                      target_delay_s=target_delay_s,target_tolerance_ms=1),
        validation_status='UNVALIDATED_ON_MUSIC_AND_HUMANS')


def drift_features(candidate, reference, sr=44100, window_s=1., hop_s=1.,
                   max_lag_s=.1, valid_frames=None):
    x, y, support = common_support(candidate, reference, valid_frames)
    if sr <= 0 or max_lag_s <= 0:
        raise ValueError('Positive sample rate/lag bound required')
    limit = round(max_lag_s*sr)
    records = window_lags(x, y, sr, window_s, hop_s, limit)
    # Time-warped segments are not an exact fixed-delay pair. Retain raw T3
    # estimates, and taper both boundaries before the reported estimate.
    for row in records:
        start,stop=round(row['start_s']*sr),round(row['end_s']*sr)
        window=np.hanning(stop-start)[:,None]
        row['untapered']={m:row[m] for m in ['xcorr','gcc_phat']}
        for method in ['xcorr','gcc_phat']:
            row[method]=estimate_lag(x[start:stop]*window,y[start:stop]*window,limit,method,sr)
    summary = {}
    for method in ['xcorr', 'gcc_phat']:
        valid = [r for r in records if r[method]['lag_samples'] is not None]
        bound_hits = sum(abs(r[method]['lag_samples']) >= limit for r in valid)
        if len(valid) < 3:
            summary[method] = dict(available=False, valid_windows=len(valid),
                                   reason='fewer_than_three_valid_windows', bound_hits=bound_hits)
            continue
        t = np.array([(r['start_s']+r['end_s'])/2 for r in valid])
        lags = np.array([r[method]['lag_samples'] for r in valid], dtype=float)
        slope, offset = np.polyfit(t, lags, 1)
        summary[method] = dict(available=True, valid_windows=len(valid), bound_hits=bound_hits,
            slope_samples_per_s=float(slope), slope_ms_per_s=float(slope*1000/sr),
            absolute_slope_ms_per_s=float(abs(slope)*1000/sr), offset_samples=float(offset),
            lag_span_samples=float(np.ptp(lags)),
            residual_rms_samples=float(np.sqrt(np.mean((lags-(offset+slope*t))**2))))
    return dict(code='E10', convention='positive=candidate_delayed', windows=records,
        summary=summary,support=support,settings=dict(sr=sr,window_s=window_s,
        hop_s=hop_s,max_lag_s=max_lag_s,lag_taper='hann',untapered_retained=True),
        validation_status='UNVALIDATED_ON_MUSIC_AND_HUMANS')


def main():
    import soundfile as sf
    parser=argparse.ArgumentParser()
    parser.add_argument('candidate');parser.add_argument('reference')
    parser.add_argument('--codes',default='E9,E10')
    parser.add_argument('--candidate-stems');parser.add_argument('--reference-stems')
    parser.add_argument('--valid-frames',type=int);parser.add_argument('--output',required=True)
    args=parser.parse_args();assert Path('/kaggle/input').exists(),'Kaggle-only analysis'
    x,sr=sf.read(args.candidate,always_2d=True);y,rr=sf.read(args.reference,always_2d=True)
    if sr!=rr:raise ValueError('Sample-rate mismatch')
    functions={'E9':comb_features,'E10':drift_features};codes=args.codes.split(',')
    if not codes or set(codes)-{f'E{i}' for i in range(1,11)}:raise ValueError('Expected E1–E10')
    result={c:functions[c](x,y,sr,valid_frames=args.valid_frames) for c in codes if c in functions}
    try:
        from artifact_features import basic_compare,pitch_profile,pitch_compare
    except ImportError:
        from src.v25.toolkit.artifact_features import basic_compare,pitch_profile,pitch_compare
    xx,yy,_=common_support(x,y,args.valid_frames)
    basic=set(codes)&{f'E{i}' for i in range(3,9)}
    if basic:result.update(basic_compare(xx,yy,sr,basic))
    stems=set(codes)&{'E1','E2'}
    if stems:
        if not args.candidate_stems or not args.reference_stems:
            result.update({c:dict(available=False,score=None,reason='required_stems_missing') for c in stems})
        else:
            with np.load(args.candidate_stems,allow_pickle=False) as a,np.load(args.reference_stems,allow_pickle=False) as b:
                if 'E1' in stems:
                    u,v,_=common_support(a['vocals'].T,b['vocals'].T,args.valid_frames)
                    result['E1']=pitch_compare(pitch_profile(u,sr),pitch_profile(v,sr))
                if 'E2' in stems:
                    u,v,_=common_support(a['drums'].T,b['drums'].T,args.valid_frames)
                    result.update(basic_compare(u,v,sr,['E2']))
    Path(args.output).write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':main()
