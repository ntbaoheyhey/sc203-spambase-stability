"""CPU-only revision-pinned input preparation; fresh test gets X only."""
import concurrent.futures
import hashlib
import io
import json
from pathlib import Path
import time
import urllib.request
from urllib.parse import urlencode,urlsplit
import soundfile as sf

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,value):
    with Path(p).open('x') as f: json.dump(value,f,indent=2)

def main(spec):
    dest=Path('prepared-audio');dest.mkdir(exist_ok=False)
    assert len({r['id'] for r in spec['rows']})==len(spec['rows'])
    revision=spec['dataset_revision']; dataset='amaai-lab/SonicMasterDataset'
    def fetch(row):
        assert row['official_split']==('train' if row['role'].startswith('dev-') else 'test')
        folder=dest/row['id'];folder.mkdir()
        params=dict(dataset=dataset,config='default',split='train',offset=row['global_index'],length=1)
        with urllib.request.urlopen('https://datasets-server.huggingface.co/rows?'+urlencode(params),timeout=60) as r: data=json.load(r)
        item=data['rows'][0]; raw=item['row']; meta=raw['meta']
        if isinstance(meta,str): meta=json.loads(meta)
        assert item['row_idx']==row['global_index'] and raw['id']==row['id']
        assert str(meta['source_id'])==row['source_id'] and meta['split']==row['official_split'] and meta['prompt']==row['prompt']
        branches=[('input_flac','X')]
        if row['role'].startswith('dev-'): branches.append(('gt_flac','C'))
        hashes={}
        for column,branch in branches:
            url=raw[column][0]['src']; parts=urlsplit(url)
            prefix=f'/cached-assets/{dataset}/--/{revision}/--/default/train/{row["global_index"]}/{column}/'
            assert parts.scheme=='https' and parts.hostname=='datasets-server.huggingface.co' and parts.path.startswith(prefix)
            with urllib.request.urlopen(url,timeout=120) as r: body=r.read()
            wave,sr=sf.read(io.BytesIO(body),always_2d=True,dtype='float64')
            assert sr==44100 and wave.shape==(1323000,2)
            path=folder/(branch+'.wav'); sf.write(path,wave,sr,subtype='PCM_16')
            hashes[branch]=dict(wav_sha256=sha(path),original_flac_sha256=hashlib.sha256(body).hexdigest())
        receipt=dict(id=row['id'],source_id=row['source_id'],role=row['role'],revision=revision,hashes=hashes,metric_calls=0)
        write(folder/'receipt.json',receipt)
        return receipt
    start=time.monotonic();done=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for result in pool.map(fetch,spec['rows']):
            done.append(result); print(json.dumps(dict(completed=len(done),expected=len(spec['rows']))),flush=True)
    write(dest/'result.json',dict(status='COMPLETE',completed=len(done),expected=len(spec['rows']),metric_calls=0,fresh_test_clean_accessed=False,wall_s=time.monotonic()-start,rows=done))
