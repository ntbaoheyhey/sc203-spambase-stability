"""Install the private HTDemucs wheels and weight used by the vocal branch."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile


def install_vocal_runtime(pins, work, locate):
    from iad.data import file_hash
    from iad.round2 import HTDEMUCS_FILE, HTDEMUCS_SHA
    archive = locate('analysis-wheels.bin', pins['archive_sha256'])
    wheels = []
    with tarfile.open(archive) as source:
        for entry in pins['files']:
            name = entry['filename']
            if Path(name).name != name:
                raise ValueError('Invalid wheel name')
            member = source.getmember(name)
            if not member.isfile() or member.size != entry['bytes']:
                raise ValueError('Incorrect wheel in the private runtime')
            path = work/name
            with source.extractfile(member) as stream, path.open('wb') as target:
                shutil.copyfileobj(stream, target)
            if file_hash(path) != entry['sha256']:
                raise ValueError('Wheel differs from the C4 runtime')
            wheels.append(str(path))
    submitit = pins['submitit']
    wheels.append(str(locate('k0-stage/wheels/'+submitit['filename'],submitit['sha256'])))
    subprocess.run([sys.executable,'-m','pip','install','-q','--no-index','--no-deps',*wheels],check=True)
    cache = work/'torch'/'hub'/'checkpoints'
    cache.mkdir(parents=True)
    os.environ['TORCH_HOME'] = str(work/'torch')
    (cache/HTDEMUCS_FILE).symlink_to(locate(HTDEMUCS_FILE,HTDEMUCS_SHA))
