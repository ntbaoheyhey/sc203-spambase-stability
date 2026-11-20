"""Tiny Kaggle GPU/account bootstrap without any model or waveform."""
import hashlib
import json
from pathlib import Path
import platform
import time


def main(spec):
    assert (Path('/')/'kaggle/input').is_dir()
    start=time.monotonic()
    for name,digest in spec['source_hashes'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest
    import torch
    assert torch.cuda.is_available()
    gpus=[]
    for device in range(torch.cuda.device_count()):
        properties=torch.cuda.get_device_properties(device)
        assert 'T4' in properties.name and properties.total_memory>=14_000_000_000
        gpus.append(dict(name=properties.name,total_memory_bytes=properties.total_memory))
    assert gpus
    out=Path('c4-bootstrap');out.mkdir(exist_ok=False)
    result=dict(status='COMPLETE_C4_BOOTSTRAP',all_pass=True,account=spec['account'],
        python=platform.python_version(),torch=torch.__version__,cuda=torch.version.cuda,gpus=gpus,
        source_hashes=spec['source_hashes'],wall_s=time.monotonic()-start,
        model_calls=0,audio_reads=0,scope='GPU visibility/import only; input mounts checked separately')
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
