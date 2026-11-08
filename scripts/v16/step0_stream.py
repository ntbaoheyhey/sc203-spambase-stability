"""Stream integrity, baseline parity and alignment checks, never B1 scoring."""
from common import *
import csv
import numpy as np
import soundfile as sf
from scipy.signal import correlate, correlation_lags
from threadpoolctl import threadpool_limits
from upstream_runtime import scalar, logmel, MEL


def lag(a,b,limit=2048):
    # Positive lag means b is delayed against a. No clean reference used.
    a=a.astype(np.float64);b=b.astype(np.float64)
    a=a-a.mean();b=b-b.mean()
    cc=correlate(b,a,mode='full',method='fft')
    center=len(a)-1
    cut=cc[center-limit:center+limit+1]
    k=int(np.argmax(cut));delta=k-limit
    den=float(np.linalg.norm(a)*np.linalg.norm(b))
    return dict(lag_samples=delta,normalized_correlation=float(cut[k]/max(den,1e-30)),
                silent=den<1e-20,search_edge=abs(delta)==limit)


def main():
    ctx=launch('step0-stream','scripts/v16/step0_stream.py',parameters={
        'common_frames':1320960,'lag_limit_samples':2048,'lag_channels':['mono','left','right'],
        'parity_relative_tolerance':1e-6,'new_methods_scored':False})
    guard=mutex('step0-stream');limits=threadpool_limits(limits=2)
    dest=OUT/'step0';dest.mkdir()
    light=OUT/'local-only/run1400_handoff_light'
    manifest=list(csv.DictReader((light/'manifest1400.csv').open()))
    inventory=list(csv.DictReader((light/'sonicmaster_wav/audio_inventory.csv').open(encoding='utf-8-sig')))
    pins={(r['sample_id'],r['branch']):r for r in inventory}
    scores={(r['sample_id'],r['branch'],r['metric']):float(r['value'])
            for r in csv.DictReader((light/'raw_metrics/evaluation/per_sample.csv').open(encoding='utf-8-sig'))}
    parity_ids=sorted([r['sample_id'] for r in manifest],key=lambda s:hashlib.sha256((s+'v16-parity').encode()).hexdigest())[:50]
    put(dest/'intent.json',{'utc':now(),'manifest':artifact(light/'manifest1400.csv'),
        'parity_ids':parity_ids,'lag':'full common-support cross correlation mono and each channel; no alignment yet',
        'new_methods_scored':False,'source_hashes':[artifact('scripts/v16/upstream_runtime.py'),
        artifact('vendor/sonicmaster/evaluation/evaluate_control_multiple_degs_mass.py'),
        artifact('vendor/sonicmaster/evaluation/extract_kl_ssim_mass.py')]})
    done={};parity=[];waiting=list(manifest)
    while waiting:
        stop();progress=False
        for row in list(waiting):
            stop();sid=row['sample_id'];k=int(row['execution_shard'])+1
            paths={b:OUT/f'local-only/run1400-wavs-sdkfix/k{k}/audio/{sid}_{b}.wav'
                   for b in ['input','vae','sonicmaster','clean']}
            if not all(p.exists() for p in paths.values()):continue
            waves={};metadata={}
            for branch,path in paths.items():
                assert sha(path)==pins[(sid,branch)]['sha256'],'H9 hash mismatch; stop this path'
                wave,sr=sf.read(path,always_2d=True,dtype='float64')
                assert sr==44100 and wave.shape==(int(pins[(sid,branch)]['frames']),2)
                waves[branch]=wave;metadata[branch]=dict(artifact(path),frames=len(wave),sample_rate=sr)
            if sid in parity_ids:
                checks=[]
                for branch in ['input','vae','sonicmaster']:
                    actual=scalar(waves[branch],waves['clean'],row['degradations_specifics'].split(';'))
                    for metric,value in actual.items():
                        expected=scores[(sid,branch,metric)]
                        err=abs(value-expected);tol=max(abs(expected)*1e-6,1e-12)
                        checks.append(dict(branch=branch,metric=metric,actual=value,expected=expected,
                                           abs_error=err,tolerance=tol,pass_check=bool(err<=tol)))
                unit={'sample_id':sid,'checks':checks,'pass':all(x['pass_check'] for x in checks)}
                put(dest/(sid+'-parity.json'),unit);parity.append(unit)
            z={b:w[:1320960] for b,w in waves.items()}
            lags={}
            for left,right in [('input','vae'),('vae','sonicmaster')]:
                a,b=z[left],z[right];records={}
                for channel in ['mono','left','right']:
                    idx=0 if channel=='left' else 1
                    aa=a.mean(1) if channel=='mono' else a[:,idx]
                    bb=b.mean(1) if channel=='mono' else b[:,idx]
                    records[channel]=lag(aa,bb)
                # Independent local-window distribution, for phase/time drift diagnosis.
                windows=[]
                for start in np.linspace(44100,len(a)-2*44100,9,dtype=int):
                    aa=a[start:start+44100].mean(1);bb=b[start:start+44100].mean(1)
                    item=lag(aa,bb,128);item['start_frame']=int(start);windows.append(item)
                records['windows']=windows;lags[left+'_'+right]=records
            m={b:logmel(z[b]) for b in ['input','vae','sonicmaster']}
            mechanism={a+'_'+b:float(MEL['compute_ssim'](m[a],m[b]))
                       for a,b in [('sonicmaster','vae'),('sonicmaster','input'),('vae','input')]}
            bad=any(abs(lags[p][c]['lag_samples'])>1 or lags[p][c]['silent'] or lags[p][c]['search_edge']
                    for p in lags for c in ['mono','left','right'])
            result={'utc':now(),'sample_id':sid,'source_id':row['source_id'],'audio':metadata,
                    'lags':lags,'mechanism':mechanism,'lag_gate_flag':bad,'common_frames':1320960,
                    'alignment_applied':False,'new_methods_scored':False}
            put(dest/(sid+'-result.json'),result);done[sid]=result
            waiting.remove(row);progress=True
            if len(done)%20==0:print(json.dumps({'utc':now(),'done':len(done),'expected':1400,'parity_done':len(parity),
                                                'lag_flags':sum(x['lag_gate_flag'] for x in done.values())}),flush=True)
        if not progress:
            final=OUT/'run1400_download_parallel_receipt.json'
            if final.exists() and read(final)['status']!='complete_verified':break
            if now()>='2026-11-09T12:45:00':break
            time.sleep(20)
    parity_result={'utc':now(),'status':'PASS' if len(parity)==50 and all(x['pass'] for x in parity) else 'FAIL_OR_INCOMPLETE',
                   'samples':len(parity),'expected':50,'checks':[artifact(dest/(s['sample_id']+'-parity.json')) for s in parity],
                   'no_tolerance_change':True,'learned_pq_parity':'pending separate audit'}
    put(dest/'parity-result.json',parity_result)
    flags=sum(x['lag_gate_flag'] for x in done.values())
    result={'utc':now(),'status':'PASS' if len(done)==1400 and flags<=14 else 'ALIGNMENT_BLOCKER_OR_INCOMPLETE',
            'completed':len(done),'expected':1400,'lag_flagged_files':flags,'allowed_flagged_files':14,
            'parity_status':parity_result['status'],'stochasticity':'pending separate experiment',
            'ready_for_B1':False,'new_methods_scored':False}
    put(dest/'result.json',result)
    record(ctx,'v16_step0_stream',[dest/'result.json',dest/'parity-result.json'],status=result['status'],
           split='official_test',seed=None)
    print(json.dumps(result),flush=True)


if __name__=='__main__':main()
