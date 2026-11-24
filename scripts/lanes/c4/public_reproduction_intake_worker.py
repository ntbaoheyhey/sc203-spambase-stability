"""Kaggle-only public validation archive inventory; no decoding or scoring."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import time
import urllib.request
import zipfile


def digest(stream):
    value = hashlib.sha256()
    total = 0
    while chunk := stream.read(1048576):
        total += len(chunk)
        value.update(chunk)
    return value.hexdigest(), total


def main(spec):
    assert (Path('/')/'kaggle/input').is_dir(), 'Archive intake runs on Kaggle only'
    started = time.perf_counter()
    for name, expected in spec['source_hashes'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == expected
    from guards import PUBLIC_INTAKE_AUTHORITY, science_allowed
    authority = spec['authority']
    assert authority == PUBLIC_INTAKE_AUTHORITY
    science_allowed(dict(authority=authority, new_test_compute=False))
    out = Path('c4-msrbench-intake')
    out.mkdir(exist_ok=False)
    archive = out/'Vocals.zip'
    url = ('https://huggingface.co/datasets/'+authority['dataset_repo']+'/resolve/'
           +authority['dataset_revision']+'/'+authority['archive'])
    value = hashlib.sha256()
    total = 0
    expected_members = None
    if spec.get('layout'):
        pin = spec['layout']
        input_root = Path('/')/'kaggle/input'
        members_paths = list(input_root.rglob('c4-msrbench-layout/members.json'))
        assert len(members_paths) == 1
        raw = members_paths[0].read_bytes()
        assert hashlib.sha256(raw).hexdigest() == pin['members_sha256']
        expected_members = json.loads(raw)
        archives = list(input_root.rglob('c4-msrbench-layout/Vocals.zip'))
        assert len(archives) == 1 and archives[0].stat().st_size == authority['archive_bytes']
        response = archives[0].open('rb')
    else:
        response = urllib.request.urlopen(url, timeout=120)
    with response, archive.open('xb') as target:
        while chunk := response.read(1048576):
            total += len(chunk)
            assert total <= authority['archive_bytes'], 'Archive exceeds pinned size'
            value.update(chunk)
            target.write(chunk)
    assert total == authority['archive_bytes'] and value.hexdigest() == authority['archive_sha256']
    targets, mixtures, excluded, seen = {}, {}, [], set()
    with zipfile.ZipFile(archive) as bundle:
        if expected_members is not None:
            actual = [dict(path=e.filename,bytes=e.file_size,compressed_bytes=e.compress_size,
                           crc32=e.CRC,directory=e.is_dir(),encrypted=bool(e.flag_bits & 1))
                      for e in bundle.infolist()]
            assert actual == expected_members, 'ZIP directory differs from verified layout'
        for entry in bundle.infolist():
            path = PurePosixPath(entry.filename)
            assert not path.is_absolute() and '..' not in path.parts and '\\' not in entry.filename
            assert entry.filename not in seen, 'Duplicate ZIP member'
            seen.add(entry.filename)
            assert not entry.flag_bits & 1, 'Encrypted ZIP member'
            if entry.is_dir():
                continue
            assert entry.file_size < 100_000_000, 'Unexpected oversized member'
            if path.suffix.lower() != '.flac' or len(path.parts) < 2:
                excluded.append(entry.filename)
                continue
            assert len(path.parts) == 3 and path.parts[0] == 'Vocals', 'Unexpected archive root/depth'
            parent = path.parts[-2]
            if parent == 'target':
                sid = path.stem
                assert sid not in targets
                targets[sid] = entry
            elif parent == 'mixture':
                match = re.fullmatch(r'(.+)_DT(\d+)', path.stem)
                assert match is not None, 'Unexpected mixture filename'
                sid, condition = match.group(1), int(match.group(2))
                assert (sid, condition) not in mixtures
                mixtures[(sid, condition)] = entry
            else:
                raise ValueError('Unexpected FLAC location')
        ids = sorted(targets)
        assert len(ids) == 250
        assert set(mixtures) == {(sid, condition) for sid in ids for condition in range(13)}
        rows = []
        for sid in ids:
            row = dict(source_id=sid, official_split='validation', condition='DT0')
            for role, entry in [('mixture', mixtures[(sid, 0)]), ('target', targets[sid])]:
                with bundle.open(entry) as source:
                    member_sha, member_bytes = digest(source)
                assert member_bytes == entry.file_size
                row[role] = dict(path=entry.filename, sha256=member_sha, bytes=member_bytes,
                                 crc32=entry.CRC, compressed_bytes=entry.compress_size)
            rows.append(row)
    cohort = dict(dataset_repo=authority['dataset_repo'], dataset_revision=authority['dataset_revision'],
                  official_split='validation', archive_sha256=authority['archive_sha256'],
                  selection=authority['selection'], source_ids=ids, records=rows,
                  selection_before_outcomes=True, waveform_decode_calls=0, model_calls=0, metric_calls=0)
    cohort_path = out/'cohort.json'
    cohort_path.write_text(json.dumps(cohort, indent=2)+'\n')
    result = dict(status='COMPLETE_C4_PUBLIC_INTAKE', all_pass=True,
                  source_hashes=spec['source_hashes'], authority=authority,
                  archive=dict(path=archive.name, sha256=value.hexdigest(), bytes=total, retained_on='private Kaggle'),
                  source_count=len(ids), mixture_count=len(mixtures), target_count=len(targets),
                  selected_members=len(rows)*2, excluded_non_audio_members=excluded,
                  cohort_sha256=hashlib.sha256(cohort_path.read_bytes()).hexdigest(),
                  selection_before_outcomes=True, waveform_decode_calls=0, model_calls=0,
                  metric_calls=0, training_steps=0, wall_s=time.perf_counter()-started, gpu_h=0,
                  official_split='validation', published_score_reproduction='NOT_RUN',
                  scientific_admission=False, c2_dependent=False,
                  verified_layout=spec.get('layout'),archive_audio_bytes_returned_locally=0)
    (out/'result.json').write_text(json.dumps(result, indent=2)+'\n')


if __name__ == '__main__':
    raise SystemExit('Use the committed Kaggle package')
