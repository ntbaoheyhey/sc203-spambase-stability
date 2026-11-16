"""Metadata-selected report figures, no artifact labels or quality selection."""
import csv
import hashlib
import json
from pathlib import Path
import time
from types import SimpleNamespace


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists()
    import numpy as np
    import scipy
    from scipy.signal import stft
    import soundfile as sf
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from runlog import append_run,FIELDS
    start=time.monotonic();out=Path('r1-examples');out.mkdir()
    for name,digest in spec['source_hashes'].items():assert sha(name)==digest
    hits=[p for p in Path('/kaggle/input').rglob('w1-audio/result.json') if sha(p)==spec['w1_sha256']]
    assert len(hits)==1
    root=hits[0].parent;data=json.loads(hits[0].read_text())
    indexed={r['item_id']:r for r in data['rows']};rows=[]
    cfg=SimpleNamespace(mode='R1_SPECTROGRAM_DESCRIPTION',persistent=False,two_gpu=False,
        vae_fp16=False,amp=False,skip_redundant=True,steps=0,solver='none',guidance=1.,
        seed=20261116,vae_mode='none',prompt_mode='none',input_gain='none',clamp=False,stitch='none')
    for selected in spec['items']:
        tick=time.monotonic();item=indexed[selected['sample_id']]
        assert item['source_id']==selected['source_id'] and item['cell']==selected['cell']
        fig,axes=plt.subplots(1,5,figsize=(15,3.5),sharex=True,sharey=True,layout='constrained')
        for ax,arm in zip(axes,['C','X','V','Cv','S']):
            pin=item['arms'][arm];p=root/pin['file'];assert sha(p)==pin['sha256']
            x,sr=sf.read(p,always_2d=True,dtype='float64')
            assert sr==44100 and x.shape==(1323000,2) and np.isfinite(x).all()
            x=x[:1320960]
            hz,t,z=stft(x.T,fs=sr,window='hann',nperseg=2048,noverlap=1536,
                nfft=2048,detrend=False,return_onesided=True,boundary=None,padded=False,axis=-1,scaling='spectrum')
            power=np.mean(np.abs(z)**2,axis=0);db=10*np.log10(np.maximum(power,1e-10))
            assert db.shape==(len(hz),len(t)) and np.isfinite(db).all()
            keep=hz<=16000
            im=ax.pcolormesh(t,hz[keep]/1000,db[keep],vmin=-100,vmax=0,cmap='magma',shading='auto',rasterized=True)
            ax.set_title(arm);ax.set_xlim(0,1320960/44100);ax.set_ylim(0,16);ax.set_xlabel('Time (s)')
            for value in [10,20]:ax.axvline(value,color='white',linewidth=.5,alpha=.5)
        axes[0].set_ylabel('Frequency (kHz)');fig.colorbar(im,ax=axes,label='STFT power (dB re 1.0)',shrink=.85)
        fig.suptitle(selected['sample_id']+' | '+selected['input_group']+' | '+selected['vocal_class']+' | descriptive example')
        filename=selected['sample_id']+'.png';fig.savefig(out/filename,dpi=150);plt.close(fig)
        rows.append(dict(**selected,file=filename,sha256=sha(out/filename),bytes=(out/filename).stat().st_size,
            start_s=0,stop_s=1320960/44100,timestamps_s=[0,10,20,1320960/44100],
            artifact_labels=None,selection='metadata-only before W2',audio_hashes={a:p['sha256'] for a,p in item['arms'].items()}))
        append_run(out/'RUN_REGISTRY.csv',spec,cfg,dict(id=selected['sample_id'],official_split='test'),
            time.monotonic()-tick,dict(operation='R1_spectrogram_description',labels_produced=0,quality_selection=False))
    with (out/'RUN_REGISTRY.csv').open() as f:registry=list(csv.DictReader(f))
    for r in registry:r['gpu_h']='0';r['metrics_ref']=spec['kernel_ref']+'/r1-examples/result.json'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(registry)
    result=dict(status='COMPLETE_R1_EXAMPLES',n_items=len(rows),rows=rows,wall_s=time.monotonic()-start,gpu_h=0,
        w1_sha256=spec['w1_sha256'],selection_sha256=spec['selection_sha256'],labels_produced=0,
        scipy_version=scipy.__version__,numpy_version=np.__version__,matplotlib_version=matplotlib.__version__,
        scientific_claim='descriptive plots; no automatic or human artifact verdict')
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
