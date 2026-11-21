"""Run Adobe's frozen Jamendo EQ/compressor on the two locked EQ masks."""
import hashlib
import importlib.util
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request

REV = '49bd0c88f3a0ad8b9c45f88200b4caa74952c43d'
REPO = 'https://github.com/adobe-research/DeepAFx-ST'
ARCHIVE = REPO+'/releases/download/v0.1.0/checkpoints_and_examples.tar.gz'
CHECKPOINT = ('checkpoints/style/jamendo/autodiff/lightning_logs/version_0/checkpoints/'
              'epoch=362-step=1210241-val-jamendo-autodiff.ckpt')


def sources_and_checkpoint(directory):
    source_url = 'https://codeload.github.com/adobe-research/DeepAFx-ST/tar.gz/'+REV
    with urllib.request.urlopen(source_url,timeout=90) as response, tarfile.open(fileobj=response,mode='r|gz') as tar:
        for member in tar:
            path = PurePosixPath(member.name)
            parts = path.parts[1:]
            if (not parts or path.is_absolute() or '..' in path.parts or not member.isfile()
                    or not (parts==('LICENSE',) or (parts[0]=='deepafx_st' and path.suffix=='.py'))):
                continue
            if member.size > 2_000_000:
                raise ValueError('Unexpected upstream source file size')
            target = directory.joinpath(*parts)
            target.parent.mkdir(parents=True,exist_ok=True)
            with target.open('wb') as output:
                shutil.copyfileobj(tar.extractfile(member),output)
    if not (directory/'LICENSE').is_file():
        raise FileNotFoundError('Adobe Research License')
    with urllib.request.urlopen(ARCHIVE,timeout=120) as response, tarfile.open(fileobj=response,mode='r|gz') as tar:
        for member in tar:
            if PurePosixPath(member.name).as_posix()!=CHECKPOINT:
                continue
            if not member.isfile() or not 0<member.size<600_000_000:
                raise ValueError('Unexpected Jamendo checkpoint')
            checkpoint=directory/'jamendo-autodiff.ckpt'
            with checkpoint.open('wb') as output:
                shutil.copyfileobj(tar.extractfile(member),output)
            return checkpoint
    raise FileNotFoundError(CHECKPOINT)


def focus_renderer(spec):
    import numpy as np
    import soundfile as sf
    import torch
    import torchaudio
    from sonicmaster_cli_worker import mounted, sha
    directory = Path(tempfile.mkdtemp(prefix='c4-deepafx-'))
    checkpoint=sources_and_checkpoint(directory)
    sys.path.insert(0,str(directory))
    if importlib.util.find_spec('pyloudnorm') is None:
        subprocess.run([sys.executable,'-m','pip','install','--no-deps','pyloudnorm==0.1.1'],check=True)
    from argparse import Namespace
    from deepafx_st.utils import DSPMode
    from deepafx_st.models.encoder import SpectralEncoder
    from deepafx_st.models.controller import StyleTransferController
    from deepafx_st.processors.autodiff.channel import AutodiffChannel
    torch.set_num_threads(2)
    torch.manual_seed(0)
    with torch.serialization.safe_globals([Namespace,DSPMode]):
        state=torch.load(checkpoint,map_location='cpu',weights_only=True)
    hp=state['hyper_parameters']
    hp=vars(hp) if isinstance(hp,Namespace) else hp
    if hp['processor_model']!='autodiff' or hp['sample_rate']!=24000:
        raise ValueError('Only the predeclared Jamendo autodiff checkpoint is applicable')
    dsp=AutodiffChannel(hp.get('dsp_sample_rate',24000))
    encoder=SpectralEncoder(dsp.num_control_params,hp['sample_rate'],encoder_model=hp['encoder_model'],
                            embed_dim=hp['encoder_embed_dim'],width_mult=hp['encoder_width_mult'])
    controller=StyleTransferController(dsp.num_control_params,hp['encoder_embed_dim'])
    for prefix,model in [('encoder.',encoder),('controller.',controller),('processor.',dsp)]:
        model.load_state_dict({k[len(prefix):]:v for k,v in state['state_dict'].items() if k.startswith(prefix)},strict=True)
        model.eval().to('cuda:0')
    digest=sha(checkpoint)
    print('DeepAFx-ST',REV,CHECKPOINT,digest,flush=True)
    resample=torchaudio.transforms.Resample(44100,24000).to('cuda:0')

    def embedding(audio):
        control=resample(audio[...,:5*44100].mean(1,keepdim=True))
        peak=control.abs().max()
        if peak<=0:
            raise ValueError('Silent first five seconds in the control path')
        return encoder(control*(10**(-12/20)/peak))

    def wave(pin):
        data,rate=sf.read(mounted(pin['path'],pin['sha256']),dtype='float32',always_2d=True)
        if rate!=44100 or data.shape!=(1323000,2) or not np.isfinite(data).all():
            raise ValueError('Unexpected FOCUS waveform')
        return torch.from_numpy(data.T.copy()).unsqueeze(0).to('cuda:0')

    @torch.inference_mode()
    def run(part):
        out=Path(part['output'])
        out.mkdir()
        records=[]
        for item in part['inputs']:
            x,reference=wave(item['X']),wave(item['S'])
            params=controller(embedding(x),embedding(reference))
            channels=[dsp(x[:,i:i+1],params,sample_rate=44100) for i in range(2)]
            output=torch.cat(channels,dim=1)[0].T.cpu().contiguous().numpy()
            if output.shape!=(1323000,2) or not np.isfinite(output).all():
                raise ValueError('Invalid DSP output')
            path=out/(item['row_id']+'.wav')
            sf.write(path,output,44100,subtype='FLOAT')
            data,rate=sf.read(path,dtype='float32',always_2d=True)
            if rate!=44100 or not np.array_equal(output,data):
                raise ValueError('FLOAT output mismatch')
            pin=dict(path=path.as_posix(),sha256=sha(path),frames=len(data),channels=2,sample_rate=rate,
                     pcm_float32_sha256=hashlib.sha256(data.astype('<f4').tobytes()).hexdigest(),
                     subtype='FLOAT',scoring_support=[0,1320960])
            records.append(dict(row_id=item['row_id'],source_id=item['source_id'],output=pin,
                                weight_sha256=digest,control_parameters=params.flatten().cpu().tolist()))
        return records
    return run
