"""Read existing run7000 waveform headers/hashes on Kaggle, no regeneration."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import time


def sha(path):
    digest=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(8*1024*1024),b''):digest.update(block)
    return digest.hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists()
    import soundfile as sf
    started=time.perf_counter();out=Path('k0-headers');out.mkdir()
    expected={s['shard']:s for s in spec['sources']};rows=[];locks=[];seen=set()
    for receipt in Path('/kaggle/input').rglob('run7000_production/receipts.json'):
        parent=receipt.parent;lock=json.loads((parent/'production_lock.json').read_text())
        if lock['shard'] not in expected:continue
        pin=expected[lock['shard']]
        assert lock['plan_sha256']==pin['plan_sha256']
        assert lock['config']==pin['config']
        assert set(lock['expected_sample_ids'])==set(pin['item_ids'])
        entries=json.loads(receipt.read_text())
        assert {r['sample_id'] for r in entries}==set(pin['item_ids'])
        for row in entries:
            sid=row['sample_id'];assert sid not in seen;seen.add(sid)
            asset=row['files']['sonicmaster'];path=parent/asset['file']
            info=sf.info(path);digest=sha(path)
            assert digest==asset['sha256'] and path.stat().st_size==asset['bytes']
            assert info.frames==asset['frames'] and info.samplerate==44100 and info.channels==2
            rows.append(dict(item_id=sid,source_id=row['source_id'],kernel_ref=pin['ref'],
                frames=info.frames,sample_rate=info.samplerate,channels=info.channels,subtype=info.subtype,
                sha256=digest,bytes=path.stat().st_size,source_sha256=pin['source_sha256'],
                inference_seconds=row.get('inference_seconds'),path=asset['file']))
        locks.append(dict(ref=pin['ref'],shard=lock['shard'],lock=lock,
                          receipts_sha256=sha(receipt),source_sha256=pin['source_sha256']))
    assert len(locks)==len(expected), 'A mounted production output is missing'
    assert seen=={i for p in expected.values() for i in p['item_ids']}
    with (out/'headers.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    (out/'locks.json').write_text(json.dumps(locks,indent=2)+'\n')
    result=dict(status='COMPLETE_HEADER_SCAN',n_items=len(rows),n_sources=len({r['source_id'] for r in rows}),
        frames=dict(Counter(r['frames'] for r in rows)),all_hashes_match=True,
        wall_s=time.perf_counter()-started,gpu_h=0,headers_sha256=sha(out/'headers.csv'),
        table1_link_verified=False,regenerated_items=0)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
