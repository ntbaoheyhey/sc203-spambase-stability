"""Download only preregistered listening rows; no retries or credential access."""
from common import *
import sys
import urllib.request
from urllib.parse import urlencode, urlparse
import soundfile as sf
sys.path.insert(0, str(Path('src').resolve()))
from sonic_refine.common import DATASET, DATA_REV


def main():
    ctx = launch('listening-download-recovery1', 'scripts/v15/listening_download_recovery1.py')
    guard = mutex('listening-download')
    selection = read(OUT / 'listening/selection.json')
    dest = OUT / 'local-only/listening-inputs'
    dest.mkdir(parents=True, exist_ok=True)
    original = OUT / 'listening/download'
    receipts = OUT / 'listening/download-recovery1'
    receipts.mkdir()
    transport = []
    total = 0

    def fetch(url, label):
        nonlocal total
        stop()
        item = {'utc': now(), 'label': label, 'host': urlparse(url).hostname,
                'automatic_retries': 0}
        try:
            with urllib.request.urlopen(url, timeout=60) as response:
                item['status'] = response.status
                payload = response.read()
            total += len(payload)
            assert total < 1000000000, 'one GB listening transfer limit'
            item.update(bytes=len(payload), sha256=hashlib.sha256(payload).hexdigest())
            return payload
        except Exception as error:
            item.update(error_type=type(error).__name__, reason=redact(str(error)))
            raise
        finally:
            transport.append(item)
            put(receipts / ('http-%03d.json' % len(transport)), item)

    try:
        results = []
        for row in selection['rows']:
            old = original / (row['id'] + '.json')
            if old.exists():
                for item in read(old)['files']:
                    assert sha(item['path']) == item['sha256']
                results.append(artifact(old))
                continue
            params = {'dataset': DATASET, 'config': 'default', 'split': 'train',
                      'offset': row['global_index'], 'length': 1}
            response = json.loads(fetch('https://datasets-server.huggingface.co/rows?' + urlencode(params), row['id'] + ':metadata'))
            entry = response['rows'][0]
            r = entry['row']
            meta = json.loads(r['meta']) if isinstance(r['meta'], str) else r['meta']
            assert entry['row_idx'] == row['global_index'] and r['id'] == row['id']
            assert str(meta['source_id']) == row['source_id'] and meta['split'] == 'train'
            assert meta['prompt'] == row['prompt']
            folder = dest / row['id']
            folder.mkdir()
            files = []
            for col, name in [('input_flac', 'input.flac'), ('gt_flac', 'target.flac')]:
                url = r[col][0]['src']
                parsed = urlparse(url)
                prefix = f'/cached-assets/{DATASET}/--/{DATA_REV}/--/default/train/{row["global_index"]}/{col}/'
                assert parsed.scheme == 'https' and parsed.hostname == 'datasets-server.huggingface.co'
                assert parsed.path.startswith(prefix), 'pinned dataset revision mismatch'
                path = folder / name
                with path.open('xb') as stream:
                    stream.write(fetch(url, row['id'] + ':' + name))
                audio, sr = sf.read(path, dtype='float32', always_2d=True)
                assert sr == 44100 and audio.shape == (1323000, 2)
                files.append(dict(artifact(path), pcm_sha256=hashlib.sha256(audio.tobytes()).hexdigest()))
            receipt = receipts / (row['id'] + '.json')
            put(receipt, {'utc': now(), 'id': row['id'], 'source_id': row['source_id'],
                          'dataset_revision': DATA_REV, 'files': files})
            results.append(artifact(receipt))
            print('download', len(results), '/26', row['id'], total, flush=True)
        put(receipts / 'result.json', {'utc': now(), 'status': 'complete', 'rows': len(results),
                                     'transfer_bytes': total, 'receipts': results})
        record(ctx, 'v15_listening_download_recovery1', [receipts / 'result.json'])
    except Exception as error:
        put(receipts / 'blocked.json', {'utc': now(), 'status': 'blocked',
                                      'error_type': type(error).__name__, 'reason': redact(str(error)),
                                      'action': 'no automatic retry; preserve partials'})
        raise


if __name__ == '__main__':
    main()
