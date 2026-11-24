"""Single diagnosed input recovery; public immutable byte ranges, no retries."""
import collections
import hashlib
import io
import json
from pathlib import Path
import shutil
import time
import urllib.request
import numpy as np
import pyarrow.parquet as pq
import soundfile as sf

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
    return h.hexdigest()

def write(path,value):
    with Path(path).open('x') as f:json.dump(value,f,indent=2,allow_nan=False)

class RemoteFile(io.RawIOBase):
    def __init__(self,url,log):
        self.url,self.log,self.pos=url,log,0
        data,headers=self.get(0,3);assert data==b'PAR1'
        self.size=int(headers['content-range'].split('/')[-1])
    def get(self,start,end):
        req=urllib.request.Request(self.url+'?sc203v20range='+str(start)+'-'+str(end),headers={'Range':f'bytes={start}-{end}'})
        with urllib.request.urlopen(req,timeout=120) as r:
            assert r.status==206 and r.headers['Content-Range'].startswith(f'bytes {start}-')
            data=r.read(end-start+2);headers={k.lower():v for k,v in r.headers.items()}
        assert len(data)==end-start+1
        self.log.append(dict(range=[start,end],bytes=len(data),http_status=206))
        return data,headers
    def readable(self):return True
    def seekable(self):return True
    def tell(self):return self.pos
    def seek(self,offset,whence=0):
        self.pos=offset if whence==0 else self.pos+offset if whence==1 else self.size+offset
        return self.pos
    def read(self,size=-1):
        size=min(self.size-self.pos,size if size>=0 else self.size)
        if size<=0:return b''
        data,_=self.get(self.pos,self.pos+size-1);self.pos+=size;return data

def main(spec):
    dest=Path('prepared-audio');dest.mkdir(exist_ok=False);done=[];log=[];started=time.monotonic()
    previous={}
    for p in Path('/kaggle/input').rglob('receipt.json'):
        row=json.loads(p.read_text())
        if 'hashes' in row and 'id' in row:previous[row['id']]=(p,row)
    todo=collections.defaultdict(list)
    result={}
    try:
        for row in spec['rows']:
            if row['id'] in previous:
                p,rec=previous[row['id']]
                assert rec['revision']==spec['dataset_revision'] and rec['role']==row['role']
                folder=dest/row['id'];folder.mkdir()
                for b,v in rec['hashes'].items():
                    assert b in (['X','C'] if row['role'].startswith('dev-') else ['X'])
                    source=p.parent/(b+'.wav');assert sha(source)==v['wav_sha256']
                    shutil.copyfile(source,folder/(b+'.wav'))
                write(folder/'receipt.json',rec);done.append(rec)
            else:todo[row['shard']].append(row)
        for shard,rows in sorted(todo.items()):
            url='https://huggingface.co/datasets/amaai-lab/SonicMasterDataset/resolve/'+spec['dataset_revision']+'/'+shard
            with RemoteFile(url,log) as remote:
                parquet=pq.ParquetFile(remote,pre_buffer=False);start=0
                for group in range(parquet.num_row_groups):
                    count=parquet.metadata.row_group(group).num_rows
                    wanted=[r for r in rows if start<=r['ordinal']<start+count]
                    if not wanted:start+=count;continue
                    metadata=parquet.read_row_group(group,columns=['id','meta'],use_threads=False)
                    waves={}
                    for col,b in [('input_flac','X'),('gt_flac','C')]:
                        needed=[r for r in wanted if b=='X' or r['role'].startswith('dev-')]
                        if not needed:continue
                        table=parquet.read_row_group(group,columns=[col],use_threads=False)
                        for row in needed:
                            cell=table.slice(row['ordinal']-start,1).to_pylist()[0][col]
                            body=cell['bytes'] if isinstance(cell,dict) else cell
                            waves[row['id'],b]=body
                        del table
                    for row in wanted:
                        item=metadata.slice(row['ordinal']-start,1).to_pylist()[0]
                        meta=json.loads(item['meta']) if isinstance(item['meta'],str) else item['meta']
                        assert item['id']==row['id'] and str(meta['source_id'])==row['source_id']
                        assert meta['split']==row['official_split'] and meta['prompt']==row['prompt']
                        assert meta['degradations_specifics']==row['specifics']
                        folder=dest/row['id'];folder.mkdir();hashes={}
                        for b in (['X','C'] if row['role'].startswith('dev-') else ['X']):
                            body=waves[row['id'],b]
                            wave,sr=sf.read(io.BytesIO(body),always_2d=True,dtype='float64')
                            assert sr==44100 and wave.shape==(1323000,2) and np.isfinite(wave).all()
                            path=folder/(b+'.wav');sf.write(path,wave,sr,subtype='PCM_16')
                            hashes[b]=dict(wav_sha256=sha(path),original_flac_sha256=hashlib.sha256(body).hexdigest())
                        rec=dict(id=row['id'],source_id=row['source_id'],role=row['role'],revision=spec['dataset_revision'],hashes=hashes,metric_calls=0)
                        write(folder/'receipt.json',rec);done.append(rec)
                        print(json.dumps(dict(completed=len(done),expected=len(spec['rows']),bytes=sum(r['bytes'] for r in log))),flush=True)
                    del waves,metadata
                    start+=count
            assert time.monotonic()-started<spec.get('worker_timeout_s',10000)
        assert len(done)==len(spec['rows'])
        result=dict(status='COMPLETE')
    except BaseException as e:
        result=dict(status='STOPPED',error_type=type(e).__name__,error=str(e),restart_allowed=False)
        raise
    finally:
        result.update(completed=len(done),expected=len(spec['rows']),rows=done,metric_calls=0,fresh_test_clean_accessed=False,wall_s=time.monotonic()-started,transfer_bytes=sum(r['bytes'] for r in log))
        write(dest/'result.json',result);write('transport.json',log)
