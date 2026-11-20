"""Observe unchanged upstream CLI source in its own Kaggle process."""
import argparse
import importlib.metadata
import json
from pathlib import Path
import runpy
import sys
import time


def main():
    assert (Path('/')/'kaggle/input').is_dir()
    parser = argparse.ArgumentParser()
    parser.add_argument('--cli', required=True)
    parser.add_argument('--observation', required=True)
    args, command = parser.parse_known_args()
    if command and command[0] == '--':
        command = command[1:]
    import torch
    assert torch.cuda.device_count() == 1 and 'T4' in torch.cuda.get_device_name(0)
    torch.cuda.reset_peak_memory_stats()
    started = time.perf_counter()
    record = dict(status='FAILED', source_unchanged=True,
        invocation='runpy __main__, separate process, required CLI arguments only',
        gpu=torch.cuda.get_device_name(0), used_gpus=1)
    cli = Path(args.cli).resolve()
    sys.path.insert(0, str(cli.parent))
    sys.argv = [str(cli), *command]
    try:
        runpy.run_path(str(cli), run_name='__main__')
        torch.cuda.synchronize()
        record['status'] = 'COMPLETE'
    except BaseException as error:
        record['exception_type'] = type(error).__name__
        raise
    finally:
        record.update(wall_s=time.perf_counter()-started,
            elapsed_scope='CLI main including imports/model loading/inference/export',
            peak_allocated_bytes=torch.cuda.max_memory_allocated(),
            peak_reserved_bytes=torch.cuda.max_memory_reserved(),
            tf32=dict(matmul=torch.backends.cuda.matmul.allow_tf32,
                      cudnn=torch.backends.cudnn.allow_tf32))
        packages = {}
        for name in ['torch','torchaudio','torchcodec','diffusers','transformers',
                     'datasets','huggingface-hub','soundfile','safetensors','numpy','pandas']:
            try:
                packages[name] = importlib.metadata.version(name)
            except importlib.metadata.PackageNotFoundError:
                packages[name] = None
        record['packages'] = packages
        Path(args.observation).write_text(json.dumps(record,indent=2,allow_nan=False)+'\n')


if __name__ == '__main__':
    main()
