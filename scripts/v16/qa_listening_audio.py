"""Independent audio/roster audit of the real B1 kit; no quality scores."""
from common import *
import io
import traceback
import numpy as np
import soundfile as sf
import pyloudnorm as pyln
import yaml
from scipy.signal import resample_poly
from threadpoolctl import threadpool_limits
from listening_schema import validate_contract


def main():
    ctx=launch('listening-real-audio-qa-v2',__file__,parameters=dict(
        real_B1_audio=True,human_sessions=0,quality_metric_calls=0))
    dest=OUT/'listening-real-audio-qa-v2';dest.mkdir()
    manifest=read(OUT/'listening-server-queue-repair/manifest.json')
    root=Path(manifest['root']);public=root/'public'
    put(dest/'intent.json',dict(utc=now(),manifest=artifact(OUT/'listening-server-queue-repair/manifest.json')))
    result=None
    try:
        limits=threadpool_limits(limits=1)
        for p in (manifest['private_mapping'],manifest['private_loudness'],*manifest['configs'],*manifest['sources']):
            if artifact(p['path'])!=p:raise ValueError('Manifest hash differs')
        contract=read(manifest['private_mapping']['path']);trials=validate_contract(contract)
        loudness=read(manifest['private_loudness']['path'])['records']
        roster=contract['trials'];by_file={r['file']:r for r in manifest['audio_files']}
        assert len(roster)==33 and len(by_file)==217
        assert {b:sum(r['block']==b for r in roster) for b in ('training','block1','block2','exploratory')}==dict(training=2,block1=12,block2=12,exploratory=7)
        original=read(Path('outputs/v15_20261107T234821Z/local-only/listening-kit-v3/admin/mapping.json'))['trials']
        assert {(r['row_id'],r['source_id'],r['block']) for r in roster if r['role']!='exploratory'}=={(r['row_id'],r['source_id'],r['block']) for r in original}
        assert not any(p.is_symlink() for p in public.rglob('*'))
        assert not (public/'admin').exists() and not (public/'mapping.json').exists()
        assert not (root/'responses').exists()
        meter=pyln.Meter(44100);checks=[]
        for row in roster:
            stop();values=[];peaks=[];waves={}
            for condition,filename in row['files'].items():
                desc=by_file[filename];path=public/filename
                assert sha(path)==desc['sha256']
                wave,sr=sf.read(path,dtype='float64',always_2d=True)
                assert sf.info(path).subtype=='PCM_24' and sr==44100 and wave.shape==(441000,2)
                assert np.isfinite(wave).all() and np.count_nonzero(wave)>0
                lu=float(meter.integrated_loudness(wave));peak=float(max(abs(wave).max(),abs(resample_poly(wave,4,1,axis=0)).max()))
                measured=next(r for r in loudness if r['file']==filename)
                assert abs(measured['pcm_lufs']-lu)<1e-10 and abs(measured['pcm_peak']-peak)<1e-10
                assert peak<=10**(-1/20)+1e-6
                values.append(lu);peaks.append(peak);waves[condition]=wave
            assert max(values)-min(values)<.005
            if row['role']!='exploratory':
                assert np.array_equal(waves['Copy'],waves['FixedBlend'])
                assert abs(waves['Copy']-waves['Loudness_DSP']).max()<=2**-22
            receipt=read(Path(manifest['rendering_root'])/'renders'/row['row_id']/'result.json')
            assert receipt['sample_id']==row['row_id'] and receipt['diagnostics']['variant']=='B1-0'
            for key in ('float','pcm'):assert artifact(receipt[key]['path'])==receipt[key]
            for pin in receipt['inputs'].values():assert sha(pin['path'])==pin['sha256']
            float_wave=np.load(receipt['float']['path'],allow_pickle=False)
            assert float_wave.shape==(1320960,2) and np.isfinite(float_wave).all()
            stream=io.BytesIO();sf.write(stream,np.clip(float_wave,-1,1),44100,format='WAV',subtype='PCM_16')
            stream.seek(0);expected=sf.read(stream,dtype='float64',always_2d=True)[0]
            actual=sf.read(receipt['pcm']['path'],dtype='float64',always_2d=True)[0]
            assert np.array_equal(actual,expected)
            checks.append(dict(trial_id=row['trial_id'],files=len(row['files']),
                max_loudness_spread=max(values)-min(values),max_peak=max(peaks),passed=True))
        configs=[]
        for pin in manifest['configs']:
            cfg=yaml.safe_load(Path(pin['path']).read_text());block,lang=cfg['testId'].removeprefix('sc203_v16_').rsplit('_',1)
            assert cfg['remoteService']=='/collect' and cfg['stopOnErrors']
            pages=cfg['pages'][1];assert pages[0]=='random'
            assert {p['id'] for p in pages[1:]}=={r['trial_id'] for r in roster if r['block']==block}
            for page in pages[1:]:
                row=trials[page['id']]
                assert page['reference']==row['files']['HiddenReference']
                assert page['stimuli']=={k:row['files'][v] for k,v in row['conditions'].items() if k!='reference'}
                assert page['sc203Supplementary'] and page['sc203Language']==lang
                assert page['randomize'] and not page['showConditionNames']
            configs.append(dict(file=pin['path'],trials=len(pages)-1,passed=True))
        result=dict(utc=now(),status='PASS',sources=33,files=217,configs=configs,checks=checks,
            human_sessions=0,real_B1_audio=True,quality_metric_calls=0,
            peak_limit_dbfs=-1,max_loudness_spread_lu=max(r['max_loudness_spread'] for r in checks),
            browser_qa_pending=True,subjective_listening_completed=False)
    except BaseException as exc:
        result=dict(utc=now(),status='FAIL',error=redact(str(exc)),traceback=redact(traceback.format_exc()))
        raise
    finally:
        if 'limits' in locals():limits.restore_original_limits()
        put(dest/'result.json',result)
        record(ctx,'v16_listening_real_audio_qa_v2',[dest/'intent.json',dest/'result.json'],status=result['status'])
    print(json.dumps({k:v for k,v in result.items() if k not in ('checks','configs')}))


if __name__=='__main__':main()
