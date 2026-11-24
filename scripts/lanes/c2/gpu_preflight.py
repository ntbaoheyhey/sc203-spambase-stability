"""Fail early with durable accelerator evidence before the unchanged trainer."""
import json
from pathlib import Path
import subprocess
import time


def gpu_preflight():
    import torch
    started=time.monotonic()
    output=Path('/')/'kaggle'/'working'/'iad-train'
    output.mkdir(parents=True,exist_ok=True)
    info=dict(torch=torch.__version__,compiled_cuda=torch.version.cuda,
              cuda_available=torch.cuda.is_available(),device_count=torch.cuda.device_count())
    try:
        query=subprocess.run(['nvidia-smi','--query-gpu=name,driver_version,memory.total',
                              '--format=csv,noheader'],capture_output=True,text=True,timeout=15)
        info.update(nvidia_smi_returncode=query.returncode,nvidia_smi=query.stdout.strip(),
                    nvidia_smi_stderr=query.stderr.strip())
    except (FileNotFoundError,subprocess.TimeoutExpired) as error:
        info.update(nvidia_smi_error=type(error).__name__)
    if info['cuda_available']:
        info['devices']=[torch.cuda.get_device_name(i) for i in range(info['device_count'])]
    info['pass']=info['cuda_available'] and info['device_count']==2 and all(
        'T4' in name for name in info.get('devices',[]))
    (output/'gpu_preflight.json').write_text(json.dumps(info,indent=2)+'\n')
    print(json.dumps(dict(event='IAD_GPU_PREFLIGHT',**info)),flush=True)
    if not info['pass']:
        failure=dict(status='ERROR_GPU_ALLOCATION',stage='GPU_PREFLIGHT',
                     error='Expected two visible T4 devices before training',
                     wall_s=time.monotonic()-started,scientific_quality_evaluated=False,
                     train_steps=0)
        (output/'result.json').write_text(json.dumps(failure,indent=2)+'\n')
        raise RuntimeError(failure['error'])
