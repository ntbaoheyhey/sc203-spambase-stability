"""Package CPU mount diagnostics using the failed full scorer's exact inputs."""
import json
from pathlib import Path
from package_v33 import package


def main():
    worker = Path('src/lanes/c3/inspect_metric_mounts_v33.py')
    proof = Path('outputs/lanes/c3/provenance/metric_assets_v33_verified.json')
    failed_meta = Path('outputs/lanes/c3/jobs/c3-v33-reference28-full-r2/kernel-metadata.json')
    source = json.loads(failed_meta.read_text())
    spec = dict(assets=[{key: pin[key] for key in ['name', 'bytes', 'sha256']}
                        for pin in json.loads(proof.read_text())['files']])
    package('c3-v33-mount-audit-r1', 'vanthinhh', {str(worker): worker.read_text()}, spec,
            [str(proof), str(failed_meta), 'scripts/lanes/c3/prepare_mount_audit_v33.py',
             'scripts/lanes/c3/package_v33.py'], entrypoint='src.lanes.c3.inspect_metric_mounts_v33',
            result_root='c3-v33-mount-audit', task='D.3',
            kernels=source['kernel_sources'], datasets=source['dataset_sources'])


if __name__ == '__main__':
    main()
