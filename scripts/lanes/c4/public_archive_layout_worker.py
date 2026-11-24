"""Inspect a failed intake's retained ZIP directory on Kaggle, without decoding."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import time
import urllib.request
import zipfile


def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as source:
        for chunk in iter(lambda: source.read(1048576), b''):
            digest.update(chunk)
    return digest.hexdigest()


def main(spec):
    assert (Path('/')/'kaggle/input').is_dir()
    started = time.perf_counter()
    for name, expected in spec['source_hashes'].items():
        assert sha(Path(name)) == expected
    from guards import PUBLIC_INTAKE_AUTHORITY, science_allowed
    assert spec['authority'] == PUBLIC_INTAKE_AUTHORITY
    science_allowed(dict(authority=spec['authority'], new_test_compute=False))
    out = Path('c4-msrbench-layout'); out.mkdir(exist_ok=False)
    if spec.get('download_archive') is True:
        archive_path = out/'Vocals.zip'
        url = ('https://huggingface.co/datasets/'+PUBLIC_INTAKE_AUTHORITY['dataset_repo']+'/resolve/'
               +PUBLIC_INTAKE_AUTHORITY['dataset_revision']+'/'+PUBLIC_INTAKE_AUTHORITY['archive'])
        total = 0
        with urllib.request.urlopen(url,timeout=120) as source, archive_path.open('xb') as target:
            for chunk in iter(lambda: source.read(1048576), b''):
                total += len(chunk)
                assert total <= PUBLIC_INTAKE_AUTHORITY['archive_bytes']
                target.write(chunk)
    else:
        matches = [p for p in (Path('/')/'kaggle/input').rglob('c4-msrbench-intake/Vocals.zip')
                   if p.is_file() and p.stat().st_size == PUBLIC_INTAKE_AUTHORITY['archive_bytes']]
        assert len(matches) == 1
        archive_path = matches[0]
    assert archive_path.stat().st_size == PUBLIC_INTAKE_AUTHORITY['archive_bytes']
    assert sha(archive_path) == PUBLIC_INTAKE_AUTHORITY['archive_sha256']
    with zipfile.ZipFile(archive_path) as archive:
        members = [dict(path=e.filename, bytes=e.file_size, compressed_bytes=e.compress_size,
                        crc32=e.CRC, directory=e.is_dir(), encrypted=bool(e.flag_bits & 1))
                   for e in archive.infolist()]
    path = out/'members.json'
    path.write_text(json.dumps(members, indent=2)+'\n')
    result = dict(status='COMPLETE_C4_PUBLIC_LAYOUT', all_pass=True,
                  source_hashes=spec['source_hashes'], authority=spec['authority'],
                  archive_sha256=PUBLIC_INTAKE_AUTHORITY['archive_sha256'],
                  archive_bytes=archive_path.stat().st_size, member_count=len(members),
                  parents=dict(Counter(str(Path(r['path']).parent) for r in members if not r['directory'])),
                  members_sha256=sha(path), source_count=None, cohort_admission=False,
                  source_kernel=spec['source_kernel'], waveform_decode_calls=0,
                  model_calls=0, metric_calls=0, training_steps=0,
                  wall_s=time.perf_counter()-started, gpu_h=0)
    (out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
