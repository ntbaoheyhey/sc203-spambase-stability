"""Install the identical pinned wheel bytes already present in the model mount."""
import hashlib
import importlib.metadata as metadata
import json
from pathlib import Path
import subprocess
import sys


def k0_wheel_runtime(spec):
    wheel_pins=spec['runtime']['wheels']
    verified=[];install=[]
    for pin in wheel_pins:
        hits=list((Path('/')/'kaggle'/'input').glob('**/k0-stage/wheels/'+pin['filename']))
        if len(hits)!=1:
            raise RuntimeError('Expected one K0 wheel: '+pin['filename'])
        path=hits[0]
        if (path.stat().st_size!=pin['size']
                or hashlib.sha256(path.read_bytes()).hexdigest()!=pin['sha256']):
            raise ValueError('K0 wheel differs from the shared runtime pin')
        verified.append(dict(filename=pin['filename'],sha256=pin['sha256'],bytes=pin['size']))
        try: version=metadata.version(pin['package'])
        except metadata.PackageNotFoundError: version=None
        if version!=pin['version']:install.append(str(path))
    if install:
        subprocess.run([sys.executable,'-m','pip','install','--quiet','--disable-pip-version-check',
                        '--no-index','--no-deps',*install],check=True)
    for pin in wheel_pins:
        if metadata.version(pin['package'])!=pin['version']:
            raise ValueError('Installed package differs from the common smoke runtime')
    return dict(transport='K0 individual wheels; exact shared wheel hashes; no index',
                verified_wheels=verified,
                packages={name:metadata.version(name) for name in
                          ['torch','numpy','soundfile','safetensors','diffusers','huggingface-hub']})
