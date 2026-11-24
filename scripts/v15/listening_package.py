"""Package fresh listening conditions for local webMUSHRA, with no recruitment."""
from common import *
import csv
import shutil
import numpy as np
import pyloudnorm as pyln
import soundfile as sf
import yaml
from scipy.signal import butter, sosfiltfilt, resample_poly
from threadpoolctl import threadpool_limits

SR=44100


def true_peak(wave):
    return max(float(np.abs(wave).max()),float(np.abs(resample_poly(wave,4,1,axis=0)).max()))


def dsp_baseline(wave):
    value=pyln.Meter(SR).integrated_loudness(wave)
    gain=min(10**((-14-value)/20),10**(-1/20)/true_peak(wave))
    return (wave*gain).astype(np.float32)


def match_loudness(conditions):
    meter=pyln.Meter(SR);normalized={};details={}
    for name,wave in conditions.items():
        x=np.array(wave[10*SR:20*SR],dtype=np.float64,copy=True)
        assert x.shape==(10*SR,2) and np.isfinite(x).all()
        fade=np.linspace(0.,1.,round(SR*.010),endpoint=True)
        x[:len(fade)]*=fade[:,None];x[-len(fade):]*=fade[::-1,None]
        value=float(meter.integrated_loudness(x));assert np.isfinite(value)
        gain=10**((-23-value)/20);x*=gain
        normalized[name]=x;details[name]={'before_lufs':value,'individual_gain':float(gain)}
    peak=max(true_peak(x) for x in normalized.values())
    common=min(1.,10**(-1/20)/peak)
    for name,x in normalized.items():
        x*=common;details[name].update(common_gain=float(common),achieved_lufs=float(meter.integrated_loudness(x)),true_peak=float(true_peak(x)))
        assert true_peak(x)<=10**(-1/20)+1e-10
    return normalized,details


def questionnaire(language):
    vi=language=='vi'
    def choices(name,label,options):
        return {'type':'likert','name':name,'label':label,'response':[{'value':value,'label':text} for value,text in options]}
    return [
        {'type':'text','name':'anonymous_id','label':'Mã người nghe P001 (không tên/email)' if vi else 'Assigned participant code P001 (no name/email)'},
        choices('consent','Đã đồng ý tham gia' if vi else 'Informed consent recorded',[('yes','Có / Yes')]),
        choices('headphones','Đang dùng tai nghe' if vi else 'Using headphones',[('yes','Có / Yes')]),
        choices('hearing','Khó khăn nghe tự báo cáo' if vi else 'Self-reported hearing difficulty',[('none','Không / None'),('some','Có / Some'),('prefer_not','Không trả lời / Prefer not')]),
        choices('experience','Kinh nghiệm âm nhạc' if vi else 'Musical experience',[('none','Chưa có / None'),('some','Có / Some'),('prefer_not','Không trả lời / Prefer not')]),
        choices('playback_error','Có lỗi phát âm thanh' if vi else 'Any playback errors',[('no','Không / No'),('yes','Có / Yes')])]


