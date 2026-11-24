"""Rate-aware dataset-viewer reads and metadata-only staged-input validation."""
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import json
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
import urllib.request


def retry_delay(error, attempt):
    value = error.headers.get('Retry-After') if isinstance(error, HTTPError) and error.headers else None
    if value:
        try:
            seconds = float(value)
        except ValueError:
            seconds = (parsedate_to_datetime(value) - datetime.now(timezone.utc)).total_seconds()
        if seconds > 600:
            raise RuntimeError('Server requested a long pause; preserve checkpoint') from None
        return max(0.0, seconds)
    return (60, 90, 120, 180, 240)[min(attempt, 4)] if getattr(error,'code',None)==429 else (2,5,10,30,60)[min(attempt,4)]


def retrieve(operation, *, sleep=time.sleep):
    for attempt in range(6):
        try:
            return operation()
        except (URLError, TimeoutError, ConnectionError) as error:
            status = getattr(error, 'code', None)
            if isinstance(error, HTTPError) and status not in {408,429,500,502,503,504}:
                raise
            if attempt == 5:
                raise RuntimeError('Bounded input transport failed') from None
            delay = retry_delay(error, attempt)
            print(json.dumps(dict(event='TRANSPORT_RETRY',attempt=attempt+1,
                error_type=type(error).__name__,http_status=status,delay_s=delay)),flush=True)
            while delay > 0:
                step=min(60,delay);sleep(step);delay-=step


class RowCache:
    def __init__(self):
        self.pages = {}

    def get(self, item, spec):
        index=item['global_index'];offset=index//100*100
        key=(spec['dataset'],spec['dataset_revision'],offset)
        if key not in self.pages:
            query=urlencode(dict(dataset=spec['dataset'],config='default',split='train',offset=offset,length=100))
            def read():
                with urllib.request.urlopen('https://datasets-server.huggingface.co/rows?'+query,timeout=40) as response:
                    return json.load(response)
            payload=retrieve(read)
            rows={row['row_idx']:row for row in payload['rows']}
            assert len(rows)==len(payload['rows']) and index in rows
            self.pages[key]=rows
        return self.pages[key][index]


def validate_staged_record(record, item, split_lock):
    for key,value in item.items():
        assert record.get(key)==value, 'Staged item identity mismatch: '+key
    assert record['split_lock_sha256']==split_lock
    assert record['sample_rate']==44100 and record['channels']==2 and record['frames']==1323000
    assert record['score_support']==[0,1320960]
    assert {f['name'] for f in record['files']}=={'C.flac','X.flac'}
    assert len(record['files'])==2
    for file in record['files']:
        assert file['bytes']>0 and len(file['sha256'])==64
        assert set(file['sha256'])<=set('0123456789abcdef')
        assert file['sha256']==record[file['name'][0]+'_flac_sha256']
    return record['row_id']
