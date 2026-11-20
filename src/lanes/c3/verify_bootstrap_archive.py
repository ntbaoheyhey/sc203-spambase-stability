"""Hash-only CPU mount bootstrap; the pinned outer archive is a TAR."""
import hashlib
import json
import platform
import tarfile
import time
import zipfile
from pathlib import Path


def digest(stream):
    h = hashlib.sha256()
    for block in iter(lambda: stream.read(1024*1024),b''):
        h.update(block)
    return h.hexdigest()


def verify_archive(path, spec):
    assert path.stat().st_size == spec['archive_size']
    with path.open('rb') as stream:
        assert digest(stream) == spec['archive_sha256']
    # A TAR containing uncompressed wheel ZIPs may also pass is_zipfile().
    # The original archive contract explicitly specifies TAR: do not sniff ZIP first.
    checked = []
    with tarfile.open(path) as archive:
        members = archive.getmembers()
        assert all(not Path(m.name).is_absolute() and '..' not in Path(m.name).parts and
                   (m.isfile() or m.isdir()) for m in members)
        for pin in spec['wheels']:
            matches = [m for m in members if m.isfile() and Path(m.name).name == pin['filename']]
            assert len(matches) == 1, pin['filename']
            member = matches[0]
            assert member.size == pin['size']
            with archive.extractfile(member) as stream:
                actual = digest(stream)
            assert actual == pin['sha256'], pin['filename']
            checked.append(dict(filename=pin['filename'],size=member.size,sha256=actual))
    assert checked
    return dict(archive_format='tar',bundle_sha256=spec['archive_sha256'],
        bundle_size=spec['archive_size'],wheel_count=len(checked),checked_wheels=checked,
        zip_sniffer_also_accepts=zipfile.is_zipfile(path),files_extracted=False)


def run_bootstrap(spec):
    assert Path.cwd().parts[:3] == ('/','kaggle','working'), 'Kaggle only'
    start = time.monotonic()
    candidates = sorted((Path.cwd().parent/'input').rglob('offline-wheels.bin'))
    assert len(candidates) == 1, 'Pinned archive mount missing or ambiguous'
    proof = verify_archive(candidates[0],spec)
    import numpy
    assert numpy.__version__ == '2.1.3'
    result = dict(status='COMPLETE_C3_CPU_BOOTSTRAP',bootstrap_pass=True,
        account=spec['account'],cpu_only=True,compute_location='Kaggle',
        python=platform.python_version(),numpy=numpy.__version__,
        scientific_computation=False,models_or_waveforms_loaded=False,
        wall_s=time.monotonic()-start,**proof)
    folder = Path('c3-bootstrap')
    folder.mkdir(exist_ok=True)
    (folder/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)
