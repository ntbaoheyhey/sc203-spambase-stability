"""Build pinned Zimtohrli on Kaggle without audio or numerical probes."""
from datetime import datetime, timezone
import hashlib
import importlib.metadata as md
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import sysconfig
import tarfile
import time
import urllib.request


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(spec):
    assert Path('/kaggle/input').is_dir()
    for name, digest in spec['source_hashes'].items():
        assert sha(name) == digest
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(spec['offline_bootstrap'])
    started = time.perf_counter()
    out = Path('h7-environment'); out.mkdir()
    temp = Path('/kaggle/temp/h7-build'); temp.mkdir(parents=True)
    pins = spec['source_pin']; downloads = []
    for asset in pins['archives']:
        target = temp / (asset['repo'].split('/')[-1] + '.tar.gz')
        with urllib.request.urlopen(asset['url'], timeout=90) as response:
            with target.open('wb') as stream:
                shutil.copyfileobj(response, stream)
        assert sha(target) == asset['sha256'] and target.stat().st_size == asset['bytes']
        with tarfile.open(target) as archive:
            archive.extractall(temp, filter='data')
        downloads.append(dict(asset, observed_sha256=sha(target)))
    source = temp / ('zimtohrli-' + pins['commit'])
    highway = temp / ('highway-' + pins['submodules'][0]['sha'])
    destination = source / 'third_party/highway'
    if destination.exists():
        assert not list(destination.iterdir())
        destination.rmdir()
    shutil.move(str(highway), destination)
    for pin in pins['files']:
        assert sha(source / pin['path']) == pin['sha256']
    versions = {name: md.version(name) for name in ['numpy', 'scipy', 'soundfile']}
    assert versions == spec['packages'], versions
    wheels = out / 'wheels'; wheels.mkdir()
    with (out / 'build.log').open('w') as log:
        subprocess.run([sys.executable, '-m', 'pip', 'wheel', '--no-deps', '--no-build-isolation',
                        '--wheel-dir', str(wheels.absolute()), str(source)],
                       stdout=log, stderr=subprocess.STDOUT, check=True, timeout=1800)
    built = list(wheels.glob('pyohrli-*.whl')); assert len(built) == 1
    # Import only. No waveform, synthetic signal, metric or statistics call.
    target = temp / 'installed'
    with (out / 'install.log').open('w') as log:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '--no-deps', '--no-index',
                        '--target', str(target), str(built[0])], stdout=log,
                       stderr=subprocess.STDOUT, check=True, timeout=120)
    sys.path.insert(0, str(target))
    import pyohrli
    metric = pyohrli.Pyohrli()
    # The pinned Python properties refer to getters absent from this C++ binding.
    # Its constructor uses the exact pinned defaults; do not patch metric code.
    header = (source/'cpp/zimt/zimtohrli.h').read_text()
    binding = (source/'cpp/zimt/pyohrli.cc').read_text()
    for declaration in ['float full_scale_sine_db = 78.3;',
                        'size_t nsim_step_window = 8;', 'size_t nsim_channel_window = 5;']:
        assert declaration in header
    assert 'new zimtohrli::Zimtohrli{}' in binding
    assert metric.sample_rate == 48000
    settings = dict(sample_rate=48000,full_scale_sine_db=78.3,nsim_step_window=8,nsim_channel_window=5)
    result = dict(status='COMPLETE_H7_ENVIRONMENT', study='H7', utc=datetime.now(timezone.utc).isoformat(),
        source_ids=[], n_sources=0, source_hashes=spec['source_hashes'], prereg_sha256=spec['prereg_sha256'],
        source_pin_sha256=spec['source_pin_sha256'], source_commit=pins['commit'], downloads=downloads,
        packages=versions, python=platform.python_version(), soabi=sysconfig.get_config_var('SOABI'),
        build_packages={name:md.version(name) for name in ['pip','setuptools','wheel']},
        compiler=subprocess.check_output(['c++','--version'],text=True).splitlines()[0],
        wheel=dict(path=str(built[0].relative_to(out)),sha256=sha(built[0]),bytes=built[0].stat().st_size),
        settings=settings, settings_evidence='Pinned C++ default constructor; Python getters unavailable',
        audio_accessed=False, model_calls=0, metric_calls=0, bootstrap_calls=0,
        test_accessed=False, wall_s=time.perf_counter()-started)
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps(dict(status=result['status'],wheel=result['wheel'])),flush=True)
