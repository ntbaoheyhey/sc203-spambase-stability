"""Pinned public codec roundtrips on registered train sources, no scoring."""
import ast
import gc
import json
from pathlib import Path
import sys
import time
import types
import tarfile
import shutil
import urllib.request
import numpy as np
import soundfile as sf
import torch
import torchaudio
from generation_worker import sha, write


def download(pin):
    root=Path('/kaggle/temp/public-codecs')/pin['name'];root.mkdir(parents=True,exist_ok=True)
    for item in pin['files']:
        path=root/item['filename']
        if not path.exists():
            url='https://huggingface.co/'+pin['repo']+'/resolve/'+pin['revision']+'/'+item['filename']
            partial=path.with_suffix(path.suffix+'.partial')
            with urllib.request.urlopen(url,timeout=120) as src,partial.open('xb') as dest:
                while True:
                    data=src.read(8*1024*1024)
                    if not data:break
                    dest.write(data)
            assert sha(partial)==item['sha256'];partial.replace(path)
        assert sha(path)==item['sha256']
    return root


def same(root, device):
    # Load only the released autoencoder; the unrelated text-to-audio imports
    # require newer transformers and must not change the pinned environment.
    package=types.ModuleType('stable_audio_3');package.__path__=[str(Path('stable_audio_3').resolve())]
    sys.modules['stable_audio_3']=package
    from stable_audio_3.models.autoencoders import AudioAutoencoder,SAMEEncoder,SAMEDecoder
    from stable_audio_3.models.bottleneck import SoftNormBottleneck
    from stable_audio_3.models.pretransforms import PatchedPretransform
    from safetensors.torch import load_file
    ns=dict(AudioAutoencoder=AudioAutoencoder,SAMEEncoder=SAMEEncoder,SAMEDecoder=SAMEDecoder,
        SoftNormBottleneck=SoftNormBottleneck,PatchedPretransform=PatchedPretransform)
    tree=ast.parse(Path('stable_audio_3/factory.py').read_text())
    node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='create_autoencoder_from_config')
    exec(compile(ast.Module(body=[node],type_ignores=[]),'pinned-SAME-factory','exec'),ns)
    config=json.loads((root/'model_config.json').read_text())
    model=ns['create_autoencoder_from_config'](config['model'],config['sample_rate'])
    state=load_file(root/'model.safetensors')
    loading=ast.parse(Path('stable_audio_3/loading_utils.py').read_text())
    remap=next(n for n in loading.body if isinstance(n,ast.FunctionDef) and n.name=='remap_state_dict_keys')
    exec(compile(ast.Module(body=[remap],type_ignores=[]),'pinned-SAME-key-remapping','exec'),ns)
    old_count=len(state);state=ns['remap_state_dict_keys'](state,model.state_dict())
    assert len(state)==old_count
    model.load_state_dict(state,strict=True);del state
    model=model.float().to(device).eval().requires_grad_(False)
    def roundtrip(x):
        audio=model.preprocess_audio_for_encoder(x,in_sr=44100).to(device)
        z=model.encode_audio(audio,chunked=True,chunk_size=32,overlap=8)
        return model.decode_audio(z,chunked=True,chunk_size=32,overlap=8)[0]
    return model,roundtrip


def load(pin,device):
    root=download(pin)
    if pin['name']=='SAME-L':return same(root,device)
    from transformers import DacModel,EncodecModel
    if pin['name']=='DAC-44k':
        model=DacModel.from_pretrained(root,local_files_only=True).float().to(device).eval().requires_grad_(False)
        def roundtrip(x):
            # Released DAC is mono. Treat L/R independently as two batch items.
            length=x.shape[-1]
            padded=torch.nn.functional.pad(x,(0,(-length)%model.config.hop_length))
            return model(padded[:,None,:]).audio_values.squeeze(1)[...,:length]
    else:
        assert pin['name']=='EnCodec-48k'
        model=EncodecModel.from_pretrained(root,local_files_only=True).float().to(device).eval().requires_grad_(False)
        def roundtrip(x):
            y=torchaudio.functional.resample(x,44100,48000)[None]
            decoded=model(y,bandwidth=24.).audio_values[0]
            return torchaudio.functional.resample(decoded,48000,44100)
    return model,roundtrip


