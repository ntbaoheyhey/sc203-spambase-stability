"""Fetch the twenty licensed original phone IR members on Kaggle only."""
import hashlib
import io
import json
from pathlib import Path
import time
import zipfile


class RangeArchive(io.RawIOBase):
    def __init__(self, url, size):
        import requests
        from requests.adapters import HTTPAdapter
        from urllib3.util.retry import Retry
        self.url, self.size, self.position = url, size, 0
        self.session = requests.Session()
        self.session.mount('https://', HTTPAdapter(max_retries=Retry(
            total=3, backoff_factor=1, status_forcelist=[408,429,500,502,503,504],
            allowed_methods=['GET'])))
        self.ranges = []

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.position

    def seek(self, offset, whence=0):
        assert whence in {0, 1, 2}
        self.position = (0 if whence == 0 else self.position if whence == 1 else self.size) + offset
        assert 0 <= self.position <= self.size
        return self.position

    def read(self, count=-1):
        count = self.size - self.position if count < 0 else min(count, self.size - self.position)
        assert 0 <= count <= 8_000_000, 'Unexpected archive range size'
        if count == 0:
            return b''
        start, end = self.position, self.position + count - 1
        with self.session.get(self.url, headers={'Range': f'bytes={start}-{end}'},
                              stream=True, timeout=(20, 60)) as response:
            assert response.status_code == 206, 'Refuse whole-archive download or ignored range'
            assert response.headers['Content-Range'] == f'bytes {start}-{end}/{self.size}'
            raw = response.raw.read(count + 1)
            assert len(raw) == count
        self.ranges.append(dict(start=start, end=end, bytes=count, sha256=hashlib.sha256(raw).hexdigest()))
        self.position += count
        return raw


def main(spec):
    assert (Path('/') / 'kaggle/input').is_dir(), 'IR arrays stay on Kaggle'
    assert spec['usage'] == 'EXT_evaluation_only' and spec['license']['id'] == 'cc-by-4.0'
    import numpy as np
    import requests
    started = time.monotonic()
    out = Path('c3-v33-ext-mic-ir'); out.mkdir(exist_ok=False)
    result = dict(status='PARTIAL_CHECKPOINT', source_hashes=spec['source_hashes'],
                  license=spec['license'], archive=spec['archive'], usage=spec['usage'],
                  items=[], n_requested=20, n_complete=0, failures=[],
                  model_calls=0, metric_calls=0, degradation_calls=0, local_mac_arrays=False,
                  whole_archive_md5_verified=False,
                  integrity_scope='Selected ZIP members verified by CRC32 and pinned SHA256; no whole-archive checksum claim',
                  training_asset_byte_equality='Unknown: original SonicMaster asset hashes were not published')

    def save():
        result['wall_s'] = time.monotonic() - started
        (out / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')

    current = None
    archive = None
    try:
        response = requests.get(spec['license']['record_api'], timeout=30)
        response.raise_for_status()
        metadata = response.json()
        assert metadata['metadata']['license']['id'] == spec['license']['id']
        published = next(f for f in metadata['files'] if f['key'] == 'POLIPHONE.zip')
        assert published['size'] == spec['archive']['bytes']
        assert published['checksum'] == 'md5:' + spec['archive']['published_md5']
        archive = RangeArchive(spec['archive']['url'], spec['archive']['bytes'])
        with zipfile.ZipFile(archive) as zf:
            catalog = {entry.filename: entry for entry in zf.infolist()}
            assert len(catalog) == spec['archive']['catalog_file_count']
            assert len(spec['assets']) == 20 and len({a['name'] for a in spec['assets']}) == 20
            for asset in spec['assets']:
                current = asset['name']
                entry = catalog[asset['member']['name']]
                assert entry.filename == 'POLIPHONE/IRs_devices/' + current + '.npy'
                for key, actual in [('bytes', entry.file_size), ('compressed_bytes', entry.compress_size),
                                    ('crc32', entry.CRC), ('compression', entry.compress_type),
                                    ('header_offset', entry.header_offset)]:
                    assert actual == asset['member'][key]
                assert entry.file_size == 24128
                raw = zf.read(entry)  # zipfile validates the CRC of the full member.
                data = np.load(io.BytesIO(raw), allow_pickle=False)
                assert data.ndim == 1 and data.size > 0 and data.dtype.kind == 'f' and np.isfinite(data).all()
                folder = out / 'items' / current; folder.mkdir(parents=True, exist_ok=False)
                (folder / (current + '.npy')).write_bytes(raw)
                record = dict(asset, bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                              shape=list(data.shape), dtype=str(data.dtype), preprocessing='none',
                              license=spec['license'], source_hashes=spec['source_hashes'])
                record_raw = (json.dumps(record, indent=2) + '\n').encode()
                (folder / 'record.json').write_bytes(record_raw)
                result['items'].append(dict(index=asset['index'], name=current,
                    record_sha256=hashlib.sha256(record_raw).hexdigest(), file_sha256=record['sha256']))
                result['n_complete'] += 1
                save()
        assert result['n_complete'] == 20
        result['status'] = 'COMPLETE'
    except Exception as error:
        result['failures'].append(dict(name=current, error_type=type(error).__name__))
    result['range_receipts'] = archive.ranges if archive else []
    save()
    print(json.dumps({k: result[k] for k in ['status', 'n_complete', 'failures', 'wall_s']}), flush=True)
