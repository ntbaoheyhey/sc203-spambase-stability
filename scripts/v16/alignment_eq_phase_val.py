"""Compare observed V/S phase with the known inverse-EQ phase on official val.

No alignment is applied, no clean waveform is read, and no new branch is scored.
"""
from common import *
import numpy as np
import soundfile as sf
from scipy.signal import csd, welch, sosfreqz
from threadpoolctl import threadpool_limits


def main():
    ctx=launch('alignment-eq-phase-val',__file__,parameters=dict(
        segment_seconds=[1,9],nperseg=4096,noverlap=2048,
        frequency_range_hz=[50,16000],coherence_min=.8,power_floor_db=-60,
        clean_used=False,alignment_adopted=False,gate_changed=False,new_methods_scored=False))
    guard=mutex('alignment-eq-phase-val');limits=threadpool_limits(limits=2)
    root=OUT/'local-only/kaggle-val64-collected-v2/val64'
    audio_rows={r['sample_id']:r for r in read(root/'result.json')['rows']}
    source=OUT/'operator-provenance-val/records.json';ops=read(source)
    dest=OUT/'alignment-eq-phase-val';dest.mkdir()
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],
        operators=artifact(source),audio=artifact(root/'result.json'),
        eligibility='All21 fixed stable-EQ validation operators; no metric-based subset'))
    records=[]
    for row in ops:
        if row['status']!='OPERATOR_CHECKED':continue
        stop();sid=row['sample_id'];waves={}
        for b in ['vae','sonicmaster']:
            p=root/'audio'/f'{sid}_{b}.wav'
            assert sha(p)==audio_rows[sid]['hashes'][b], 'H9 hash mismatch'
            w,sr=sf.read(p,always_2d=True,dtype='float64');assert sr==44100
            waves[b]=w[44100:9*44100]
        original=read(OUT/'alignment-val-diagnostic'/f'{sid}.json')
        channels=[]
        for c in range(2):
            a,b=waves['vae'][:,c],waves['sonicmaster'][:,c]
            args=dict(fs=44100,nperseg=4096,noverlap=2048)
            f,cross=csd(a,b,**args);_,pa=welch(a,**args);_,pb=welch(b,**args)
            coh=np.clip(abs(cross)**2/np.maximum(pa*pb,1e-40),0,1)
            use=(f>=50)&(f<=16000)&(coh>=.8)&(pa>=pa.max()*1e-6)&(pb>=pb.max()*1e-6)
            _,h=sosfreqz(np.asarray(row['sections']),worN=f,fs=44100)
            phase=np.angle(cross); inverse_phase=-np.angle(h)
            weights=abs(cross)[use]
            if weights.sum()==0:
                channels.append(dict(channel=c,eligible_bins=0,status='NO_COHERENT_BINS'));continue
            weights=weights/weights.sum()
            raw=float(np.sum(weights*abs(phase[use])))
            residual=float(np.sum(weights*abs(np.angle(np.exp(1j*(phase[use]-inverse_phase[use]))))))
            channels.append(dict(channel=c,eligible_bins=int(use.sum()),
                raw_phase_mae_rad=raw,known_inverse_eq_residual_mae_rad=residual,
                residual_minus_raw_rad=residual-raw,
                inverse_phase_reduces_error=residual<raw,
                original_xcorr_lag=original['checks']['vae_sonicmaster'][['left','right'][c]]['lag_samples']))
        rec=dict(sample_id=sid,source_id=row['source_id'],specifics=row['specifics'],
            original_flagged=original['flagged'],channels=channels)
        records.append(rec)
    put(dest/'records.json',records)
    summary=[]
    for flagged in [False,True]:
        ch=[c for r in records if r['original_flagged']==flagged for c in r['channels'] if c['eligible_bins']]
        summary.append(dict(flagged=flagged,channels=len(ch),
            inverse_phase_reduces_error=sum(c['inverse_phase_reduces_error'] for c in ch),
            median_raw_phase_mae_rad=float(np.median([c['raw_phase_mae_rad'] for c in ch])) if ch else None,
            median_inverse_residual_mae_rad=float(np.median([c['known_inverse_eq_residual_mae_rad'] for c in ch])) if ch else None))
    result=dict(utc=now(),status='DIAGNOSTIC_COMPLETE',samples=len(records),groups=summary,
        clean_used=False,alignment_adopted=False,gate_changed=False,new_methods_scored=False,
        limitation='An expected inverse-EQ phase is a mechanistic reference, not proof SonicMaster applies that exact operator. This diagnostic cannot waive the raw-lag gate.')
    put(dest/'result.json',result)
    record(ctx,'v16_alignment_eq_phase_val',[dest/'intent.json',dest/'records.json',dest/'result.json'],status=result['status'],split='official_val')
    print(json.dumps(result),flush=True)


if __name__=='__main__':main()
