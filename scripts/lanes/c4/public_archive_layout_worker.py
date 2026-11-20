"""Inspect a failed intake's retained ZIP directory on Kaggle, without decoding."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import time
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
    matches = [p for p in (Path('/')/'kaggle/input').rglob('c4-msrbench-intake/Vocals.zip')
               if p.is_file() and p.stat().st_size == PUBLIC_INTAKE_AUTHORITY['archive_bytes']]
    assert len(matches) == 1 and sha(matches[0]) == PUBLIC_INTAKE_AUTHORITY['archive_sha256']
    with zipfile.ZipFile(matches[0]) as archive:
        members = [dict(path=e.filename, bytes=e.file_size, compressed_bytes=e.compress_size,
                        crc32=e.CRC, directory=e.is_dir(), encrypted=bool(e.flag_bits & 1))
                   for e in archive.infolist()]
    out = Path('c4-msrbench-layout'); out.mkdir(exist_ok=False)
    path = out/'members.json'
    path.write_text(json.dumps(members, indent=2)+'\n')
    result = dict(status='COMPLETE_C4_PUBLIC_LAYOUT', all_pass=True,
                  source_hashes=spec['source_hashes'], authority=spec['authority'],
                  archive_sha256=PUBLIC_INTAKE_AUTHORITY['archive_sha256'],
                  archive_bytes=matches[0].stat().st_size, member_count=len(members),
                  parents=dict(Counter(str(Path(r['path']).parent) for r in members if not r['directory'])),
                  members_sha256=sha(path), source_count=None, cohort_admission=False,
                  source_kernel=spec['source_kernel'], waveform_decode_calls=0,
                  model_calls=0, metric_calls=0, training_steps=0,
                  wall_s=time.perf_counter()-started, gpu_h=0)
    (out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
