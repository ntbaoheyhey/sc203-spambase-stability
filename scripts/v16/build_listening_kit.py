"""Build the preregistered B1-0 listening kit; no metrics or selection."""
from common import *
import importlib.util
import io
import shutil
import traceback

PRIOR = Path('outputs/v15_20261107T234821Z')
ROOT = OUT/'local-only/listening-kit'
DEST = OUT/'listening-kit'
HEARD = ('1283374_deg2','792131_deg2','1577531_deg1','1909745_deg6',
         '1640646_deg6','1811880_deg5','1115233_deg5')
SOURCES = ('scripts/v16/build_listening_kit.py', 'scripts/v16/b1_transfer.py',
    'scripts/v16/listening_supplementary.js', 'scripts/v16/listening_schema.py',
    'scripts/v16/listening_server.py', 'scripts/v15/listening_package.py')


def main():
    from b1_authorized_protocol import require_execution_gates
    from b1_official_controller import committed_source
    from b1_realized_storage import RealizedSavings
    require_execution_gates()
    pins = [committed_source(p) for p in SOURCES]
    stop()
    if ROOT.exists() or DEST.exists():
        raise RuntimeError('Existing listening output requires explicit recovery review')
    storage = RealizedSavings().capacity()
    # Reserve a separate conservative 2 GiB in addition to both active campaigns.
    if shutil.disk_usage('.').free < storage['required_free_bytes'] + 2*2**30:
        raise RuntimeError('Listening retention would consume campaign headroom')
    ctx = launch('build-listening-kit', __file__, parameters=dict(
        method='B1-0', seed=16007, sources=33, metrics=0, new_gpu_hours=0,
        main=24, training=2, previously_heard_exploratory=7))
    DEST.mkdir();ROOT.mkdir()
    put(DEST/'intent.json', dict(utc=now(), sources=pins, storage=storage,
        prereg=artifact('docs/v16/PREREG_v16_B1.md'), parameters=ctx['parameters']))
    result = None
    try:
        # The canonical B1 implementation is unchanged. No metric model imports.
        import torch
        import numpy as np
        import soundfile as sf
        import pyloudnorm as pyln
        import yaml
        from scipy.signal import butter, sosfiltfilt
        from threadpoolctl import threadpool_limits
        from b1_transfer import transfer
        from listening_schema import validate_contract
        limits = threadpool_limits(limits=1);torch.set_num_threads(1)
        spec = importlib.util.spec_from_file_location('listening_helpers_v15', SOURCES[-1])
        helpers = importlib.util.module_from_spec(spec);spec.loader.exec_module(helpers)
        old_public = PRIOR/'local-only/listening-kit-v3/public'
        def ignore(directory,names):
            return [n for n in names if n in {'audio','configs','audio-manifest.json'}] if Path(directory)==old_public else []
        public=ROOT/'public';admin=ROOT/'admin';admin.mkdir()
        shutil.copytree(old_public, public, ignore=ignore)
        (public/'audio').mkdir();(public/'configs').mkdir()
        for name in ('listening_schema.py','listening_server.py'):
            shutil.copyfile('scripts/v16/'+name,ROOT/name)
        shutil.copyfile('scripts/v16/listening_supplementary.js', public/'sc203-supplementary.js')
        html=(public/'index.html').read_text();marker='<script src="lib/webmushra/pages/MushraPage.js"></script>'
        if html.count(marker)!=1:raise RuntimeError('Player extension marker changed')
        (public/'index.html').write_text(html.replace(marker,marker+'\n<script src="sc203-supplementary.js"></script>'))
        original=read(PRIOR/'listening/selection.json')['rows']
        prior_mapping=read(PRIOR/'local-only/listening-kit-v3/admin/mapping.json')['trials']
        prior_by_id={r['row_id']:r for r in prior_mapping}
        if len(original)!=26 or any(r['official_split']!='train' for r in original):
            raise RuntimeError('Original train listening roster differs')
        test_rows=read(OUT/'b1-official-fixed/binding.json')['plan']['rows']
        test_by_id={r['sample_id']:r for r in test_rows}
        rows=[dict(r,sample_id=r['id'],block=prior_by_id[r['id']]['block'],
            role=prior_by_id[r['id']]['role']) for r in original]
        rows += [dict(test_by_id[sid],block='exploratory',role='exploratory') for sid in HEARD]
        rng=np.random.default_rng(16007);mapping=[];manifest=[];loudness=[];pages=[];render_receipts=[]
        def verify(pin):
            if sha(pin['path'])!=pin['sha256']:raise RuntimeError('H9 listening input hash mismatch')
            return Path(pin['path'])
        def decode(pin):
            wave,sr=sf.read(verify(pin),always_2d=True,dtype='float64')
            if sr!=44100 or wave.shape[1]!=2 or len(wave)<1320960 or not np.isfinite(wave).all():
                raise RuntimeError('Invalid original listening audio')
            return wave[:1320960]
        def pcm16(wave):
            stream=io.BytesIO();sf.write(stream,np.clip(wave,-1,1),44100,format='WAV',subtype='PCM_16')
            stream.seek(0);return sf.read(stream,dtype='float64',always_2d=True)[0]
        for row in rows:
            stop();require_execution_gates()
            if any(artifact(p['path'])!=p for p in pins):raise RuntimeError('Listening implementation changed')
            sid=row['sample_id'];audio_dir=ROOT/'renders'/sid;audio_dir.mkdir(parents=True)
            if row['official_split']=='train':
                old_intent=read(PRIOR/'listening/inference'/(sid+'-intent.json'))
                sonic=read(PRIOR/'listening/inference'/(sid+'-result.json'))['waveform']
                vae=read(OUT/'listening-vae-roundtrip'/(sid+'-result.json'))['pcm16']
                target=read(PRIOR/'listening/identity'/(sid+'.json'))['file']
                # The prior identity receipt ties target audio to the official train source.
                identity=read(PRIOR/'listening/identity/result.json')
                if identity['status']!='PASS':raise RuntimeError('Prior train identity audit is not PASS')
                inputs=dict(input=old_intent['input'],vae=vae,sonicmaster=sonic,clean=target)
                x=pcm16(decode(inputs['input']));v=decode(vae)
                s=pcm16(np.load(verify(sonic),allow_pickle=False).T[:1320960])
                c=decode(target);device='CPU float32 VAE; prior CPU float16 transformer autocast'
            else:
                inputs=row['audio'];x,v,s,c=[decode(inputs[b]) for b in ('input','vae','sonicmaster','clean')]
                device='Teammate T4 float32'
            put(audio_dir/'intent.json',dict(utc=now(),sample_id=sid,inputs=inputs,
                support_frames=1320960,method='B1-0',device=device))
            y,diagnostics=transfer(x,v,s,'B1-0')
            np.save(audio_dir/'B1-0-float.npy',y,allow_pickle=False)
            sf.write(audio_dir/'B1-0.wav',np.clip(y,-1,1),44100,subtype='PCM_16')
            b=sf.read(audio_dir/'B1-0.wav',dtype='float64',always_2d=True)[0]
            anchor=sosfiltfilt(butter(6,3500,fs=44100,btype='lowpass',output='sos'),c,axis=0)
            conditions=dict(HiddenReference=c,LowAnchor=anchor,Copy=x,SonicMaster=s)
            if row['official_split']=='train':
                alpha=read(PRIOR/'listening/conditions-plan.json')['fixed_alpha']
                conditions.update(FixedBlend=x+alpha*(s-x),Loudness_DSP=helpers.dsp_baseline(x))
            conditions['B1-0']=b
            normalized,details=helpers.match_loudness(conditions)
            tid='t'+rng.bytes(8).hex();paths={}
            for name,wave in normalized.items():
                filename='audio/'+rng.bytes(16).hex()+'.wav';path=public/filename
                sf.write(path,wave,44100,subtype='PCM_24')
                exported,sr=sf.read(path,dtype='float64',always_2d=True)
                lu=float(pyln.Meter(44100).integrated_loudness(exported));peak=helpers.true_peak(exported)
                if exported.shape!=(441000,2) or sr!=44100 or peak>10**(-1/20)+1e-6:
                    raise RuntimeError('Listening audio export failed')
                paths[name]=filename
                manifest.append(dict(file=filename,sha256=sha(path),frames=441000,
                    sample_rate=44100,channels=2,subtype='PCM_24'))
                loudness.append(dict(trial_id=tid,condition=name,file=filename,
                    **details[name],pcm_lufs=lu,pcm_peak=peak))
            names=[n for n in conditions if n!='HiddenReference'];rng.shuffle(names)
            codes={f'C{i+1}':n for i,n in enumerate(names)}
            mapping.append(dict(trial_id=tid,row_id=sid,source_id=row['source_id'],
                official_split=row['official_split'],role=row['role'],block=row['block'],
                conditions=dict(reference='HiddenReference',**codes),files=paths,device=device))
            pages.append(dict(type='mushra',id=tid,name='Đánh giá chất lượng / Audio quality',
                content='So sánh với Reference. / Compare with Reference.',reference=paths['HiddenReference'],
                stimuli={k:paths[n] for k,n in codes.items()},createAnchor35=False,createAnchor70=False,
                randomize=True,showWaveform=True,enableLooping=True,showConditionNames=False,
                sc203Supplementary=True))
            put(audio_dir/'result.json',dict(sample_id=sid,inputs=inputs,diagnostics=diagnostics,
                float=artifact(audio_dir/'B1-0-float.npy'),pcm=artifact(audio_dir/'B1-0.wav'),
                method_selection=False,metric_calls=0))
            render_receipts.append(artifact(audio_dir/'result.json'))
            print(json.dumps(dict(phase='listening',completed=len(mapping),expected=33)),flush=True)
        contract=dict(version=16,seed=16007,trials=mapping)
        validate_contract(contract);put(admin/'mapping.json',contract)
        put(admin/'loudness.json',dict(target_lufs=-23,peak_dbfs=-1,records=loudness))
        configs=[]
        for language in ('vi','en'):
            for block in ('training','block1','block2','exploratory'):
                previous=yaml.safe_load((old_public/'configs'/f'sc203_{"training" if block=="exploratory" else block}_{language}.yaml').read_text())
                selected=[dict(p,sc203Language=language) for p,m in zip(pages,mapping) if m['block']==block]
                previous['testId']=f'sc203_v16_{block}_{language}'
                previous['testname']='SC203 v16 '+block
                previous['pages'][1]=['random',*selected]
                if block=='exploratory':
                    previous['pages'][0]['content']+=' '+('Nhóm thăm dò riêng gồm 7 mẫu đã nghe trước.' if language=='vi' else 'Separate exploratory block of seven previously heard samples.')
                text=yaml.safe_dump(previous,allow_unicode=True,sort_keys=False).replace('- - random','-\n  - random')
                path=public/'configs'/f'sc203_{block}_{language}.yaml';path.write_text(text)
                configs.append(artifact(path))
        put(public/'audio-manifest.json',dict(files=manifest,does_not_include_condition_mapping=True))
        put(DEST/'manifest.json',dict(audio_files=manifest,configs=configs,
            private_mapping=artifact(admin/'mapping.json'),private_loudness=artifact(admin/'loudness.json'),
            render_receipts=render_receipts,sources=pins))
        result=dict(utc=now(),status='BUILT_PENDING_INDEPENDENT_QA',root=str(ROOT),
            sources=33,main=24,training=2,exploratory=7,audio_files=len(manifest),
            human_sessions=0,metric_calls=0,new_gpu_hours=0,method='B1-0',
            selection=False,original_v15_unchanged=True)
    except BaseException as exc:
        result=dict(utc=now(),status='FAIL',error=redact(str(exc)),traceback=redact(traceback.format_exc()))
        raise
    finally:
        if 'limits' in locals():limits.restore_original_limits()
        put(DEST/'result.json',result)
        record(ctx,'v16_build_listening_kit',[DEST/'intent.json',DEST/'result.json'],status=result['status'])
    print(json.dumps(result))


if __name__=='__main__':main()