def main():
    ctx=launch('listening-package','scripts/v15/listening_package.py',parameters={'sources':26,'main':24,'training':2,'conditions':6,'local_only':True})
    guard=mutex('listening-preparation');slot=mutex('heavy-cpu-slot-1');limits=threadpool_limits(limits=1)
    assert read(OUT/'listening/inference/result.json')['status']=='complete'
    assert read(OUT/'listening/identity/result.json')['status']=='PASS'
    plan=read(OUT/'listening/conditions-plan.json');selection=read(OUT/'listening/selection.json')
    package=OUT/'local-only/listening-kit';public=package/'public';admin=package/'admin'
    assert not package.exists();admin.mkdir(parents=True)
    source=OUT/'local-only/webmushra'
    revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=source,text=True).strip()
    shutil.copytree(source,public,ignore=shutil.ignore_patterns('.git','results','node_modules','configs','test','testdata'))
    (public/'configs').mkdir();(public/'audio').mkdir()
    shutil.copyfile('scripts/v15/listening_server.py',package/'serve.py')
    shutil.copyfile('scripts/v15/listening_analysis.py',admin/'analyze.py')
    shutil.copyfile('scripts/v15/listening_import.py',admin/'import_sessions.py')
    shutil.copyfile('scripts/v15/listening_server.py',admin/'listening_server.py')
    shutil.copytree(DOCS/'listening_kit',package/'instructions')
    rng=np.random.default_rng(15007);mapping=[];manifest=[];loudness=[];trial_pages=[]
    for row in selection['rows']:
        stop();folder=OUT/'local-only/listening-inputs'/row['id']
        inp,sr=sf.read(folder/'input.flac',dtype='float32',always_2d=True)
        target,tsr=sf.read(folder/'target.flac',dtype='float32',always_2d=True)
        receipt=read(OUT/'listening/inference'/(row['id']+'-result.json'));assert sha(receipt['waveform']['path'])==receipt['waveform']['sha256']
        sonic=np.load(receipt['waveform']['path'],allow_pickle=False).T
        assert sr==tsr==SR;inp=inp[:len(sonic)];target=target[:len(sonic)]
        anchor=sosfiltfilt(butter(6,3500,fs=SR,btype='lowpass',output='sos'),target,axis=0)
        conditions={'HiddenReference':target,'LowAnchor':anchor,'Copy':inp,'SonicMaster':sonic,
            'FixedBlend':inp+plan['fixed_alpha']*(sonic-inp),'Loudness_DSP':dsp_baseline(inp)}
        normalized,details=match_loudness(conditions)
        trial_id='t'+rng.bytes(8).hex();paths={}
        for name,wave in normalized.items():
            filename=rng.bytes(16).hex()+'.wav';path=public/'audio'/filename
            assert not path.exists();sf.write(path,wave,SR,subtype='PCM_24')
            decoded,actual_sr=sf.read(path,dtype='float64',always_2d=True)
            lufs=float(pyln.Meter(SR).integrated_loudness(decoded));peak=true_peak(decoded)
            assert actual_sr==SR and decoded.shape==(441000,2) and np.isfinite(decoded).all()
            assert peak<10**(-1/20)+1e-6 and abs(lufs-details[name]['achieved_lufs'])<.005
            paths[name]='audio/'+filename
            manifest.append({'file':'audio/'+filename,'sha256':sha(path),'frames':len(decoded),'sample_rate':SR,'channels':2,'subtype':'PCM_24'})
            loudness.append({'trial_id':trial_id,'condition':name,**details[name],'pcm_lufs':lufs,'pcm_peak':peak,'file':'audio/'+filename})
        hidden=[name for name in conditions if name!='HiddenReference'];rng.shuffle(hidden)
        stimuli={'C'+str(i+1):paths[name] for i,name in enumerate(hidden)}
        mapping.append({'trial_id':trial_id,'source_id':row['source_id'],'row_id':row['id'],'role':row['listening_role'],
            'stratum':row['stratum'],'conditions':dict([('reference','HiddenReference')]+[('C'+str(i+1),name) for i,name in enumerate(hidden)]),
            'files':paths,'fixed_blend_alpha':plan['fixed_alpha']})
        trial_pages.append({'type':'mushra','id':trial_id,'name':'Đánh giá chất lượng / Audio quality','content':'So sánh chất lượng tổng thể với Reference. / Rate overall quality relative to Reference.',
            'reference':paths['HiddenReference'],'stimuli':stimuli,'createAnchor35':False,'createAnchor70':False,
            'randomize':True,'showWaveform':True,'enableLooping':True,'showConditionNames':False})
        print('listening audio',len(mapping),'/26',flush=True)
    main_indices=np.arange(24);rng.shuffle(main_indices)
    blocks={'training':[24,25],'block1':main_indices[:12].tolist(),'block2':main_indices[12:].tolist()}
    configs=[]
    for language in ['vi','en']:
        for block,indices in blocks.items():
            instruction=('Chỉ bắt đầu sau khi đã đọc phiếu đồng ý và được người phụ trách cấp mã Pxxx. Dùng tai nghe, chỉnh âm lượng thoải mái và giữ nguyên. Chấm 0–100 so với Reference; điều kiện giống nhau được cùng điểm. Không cần đoán hệ thống. Nghỉ giữa hai block; dừng bất cứ lúc nào nếu khó chịu.' if language=='vi' else 'Begin only after informed consent and an assigned Pxxx code. Use headphones at a comfortable fixed level. Rate 0–100 relative to Reference; identical-sounding conditions may receive equal scores. Do not identify systems. Rest between blocks and stop whenever uncomfortable.')
            pages=[{'type':'generic','id':'instructions','name':'Hướng dẫn / Instructions','content':instruction}]
            pages.append(['random',*[trial_pages[i] for i in indices]])
            pages.append({'type':'finish','name':'Hoàn tất / Finish','content':'Chỉ gửi mã được cấp; không nhập tên/email. / Only submit your assigned code; no names/emails.',
                'showResults':False,'writeResults':True,'questionnaire':questionnaire(language)})
            cfg={'testname':'SC203 Listening '+block,'testId':'sc203_v15_'+block+'_'+language,'bufferSize':2048,
                'stopOnErrors':True,'showButtonPreviousPage':True,'remoteService':'/collect','pages':pages}
            filename='sc203_'+block+'_'+language+'.yaml'
            with (public/'configs'/filename).open('x') as stream:yaml.safe_dump(cfg,stream,allow_unicode=True,sort_keys=False)
            configs.append('configs/'+filename)
    for block,indices in blocks.items():
        for i in indices:mapping[i]['block']=block
    put(admin/'mapping.json',{'seed':15007,'trials':mapping,'private':'never serve or publish this mapping'})
    put(admin/'loudness.json',{'target_lufs':-23,'common_peak_dbfs':-1,'records':loudness})
    put(public/'audio-manifest.json',{'files':manifest,'does_not_include_condition_mapping':True})
    report=OUT/'listening/package';report.mkdir()
    put(report/'manifest.json',{'utc':now(),'audio_files':manifest,'configs':[artifact(public/cfg) for cfg in configs],
        'main_sources':24,'training_sources':2,'conditions':6,'webmushra_commit':revision,
        'source_license':artifact(source/'LICENSE.txt'),'source_modifications':'none; separate Python backend supplied',
        'private_mapping':artifact(admin/'mapping.json'),'private_loudness':artifact(admin/'loudness.json'),
        'fresh_identity':artifact(OUT/'listening/identity/result.json'),'conditions_plan':artifact(OUT/'listening/conditions-plan.json')})
    put(report/'result.json',{'utc':now(),'status':'audio_and_configs_built_pending_browser_and_qa','package':str(package),
        'sources':26,'main':24,'training':2,'conditions':6,'audio_files':len(manifest),'fixed_alpha':plan['fixed_alpha'],
        'M3':'omitted_no_full_gate','Apollo':'not_in_this_package; no fresh-clip outputs available at package lock',
        'max_loudness_spread_lu':max(max(r['pcm_lufs'] for r in loudness if r['trial_id']==m['trial_id'])-min(r['pcm_lufs'] for r in loudness if r['trial_id']==m['trial_id']) for m in mapping),
        'max_pcm_true_peak':max(r['pcm_peak'] for r in loudness),'human_scores':0,'published':False})
    record(ctx,'v15_listening_package',[report/'manifest.json',report/'result.json'])


if __name__=='__main__':main()
