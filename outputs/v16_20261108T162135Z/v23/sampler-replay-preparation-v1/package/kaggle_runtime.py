"""One Phase B runtime; setup completes before any data or metric request."""
import importlib.metadata as md
import json
import os
from pathlib import Path
import platform
import subprocess
import sys

PINS = {'numpy':'2.1.3','scipy':'1.16.3','librosa':'0.11.0','torch':'2.11.0+cu130',
        'torchaudio':'2.11.0+cu130','torchvision':'0.26.0+cu130','soundfile':'0.14.0',
        'pandas':'2.3.3','scikit-image':'0.25.2','transformers':'4.57.1',
        'diffusers':'0.35.1','accelerate':'1.11.0','huggingface-hub':'0.36.0',
        'tokenizers':'0.22.1','safetensors':'0.8.0','audiobox-aesthetics':'0.0.4',
        'laion-clap':'1.1.7','torchlibrosa':'0.1.0','timm':'1.0.22',
        'submitit':'1.5.3','pyloudnorm':'0.1.1','sentencepiece':'0.2.1'}

def configure():
    assert platform.python_version()=='3.13.16', 'Pinned Python mismatch'
    missing=[]
    for n,v in PINS.items():
        try: actual=md.version(n)
        except md.PackageNotFoundError: actual=None
        if actual!=v: missing.append(n+'=='+v)
    if missing:
        assert not Path('.v20-install-attempted').exists(), 'Setup mismatch after single install'
        Path('.v20-install-attempted').write_text(json.dumps(missing))
        # CLAP is loaded through its pinned audio-only definitions, not its
        # incompatible legacy top-level dependency installer (numpy<2).
        subprocess.run([sys.executable,'-m','pip','install','--quiet','--no-deps',*missing],check=True)
        os.execv(sys.executable,[sys.executable,*sys.argv])
    import numpy,scipy,librosa,soundfile,torch,torchaudio,transformers,diffusers,timm
    from audiobox_aesthetics.infer import AesPredictor
    torch.set_num_threads(2); torch.manual_seed(0)
    result=dict(python=platform.python_version(),packages={n:md.version(n) for n in PINS},
                device_for_metrics='cpu',threads=2,metric_calls=0,setup_verified=True)
    Path('runtime-lock.json').write_text(json.dumps(result,indent=2)+'\n')
    return result

if __name__=='__main__': print(json.dumps(configure()),flush=True)
