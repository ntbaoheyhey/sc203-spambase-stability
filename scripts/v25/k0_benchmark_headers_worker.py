"""Verify the missing fourteen baseline outputs on Kaggle, without regeneration."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import time


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for b in iter(lambda:stream.read(1048576),b''):h.update(b)
    return h.hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists()
    import soundfile as sf
    started=time.perf_counter();out=Path('k0-headers');out.mkdir()
    candidates=list(Path('/kaggle/input').rglob('run7000_benchmark/baseline_receipts.json'))
    receipts=[p for p in candidates if sha(p)==spec['receipts_sha256']]
    assert len(receipts)==1
    base=receipts[0].parent;entries=json.loads(receipts[0].read_text())
    assert {r['sample_id'] for r in entries}==set(spec['item_ids']) and len(entries)==14
    assert sha(base/'measurements.json')==spec['measurements_sha256']
    measurements={r['sample_id']:r for r in json.loads((base/'measurements.json').read_text()) if r['phase']=='baseline'}
    lock=json.loads((base/'run_lock.json').read_text());assert lock==spec['config']
    rows=[]
    for r in entries:
        sid=r['sample_id'];name=sid+'_sonicmaster.wav'
        assert r['config']==lock and r['files_directory']=='baseline_audio'
        path=base/'baseline_audio'/name;digest=sha(path);info=sf.info(path)
        assert digest==r['hashes'][name]==measurements[sid]['wav_sha256']['sonicmaster']
        assert info.frames==measurements[sid]['frames']['sonicmaster']
        assert info.samplerate==44100 and info.channels==2 and info.subtype=='PCM_16'
        rows.append(dict(item_id=sid,source_id=r['source_id'],kernel_ref=spec['ref'],
            frames=info.frames,sample_rate=info.samplerate,channels=info.channels,subtype=info.subtype,
            sha256=digest,bytes=path.stat().st_size,source_sha256=spec['source_sha256'],
            inference_seconds=measurements[sid]['timings']['forward_and_read_seconds'],path='baseline_audio/'+name))
    with (out/'headers.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    result=dict(status='COMPLETE_HEADER_SCAN',n_items=len(rows),n_sources=len({r['source_id'] for r in rows}),
        frames=dict(Counter(r['frames'] for r in rows)),all_hashes_match=True,
        wall_s=time.perf_counter()-started,gpu_h=0,headers_sha256=sha(out/'headers.csv'),
        table1_link_verified=False,regenerated_items=0)
    (out/'locks.json').write_text(json.dumps(dict(config=lock,source_sha256=spec['source_sha256'],receipts_sha256=sha(receipts[0])),indent=2)+'\n')
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
