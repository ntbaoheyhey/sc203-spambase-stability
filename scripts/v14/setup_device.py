"""Create an isolated Mac environment, preserving existing environments."""
from common import *
import sys
ctx=launch('device-environment','scripts/v14/setup_device.py');stop()
dest=Path('.qa/v14-device');assert not dest.exists()
subprocess.run([sys.executable,'-m','venv',str(dest)],check=True)
packages=['torch==2.8.0','torchaudio==2.8.0','torchvision==0.23.0','diffusers==0.30.0','transformers==4.44.0','accelerate==0.34.2','huggingface-hub==0.25.2','datasets==2.21.0','pyarrow==19.0.1','safetensors==0.5.3','sentencepiece==0.2.0','librosa==0.11.0','scikit-image==0.25.2','soundfile==0.13.1','numpy==1.26.4','scipy==1.14.1','pandas==2.2.3','PyYAML==6.0.2','einops==0.8.1','timm==0.9.16','torchlibrosa==0.1.0']
result=subprocess.run([str(dest/'bin/python'),'-m','pip','install',*packages])
put(OUT/'device-environment-result.json',{'utc':now(),'returncode':result.returncode,'packages':packages,'environment':str(dest),'source':'Pinned v5 requirements except platform-specific torch CUDA suffix removed; torch major/minor2.8 preserved. DEVICE DEVIATION.','no_inference':True})
record(ctx,'v14_device_environment',[OUT/'device-environment-result.json'],status='complete' if result.returncode==0 else 'failed')
raise SystemExit(result.returncode)
