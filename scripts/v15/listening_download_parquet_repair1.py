"""Read pinned parquet row groups after viewer 502; no automatic retries."""
from common import *
import io
import sys
import urllib.request
import soundfile as sf
import pyarrow.parquet as pq
sys.path.insert(0, str(Path('src').resolve()))
from sonic_refine.common import DATASET, DATA_REV


class RemoteFile(io.RawIOBase):
    def __init__(self, url, log, budget):
        self.url, self.log, self.budget, self.pos = url, log, budget, 0
        data, response = self.get(0, 3)
        assert data == b'PAR1'
        self.size = int(response['content-range'].split('/')[-1])

    def get(self, start, end):
        stop()
        request = urllib.request.Request(self.url+'?sc203range='+str(start)+'-'+str(end),
                                         headers={'Range': f'bytes={start}-{end}'})
        item = {'utc': now(), 'url': self.url, 'range': [start, end], 'automatic_retries': 0}
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                item['http_status'] = response.status
                assert response.status == 206
                assert response.headers['Content-Range'].startswith(f'bytes {start}-')
                payload = response.read(end-start+2)
                headers = {k.lower():v for k,v in response.headers.items()}
            assert len(payload) == end-start+1
            self.budget['used'] += len(payload)
            assert self.budget['used'] < 16000000000, '16 GB compressed-column budget'
            item['bytes'] = len(payload)
            return payload, headers
        except Exception as error:
            item.update(error_type=type(error).__name__, reason=redact(str(error)))
            raise
        finally:
            self.log.append(item)

    def readable(self): return True
    def seekable(self): return True
    def tell(self): return self.pos
    def seek(self, offset, whence=0):
        self.pos = offset if whence == 0 else self.pos+offset if whence == 1 else self.size+offset
        return self.pos
    def read(self, size=-1):
        size = min(self.size-self.pos, size if size >= 0 else self.size)
        if size <= 0: return b''
        data, _ = self.get(self.pos, self.pos+size-1)
        self.pos += size
        return data


def main():
    ctx = launch('listening-download-parquet-repair1', 'scripts/v15/listening_download_parquet_repair1.py')
    guard = mutex('listening-download')
    selection = read(OUT/'listening/selection.json')
    dest = OUT/'listening/download-parquet-repair1'
    dest.mkdir()
    results, transport, budget = [], [], {'used': 0}
    try:
        for row in selection['rows']:
            stop()
            old = OUT/'listening/download'/(row['id']+'.json')
            if old.exists():
                assert all(sha(f['path']) == f['sha256'] for f in read(old)['files'])
                results.append(artifact(old))
                continue
            url = f'https://huggingface.co/datasets/{DATASET}/resolve/{DATA_REV}/{row["shard"]}'
            files = []
            folder = OUT/'local-only/listening-inputs'/row['id']
            folder.mkdir(exist_ok=True)
            with RemoteFile(url, transport, budget) as remote:
                parquet = pq.ParquetFile(remote, pre_buffer=False)
                start = 0
                group = None
                for i in range(parquet.num_row_groups):
                    count = parquet.metadata.row_group(i).num_rows
                    if start <= row['ordinal'] < start+count:
                        group = i
                        break
                    start += count
                assert group is not None
                meta = parquet.read_row_group(group, columns=['id', 'meta'], use_threads=False).slice(row['ordinal']-start, 1).to_pylist()[0]
                assert meta['id'] == row['id']
                m = json.loads(meta['meta']) if isinstance(meta['meta'], str) else meta['meta']
                assert str(m['source_id']) == row['source_id'] and m['split'] == 'train' and m['prompt'] == row['prompt']
                for col, name in [('input_flac','input.flac'), ('gt_flac','target.flac')]:
                    cell = parquet.read_row_group(group, columns=[col], use_threads=False).slice(row['ordinal']-start,1).to_pylist()[0][col]
                    payload = cell['bytes'] if isinstance(cell, dict) else cell
                    path = folder/name
                    with path.open('xb') as stream: stream.write(payload)
                    audio, sr = sf.read(path, dtype='float32', always_2d=True)
                    assert sr == 44100 and audio.shape == (1323000, 2)
                    files.append(dict(artifact(path), pcm_sha256=hashlib.sha256(audio.tobytes()).hexdigest()))
            receipt = dest/(row['id']+'.json')
            put(receipt, {'utc': now(), 'id': row['id'], 'source_id': row['source_id'], 'files': files,
                          'dataset_revision': DATA_REV, 'transport': 'original parquet selected row only decoded; other row groups not scored'})
            results.append(artifact(receipt))
            print('parquet download', len(results), '/26', row['id'], budget['used'], flush=True)
        put(dest/'result.json', {'utc': now(), 'status': 'complete', 'rows': len(results),
                                 'transfer_bytes': budget['used'], 'receipts': results})
        record(ctx, 'v15_listening_download_parquet_repair1', [dest/'result.json'])
    except Exception as error:
        put(dest/'blocked.json', {'utc': now(), 'status': 'blocked', 'error_type': type(error).__name__,
                                 'reason': redact(str(error)), 'completed': len(results), 'action': 'stop, preserve partials'})
        raise
    finally:
        put(dest/'transport.json', {'utc': now(), 'calls': transport})


if __name__ == '__main__': main()