def main(spec):
    start=time.monotonic();out=Path('codec-comparison');out.mkdir(exist_ok=False)
    assert all(r['official_split']=='train' for r in spec['rows'])
    assert torch.cuda.is_available() and all('T4' in torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count()))
    assert {p:sha(p) for p in spec['source_hashes']}==spec['source_hashes']
    torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
    prepared={}
    for p in Path('/kaggle/input').rglob('prepared-audio/result.json'):
        data=json.loads(p.read_text());assert data['status']=='COMPLETE'
        for r in data['rows']:
            if r['role'].startswith('dev-'):prepared[r['id']]=(p.parent/r['id'],r)
    sources={}
    for r in sorted(spec['rows'],key=lambda r:r['id']):sources.setdefault(r['source_id'],r)
    records={s:dict(source_id=s,codecs={},official_split='train') for s in sources}
    if spec.get('recovery'):
        recovery=spec['recovery']
        archives=list(Path('/kaggle/input').rglob(recovery['archive_name']))
        assert len(archives)==1 and sha(archives[0])==recovery['archive_sha256']
        prior=Path('/kaggle/temp/codec-preserved');prior.mkdir(parents=True,exist_ok=False)
        with tarfile.open(archives[0]) as archive:
            assert all(m.isfile() and not Path(m.name).is_absolute() and '..' not in Path(m.name).parts for m in archive.getmembers())
            archive.extractall(prior,filter='data')
        old=json.loads((prior/'preserved.json').read_text())
        assert set(old['sources'])==set(sources) and old['metric_calls']==0
        for source,record in old['sources'].items():
            pp,pr=prepared[sources[source]['id']]
            assert record['clean_sha256']==sha(pp/'C.wav')==pr['hashes']['C']['wav_sha256']
            folder=out/source;folder.mkdir()
            for name,pin in record['codecs'].items():
                assert name=='SAME-L' and sha(prior/source/(name+'.wav'))==pin['sha256']
                for suffix in ('.wav','-intent.json','-result.json'):
                    shutil.copyfile(prior/source/(name+suffix),folder/(name+suffix))
            records[source]=record
        shutil.copyfile(prior/'SAME-L-setup.json',out/'SAME-L-setup.json')
    # Synthetic pipeline checks occur before this model's first real render.
    for pin in spec['codecs']:
        if all(pin['name'] in r['codecs'] for r in records.values()):
            assert json.loads((out/(pin['name']+'-setup.json')).read_text())['pin']==pin
            continue
        model,roundtrip=load(pin,'cuda')
        t=torch.arange(44100,device='cuda',dtype=torch.float32)/44100
        synth=torch.stack([.1*torch.sin(2*torch.pi*440*t),.08*torch.sin(2*torch.pi*660*t)])
        with torch.inference_mode():check=roundtrip(synth)
        assert check.shape[0]==2 and check.shape[1]>=44100 and torch.isfinite(check).all(), (pin['name'],list(check.shape))
        write(out/(pin['name']+'-setup.json'),dict(status='PASS',pin=pin,synthetic_shape=list(check.shape),
            precision='float32',device='cuda',metric_calls=0,source_hashes=spec['source_hashes']))
        for source,row in sorted(sources.items()):
            folder=out/source;folder.mkdir(exist_ok=True)
            pp,pr=prepared[row['id']];path=pp/'C.wav'
            assert sha(path)==pr['hashes']['C']['wav_sha256']
            wave,sr=sf.read(path,always_2d=True,dtype='float32');assert sr==44100 and wave.shape==(1323000,2)
            records[source]['clean_sha256']=sha(path)
            write(folder/(pin['name']+'-intent.json'),dict(source_id=source,clean_sha256=sha(path),pin=pin))
            tick=time.monotonic()
            with torch.inference_mode():y=roundtrip(torch.from_numpy(wave.T.copy()).to('cuda')).cpu().numpy().T
            assert y.shape[0]>=1320960 and y.shape[1]==2 and np.isfinite(y).all()
            dest=folder/(pin['name']+'.wav');sf.write(dest,np.clip(y[:1320960],-1,1),44100,subtype='PCM_16')
            record=dict(sha256=sha(dest),seconds=time.monotonic()-tick,
                out_of_range_fraction=float(np.mean(np.abs(y[:1320960])>1)))
            write(folder/(pin['name']+'-result.json'),record);records[source]['codecs'][pin['name']]=record
            print(json.dumps(dict(codec=pin['name'],source_id=source,completed=len(list(out.glob('*/'+pin['name']+'-result.json'))))),flush=True)
        del roundtrip,model;gc.collect();torch.cuda.empty_cache()
    for source,record in records.items():write(out/source/'receipt.json',record)
    write(out/'result.json',dict(status='COMPLETE',sources=len(sources),rows=list(records.values()),
        wall_s=time.monotonic()-start,metric_calls=0,official_split='train',
        same_chunk_size=32,same_overlap=8,encodec_bandwidth_kbps=24,
        codecs=spec['codecs'],source_hashes=spec['source_hashes']))
