"""Restore the same pinned SonicMaster runtime before H4 execution."""
import os
from pathlib import Path


def main(spec):
    assert Path('/kaggle/input').is_dir()
    from k0_regeneration_worker import sha
    for name, digest in spec['source_hashes'].items(): assert sha(name) == digest
    roots = [p.parent for p in Path('/kaggle/input').rglob('k0-stage/result.json')
             if sha(p) == spec['runtime_sha256']]
    assert len(roots) == 1
    for pin in spec['wheels']['files']:
        assert sha(roots[0]/'wheels'/pin['filename']) == pin['sha256']
    os.environ['PIP_NO_INDEX'] = '1'
    os.environ['PIP_FIND_LINKS'] = str(roots[0]/'wheels')
    from kaggle_runtime import configure
    configure()
    from h4_inference_worker import main as infer
    infer(spec)
