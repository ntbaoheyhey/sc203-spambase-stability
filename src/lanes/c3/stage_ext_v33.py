"""Stage deterministic MUSDB18-HQ EXT crops on Kaggle, evaluation only."""
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import time
import zipfile


def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def main(spec):
    assert (Path('/') / 'kaggle/input').is_dir(), 'EXT audio stays on Kaggle'
    assert spec['split'] == 'EXT' and spec['usage'] == 'evaluation_only_after_system_freeze'
    import numpy as np
    import requests
    import soundfile as sf
    started = time.monotonic()
    out = Path('c3-v33-ext-clean'); out.mkdir(exist_ok=False)
    result = dict(status='PARTIAL_CHECKPOINT', campaign='v33', task='D.6', split='EXT',
                  usage=spec['usage'], dataset=spec['dataset'], license=spec['license'],
                  source_hashes=spec['source_hashes'], n_requested=100, n_complete=0,
                  items=[], ineligible=[], failures=[], model_calls=0, metric_calls=0, degradation_calls=0,
                  protected_data_used=False, local_mac_audio=False,
                  overlap_status='Different corpus; song-level/model-pretraining overlap not yet independently excluded')

    def checkpoint():
        result['wall_s'] = time.monotonic() - started
        (out / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')

    stage = 'resume'
    current_title = None
    current_geometry = None
    try:
        retained = {}
        if spec.get('resume'):
            pin = spec['resume']
            hits = [p for p in (Path('/') / 'kaggle/input').rglob('c3-v33-ext-clean/result.json')
                    if sha(p) == pin['result_sha256']]
            assert len(hits) == 1
            previous = json.loads(hits[0].read_text())
            assert previous['status'] == 'PARTIAL_CHECKPOINT'
            assert previous['dataset'] == spec['dataset'] and previous['license'] == spec['license']
            assert previous['usage'] == spec['usage'] and previous['n_complete'] == len(previous['items'])
            for item in previous['items']:
                source = hits[0].parent / 'items' / item['source_id']
                raw = (source / 'record.json').read_bytes()
                assert hashlib.sha256(raw).hexdigest() == item['record_sha256']
                record = json.loads(raw)
                assert record['source_hashes'] == pin['source_hashes'] and record['seed'] == spec['seed']
                assert record['frames'] == 1323000 and record['usage'] == spec['usage']
                assert record['source_id'] == item['source_id'] and record['title'] == item['title']
                assert {f['name'] for f in record['files']} == {'C.wav', 'VOCAL_TRUE.wav'}
                destination = out / 'items' / item['source_id']; destination.mkdir(parents=True, exist_ok=False)
                for file in record['files']:
                    path = source / file['name']
                    assert path.stat().st_size == file['bytes'] and sha(path) == file['sha256']
                    shutil.copyfile(path, destination / file['name'])
                (destination / 'record.json').write_bytes(raw)
                retained[item['title']] = item
            result['resume'] = dict(pin, n_resumed=len(retained))
            result['items'] = list(previous['items'])
            result['n_complete'] = len(retained)
            checkpoint()
        stage = 'archive_download'
        # The public archive is temporary remote input; only crops and metadata are persisted.
        with tempfile.TemporaryDirectory(prefix='sc203-ext-input-') as tmp:
            tmp = Path(tmp)
            assert shutil.disk_usage(tmp).free > spec['archive']['bytes'] + 5_000_000_000
            archive = tmp / 'musdb18hq.zip'
            md5 = hashlib.md5(); digest = hashlib.sha256(); size = 0
            with requests.get(spec['archive']['url'], stream=True, timeout=(30, 120)) as response:
                response.raise_for_status()
                with archive.open('xb') as stream:
                    for block in response.iter_content(8 * 1024 * 1024):
                        size += len(block)
                        assert size <= spec['archive']['bytes']
                        stream.write(block); md5.update(block); digest.update(block)
            assert size == spec['archive']['bytes'] and md5.hexdigest() == spec['archive']['md5']
            result['archive_verified'] = dict(bytes=size, md5=md5.hexdigest(), sha256=digest.hexdigest())
            checkpoint()
            with zipfile.ZipFile(archive) as zf:
                members = zf.namelist()
                assert all(not Path(name).is_absolute() and '..' not in Path(name).parts for name in members)
                mixtures = sorted(name for name in members if len(Path(name).parts) == 3
                                  and Path(name).parts[0] == 'train' and Path(name).name == 'mixture.wav')
                assert len(mixtures) == 100
                titles = [Path(name).parent.name for name in mixtures]
                assert len(set(titles)) == 100
                result['membership_titles'] = titles
                result['membership_sha256'] = hashlib.sha256(json.dumps(titles, ensure_ascii=False).encode()).hexdigest()
                assert set(retained) <= set(titles)
                checkpoint()
                for name, title in zip(mixtures, titles):
                    current_title = title
                    current_geometry = None
                    if title in retained:
                        continue
                    stage = 'source_geometry'
                    source_id = 'EXT_MUSDBHQ_' + hashlib.sha256(title.encode()).hexdigest()[:20]
                    vocal_name = str(Path(name).parent / 'vocals.wav')
                    assert vocal_name in members
                    infos = []
                    for member in [name, vocal_name]:
                        target = tmp / Path(member).name
                        with zf.open(member) as reader, target.open('wb') as writer:
                            shutil.copyfileobj(reader, writer, length=8 * 1024 * 1024)
                        infos.append((target, sf.info(target), sha(target), zf.getinfo(member).CRC))
                    reference, vocal = infos
                    current_geometry = [dict(frames=i.frames, sample_rate=i.samplerate,
                                             channels=i.channels, subtype=i.subtype) for _, i, _, _ in infos]
                    assert reference[1].samplerate == vocal[1].samplerate == 44100
                    assert reference[1].channels == vocal[1].channels == 2
                    assert reference[1].frames == vocal[1].frames
                    if reference[1].frames < 1323000:
                        assert spec['short_source_policy'] == 'exclude_below_30s_before_outcomes'
                        result['ineligible'].append(dict(source_id=source_id, title=title,
                            reason='SOURCE_SHORTER_THAN_1323000_FRAMES', geometry=current_geometry,
                            original_file_sha256=[info[2] for info in infos]))
                        checkpoint()
                        continue
                    stage = 'crop_and_export'
                    directory = out / 'items' / source_id; directory.mkdir(parents=True, exist_ok=False)
                    choices = reference[1].frames - 1323000 + 1
                    crop_seed = int.from_bytes(hashlib.sha256((str(spec['seed']) + ':' + title).encode()).digest()[:8], 'big')
                    offset = int(np.random.default_rng(crop_seed).integers(0, choices))
                    files = []
                    for role, (path, info, source_hash, crc) in zip(['C', 'VOCAL_TRUE'], infos):
                        wave, rate = sf.read(path, start=offset, frames=1323000, dtype='float32', always_2d=True)
                        assert wave.shape == (1323000, 2) and np.isfinite(wave).all()
                        target = directory / (role + '.wav')
                        sf.write(target, wave, rate, subtype='FLOAT')
                        reloaded, actual_rate = sf.read(target, dtype='float32', always_2d=True)
                        assert actual_rate == rate and np.array_equal(wave, reloaded)
                        files.append(dict(role=role, name=target.name, bytes=target.stat().st_size, sha256=sha(target),
                                          pcm_float32_sha256=hashlib.sha256(np.ascontiguousarray(wave, dtype='<f4').tobytes()).hexdigest(),
                                          original_file_sha256=source_hash, original_zip_crc32=crc,
                                          original_subtype=info.subtype, subtype='FLOAT'))
                    record = dict(source_id=source_id, title=title, split='EXT', usage=spec['usage'],
                                  dataset=spec['dataset'], original_dataset_split='train',
                                  original_frames=reference[1].frames, sample_rate=44100, channels=2,
                                  frames=1323000, crop_start=offset, crop_seed=crop_seed,
                                  seed=spec['seed'], selection='All 100 original train songs; uniform crop before outcomes',
                                  files=files, vocal_reference_kind='original_stem', license=spec['license'],
                                  artifact_gain_or_alignment_fit=False, degradation_generated=False,
                                  source_hashes=spec['source_hashes'])
                    raw = (json.dumps(record, indent=2, allow_nan=False) + '\n').encode()
                    (directory / 'record.json').write_bytes(raw)
                    result['items'].append(dict(source_id=source_id, title=title, record_sha256=hashlib.sha256(raw).hexdigest()))
                    result['n_complete'] += 1
                    checkpoint()
                    print(json.dumps(dict(event='EXT_SOURCE_STAGED', source_id=source_id, count=result['n_complete'])), flush=True)
            assert result['n_complete'] + len(result['ineligible']) == result['n_requested']
            result['n_eligible'] = result['n_complete']
            result['status'] = 'COMPLETE'
    except Exception as error:
        result['failures'].append(dict(error_type=type(error).__name__, completed=result['n_complete'],
                                      stage=stage, title=current_title, geometry=current_geometry))
    checkpoint()
