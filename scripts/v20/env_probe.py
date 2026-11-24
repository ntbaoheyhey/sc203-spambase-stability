"""Kaggle CPU runtime inventory only; no audio, scoring or model calls."""
import importlib.metadata as md
import json
import platform
from pathlib import Path
import sys

names = ['numpy','scipy','librosa','torch','torchaudio','torchvision','soundfile',
         'pandas','scikit-image','transformers','diffusers','accelerate',
         'laion-clap','audiobox-aesthetics','huggingface-hub','safetensors']
versions = {}
for name in names:
    try: versions[name] = md.version(name)
    except md.PackageNotFoundError: versions[name] = None
result = dict(python=sys.version, platform=platform.platform(), packages=versions,
              metric_calls=0, audio_read=False, gpu_used=False)
Path('runtime.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps(result), flush=True)
