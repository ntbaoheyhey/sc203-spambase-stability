"""Private offline listening kits; all audio processing runs on Kaggle."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import string
import numpy as np


def loudness_match(versions, sr=44100, target=-23.):
    import pyloudnorm as pyln
    meter=pyln.Meter(sr);scaled={};log={}
    lengths={len(x) for x in versions.values()}
    if len(lengths)!=1:
        raise ValueError('Listening exports must already have equal frame counts')
    for name,value in versions.items():
        value=np.asarray(value,dtype=np.float64)
        if value.ndim!=2 or value.shape[1]!=2 or not np.isfinite(value).all():
            raise ValueError('Expected finite stereo waveform')
        measured=float(meter.integrated_loudness(value))
        gain=target-measured if np.isfinite(measured) else 0.
        scaled[name]=value*10**(gain/20)
        log[name]=dict(input_lufs=measured if np.isfinite(measured) else None,
                       target_lufs=target,gain_db=gain,silence=not np.isfinite(measured))
    peak=max(float(np.max(np.abs(x))) for x in scaled.values())
    common=min(0.,-.1-20*np.log10(peak)) if peak else 0.
    for name in scaled:
        scaled[name]*=10**(common/20)
        log[name].update(common_peak_gain_db=common,total_gain_db=log[name]['gain_db']+common,
                         effective_target_lufs=target+common,
                         output_peak=float(np.max(np.abs(scaled[name]))))
    return scaled,log


def spectrogram(wave,sr,dest):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import librosa
    power=np.mean(np.abs(librosa.stft(wave.T,n_fft=2048,hop_length=512))**2,axis=0)
    mel=librosa.feature.melspectrogram(S=power,sr=sr,n_fft=2048,hop_length=512,n_mels=80)
    db=librosa.power_to_db(mel,ref=1.,top_db=None)
    fig,ax=plt.subplots(figsize=(8,2.2))
    ax.imshow(db,origin='lower',aspect='auto',extent=[0,len(wave)/sr,0,80],
              cmap='magma',vmin=-80,vmax=20)
    ax.set(xlabel='Time (s)',ylabel='Mel band')
    fig.tight_layout();fig.savefig(dest,dpi=100);plt.close(fig)


def build(spec,out,key_path):
    import soundfile as sf
    out,key_path=Path(out),Path(key_path)
    if key_path.resolve().is_relative_to(out.resolve()):
        raise ValueError('Key must stay outside delivered kit')
    if spec.get('listener') not in ['R1','R2','R3','DRY_RUN']:
        raise ValueError('Unknown listener ID')
    if bool(spec.get('dry_run')) != (spec['listener']=='DRY_RUN'):
        raise ValueError('Synthetic exports must use DRY_RUN listener')
    if out.exists() or key_path.exists():
        raise ValueError('Never overwrite a kit or its private key')
    rng=random.Random(spec['seed'])
    out.mkdir(parents=True);(out/'audio').mkdir();(out/'plots').mkdir()
    public=dict(kit_id=spec['kit_id'],listener=spec['listener'],
                dry_run=bool(spec.get('dry_run')),
                show_spectrograms=bool(spec.get('dry_run')),items=[])
    private=dict(kit_id=spec['kit_id'],listener=spec['listener'],seed=spec['seed'],items=[])
    ids=[item['id'] for item in spec['items']]
    if len(ids)!=len(set(ids)):raise ValueError('Duplicate item IDs')
    for item in spec['items']:
        mode=item['mode']
        if mode not in ['AB','ABX','MUSHRA-lite','taxonomy']:raise ValueError(mode)
        waves={};inputs={}
        for name,path in item['versions'].items():
            wave,sr=sf.read(path,dtype='float64',always_2d=True)
            if sr!=44100:raise ValueError('Expected 44.1 kHz')
            waves[name]=wave;inputs[name]=hashlib.sha256(Path(path).read_bytes()).hexdigest()
        waves,gains=loudness_match(waves)
        duration=len(next(iter(waves.values())))/44100
        start,stop=item.get('region',[0,duration])
        if not 0<=start<stop<=duration:raise ValueError('Invalid loop region')
        names=list(item['pair']) if mode in ['AB','ABX'] else sorted(waves)
        if mode in ['AB','ABX'] and len(names)!=2:raise ValueError('Two AB arms required')
        if mode=='taxonomy':names.remove(item['reference'])
        if mode=='MUSHRA-lite':
            if item['reference'] not in names or item['anchor'] not in names:
                raise ValueError('MUSHRA-lite needs hidden reference and anchor')
        if len(names)>20:raise ValueError('Too many stimuli')
        rng.shuffle(names);mapping=dict(zip(string.ascii_uppercase,names))
        if mode in ['MUSHRA-lite','taxonomy']:mapping['REF']=item['reference']
        correct=None
        if mode=='ABX':
            correct=rng.choice(['A','B']);mapping['X']=mapping[correct]
        entry=dict(id=item['id'],mode=mode,duration=duration,region=[start,stop],
                   prompt=item.get('prompt',''),degradation=item.get('degradation',''),versions=[])
        assets={}
        for slot,name in mapping.items():
            stem=f'{rng.getrandbits(96):024x}'
            audio=Path('audio')/(stem+'.wav');plot=Path('plots')/(stem+'.png')
            sf.write(out/audio,waves[name],44100,subtype='FLOAT')
            spectrogram(waves[name],44100,out/plot)
            entry['versions'].append(dict(slot=slot,audio=audio.as_posix(),plot=plot.as_posix()))
            assets[slot]=dict(audio=audio.as_posix(),wave_sha256=hashlib.sha256((out/audio).read_bytes()).hexdigest())
        public['items'].append(entry)
        private['items'].append(dict(id=item['id'],mapping=mapping,correct_abx=correct,
                                     gains=gains,inputs=inputs,assets=assets))
    template=Path(__file__).with_name('kit_template.html').read_text()
    def write_page(filename,data):
        packed=json.dumps(data,ensure_ascii=False,allow_nan=False).replace('<',r'\u003c')
        (out/filename).write_text(template.replace('__PUBLIC_DATA__',packed))
    write_page('index.html',public)
    for i,entry in enumerate(public['items'],1):
        write_page(f'item-{i:03d}.html',dict(public,items=[entry]))
    key_path.parent.mkdir(parents=True,exist_ok=True)
    key_path.write_text(json.dumps(private,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
    return dict(n_items=len(public['items']),kit=str(out),private_key=str(key_path),
                dry_run=public['dry_run'],audio_files=sum(len(x['versions']) for x in public['items']))


def main():
    parser=argparse.ArgumentParser();parser.add_argument('spec')
    parser.add_argument('--output',required=True);parser.add_argument('--key',required=True)
    args=parser.parse_args()
    assert Path('/kaggle/input').exists(),'Kaggle-only audio processing'
    print(json.dumps(build(json.loads(Path(args.spec).read_text()),args.output,args.key)))


if __name__=='__main__':main()
