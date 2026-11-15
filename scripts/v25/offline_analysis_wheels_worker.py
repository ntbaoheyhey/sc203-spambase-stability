"""Build analysis wheels on Kaggle CPU without installing from the network."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import time
import urllib.request


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists()
    start = time.perf_counter()
    out = Path('analysis-wheels'); out.mkdir()
    sources = out/'sources'; sources.mkdir()
    wheels = out/'wheels'; wheels.mkdir()
    env = dict(os.environ, PIP_NO_INDEX='1', PIP_DISABLE_PIP_VERSION_CHECK='1')
    for pin in spec['packages']:
        path = sources/pin['filename']
        for attempt in range(5):
            try:
                with urllib.request.urlopen(pin['url'], timeout=120) as response:
                    data = response.read()
                break
            except (OSError, TimeoutError):
                if attempt == 4: raise
                time.sleep(10 * 2**attempt)
        assert len(data) == pin['bytes'] and hashlib.sha256(data).hexdigest() == pin['sha256']
        path.write_bytes(data)
        if path.suffix == '.whl':
            shutil.copyfile(path, wheels/path.name)
        else:
            with (out/(pin['package']+'-build.log')).open('w') as log:
                subprocess.run([sys.executable, '-m', 'pip', 'wheel', '--no-deps',
                    '--no-build-isolation', '--no-index', '--wheel-dir', str(wheels), str(path)],
                    env=env, stdout=log, stderr=subprocess.STDOUT, check=True)
        print('WHEEL_BUILT', pin['package'], flush=True)
    entries = [dict(filename=p.name, bytes=p.stat().st_size, sha256=sha(p)) for p in sorted(wheels.glob('*.whl'))]
    assert len(entries) == len(spec['packages'])
    (wheels/'wheel-lock.json').write_text(json.dumps(entries, indent=2)+'\n')
    archive = out/'analysis-wheels.bin'
    with tarfile.open(archive, 'w') as tar:
        for path in sorted(wheels.iterdir()): tar.add(path, arcname=path.name)
    result = dict(status='COMPLETE_OFFLINE_ANALYSIS_WHEELS', n_wheels=len(entries), files=entries,
        archive_sha256=sha(archive), archive_bytes=archive.stat().st_size,
        source_manifest_sha256=spec['source_manifest_sha256'],
        wall_s=time.perf_counter()-start, gpu_h=0, model_calls=0, network_installs=0)
    (out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='files'}), flush=True)
