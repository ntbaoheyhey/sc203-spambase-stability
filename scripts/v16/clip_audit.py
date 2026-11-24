"""Same-waveform clipping evaluator audit; retain published baseline values."""
from common import *
import csv
import numpy as np
import soundfile as sf
from threadpoolctl import threadpool_limits
from upstream_runtime import CONTROL
from sonic_v8.metrics import features


def measure(wave, clean):
    wave=np.asarray(wave,dtype=np.float64);clean=np.asarray(clean,dtype=np.float64)
    canonical = abs(float(CONTROL['spectral_flatness'](wave.mean(1), 44100)) -
                    float(CONTROL['spectral_flatness'](clean.mean(1), 44100))) * 1000
    ours = abs(float(features(wave.T, ['clip'])['clip']) -
               float(features(clean.T, ['clip'])['clip'])) * 1000
    return dict(upstream=canonical, ours=ours, same_wav_abs_difference=abs(canonical-ours))


def main():
    ctx=launch('clip-audit-dtypefix','scripts/v16/clip_audit.py',parameters={'canonical':'upstream',
        'units':'x1000','new_methods_scored':False,'change_published_baselines':False})
    guard=mutex('clip-audit-dtypefix'); limits=threadpool_limits(limits=1)
    dest=OUT/'clip-audit-dtypefix';dest.mkdir()
    light=OUT/'local-only/run1400_handoff_light'
    cohort=read('outputs/v11_20261107T134644Z/split-final.json')['rows']
    roster=[r for r in cohort if 'clip' in r['specifics']]
    v15=Path('outputs/v15_20261107T234821Z');out=[]
    put(dest/'intent.json',{'utc':now(),'cohort':artifact('outputs/v11_20261107T134644Z/split-final.json'),
        'canonical_code':artifact('vendor/sonicmaster/evaluation/evaluate_control_multiple_degs_mass.py'),
        'local_code':artifact('src/sonic_v8/metrics.py'),'clip_label_only':True})
    for row in roster:
        stop();sid=row['id'];base=V8/'inputs/audio'/sid
        x,sr=sf.read(base/'input.flac',always_2d=True);c,_=sf.read(base/'target.flac',always_2d=True)
        assert sr==44100
        metric=read(v15/'r2-alt-cpu-metrics/metrics/baseline'/(sid+'.json'))
        pin=metric['inference_receipt'];assert sha(pin['path'])==pin['sha256']
        s=np.load(pin['path'],allow_pickle=False).T
        for branch,w in [('input',x),('sonicmaster',s)]:
            role='input' if branch=='input' else 'baseline'
            old=read(v15/'r2-alt-cpu-metrics/metrics'/role/(sid+'.json'))['metrics']['attributes']['clip']*1000
            common=measure(w[:1320960],c[:1320960]);raw=measure(w,c)
            rec=dict(dataset='R2-alt474',sample_id=sid,source_id=row['source_id'],branch=branch,
                     original_published=old,common_support=common,original_support=raw,
                     baseline_audio=pin if branch=='sonicmaster' else artifact(base/'input.flac'),
                     clean=artifact(base/'target.flac'))
            assert common['same_wav_abs_difference']<1e-12
            assert abs(common['upstream']-old)<=max(1e-12,abs(old)*1e-6)
            put(dest/(sid+'-mac-'+branch+'.json'),rec);out.append(rec)
    manifest=list(csv.DictReader((light/'manifest1400.csv').open(encoding='utf-8-sig')))
    todo=[r for r in manifest if 'clip' in r['degradations_specifics'].split(';')]
    pins={(r['sample_id'],r['branch']):r['sha256'] for r in csv.DictReader((light/'sonicmaster_wav/audio_inventory.csv').open(encoding='utf-8-sig'))}
    scores={(r['sample_id'],r['branch']):float(r['value']) for r in csv.DictReader((light/'raw_metrics/evaluation/per_sample.csv').open(encoding='utf-8-sig')) if r['metric']=='clip'}
    while todo:
        stop();progress=False
        for row in list(todo):
            sid=row['sample_id'];base=OUT/f"local-only/run1400-wavs-sdkfix/k{int(row['execution_shard'])+1}/audio"
            paths={b:base/(sid+'_'+b+'.wav') for b in ['input','vae','sonicmaster','clean']}
            if not all(p.exists() for p in paths.values()):continue
            assert all(sha(p)==pins[(sid,b)] for b,p in paths.items())
            waves={b:sf.read(p,always_2d=True)[0] for b,p in paths.items()}
            for b in ['input','vae','sonicmaster']:
                raw=measure(waves[b],waves['clean']);common=measure(waves[b][:1320960],waves['clean'][:1320960])
                rec=dict(dataset='run1400',sample_id=sid,source_id=row['source_id'],branch=b,
                    original_published=scores[(sid,b)],original_support=raw,common_support=common,
                    baseline_audio=artifact(paths[b]),clean=artifact(paths['clean']))
                assert raw['same_wav_abs_difference']<1e-12
                assert abs(raw['upstream']-rec['original_published'])<=max(1e-12,abs(rec['original_published'])*1e-6)
                put(dest/(sid+'-gpu-'+b+'.json'),rec);out.append(rec)
            todo.remove(row);progress=True
            print(json.dumps({'utc':now(),'clip_samples_pending':len(todo)}),flush=True)
        if not progress:
            final=OUT/'run1400_download_parallel_receipt.json'
            if final.exists() and read(final)['status']!='complete_verified':break
            time.sleep(20)
    put(dest/'result.json',{'utc':now(),'status':'PASS' if not todo else 'INCOMPLETE','records':out,
        'remaining':len(todo),'canonical':'upstream; squared-power spectral flatness, linear mean, x1000',
        'implementation_difference_max':max(r[s]['same_wav_abs_difference'] for r in out for s in ['original_support','common_support']),
        'old_numbers_retained':True,'new_methods_scored':False})
    record(ctx,'v16_clip_audit_dtypefix',[dest/'result.json'],status='PASS' if not todo else 'INCOMPLETE')


if __name__=='__main__':main()
