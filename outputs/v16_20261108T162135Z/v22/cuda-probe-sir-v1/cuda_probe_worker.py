"""Synthetic CUDA/bootstrap diagnosis; no scientific data or model access."""
import datetime as dt
import json
from pathlib import Path
import subprocess
import time


def main(spec):
    started = time.monotonic()
    out = Path('/kaggle/working/cuda-probe')
    out.mkdir(exist_ok=False)
    report = dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),
                  account=spec['account'], scientific_metrics=0, audio_reads=0,
                  pretrained_models=0, status='STARTED')
    try:
        query = subprocess.run(['nvidia-smi', '--query-gpu=name,driver_version,memory.total',
                                '--format=csv,noheader'], capture_output=True, text=True, timeout=30)
        report['driver'] = dict(returncode=query.returncode, stdout=query.stdout, stderr=query.stderr)
        from offline_bootstrap_worker import main as bootstrap
        bootstrap(spec['offline_bootstrap'])
        import torch
        report['torch'] = torch.__version__
        report['cuda_build'] = torch.version.cuda
        report['available'] = torch.cuda.is_available()
        report['device_count'] = torch.cuda.device_count()
        assert query.returncode == 0 and report['available'], 'CUDA driver unavailable'
        assert 1 <= report['device_count'] <= 2
        report['devices'] = [torch.cuda.get_device_name(i) for i in range(report['device_count'])]
        assert all('T4' in name for name in report['devices'])
        with torch.no_grad():
            for device in range(report['device_count']):
                value = torch.ones((64, 64), device=f'cuda:{device}')
                product = value @ value
                torch.cuda.synchronize(device)
                assert torch.equal(product.cpu(), torch.full((64, 64), 64.0))
        report['status'] = 'PASS_PINNED_CUDA_T4_SYNTHETIC'
    except Exception as exc:
        report.update(status='FAIL_PINNED_CUDA_T4_SYNTHETIC', error_type=type(exc).__name__, message=str(exc))
    finally:
        report['wall_seconds'] = time.monotonic() - started
        (out/'result.json').write_text(json.dumps(report, indent=2)+'\n')
        print(json.dumps(report), flush=True)
    assert report['status'] == 'PASS_PINNED_CUDA_T4_SYNTHETIC'
