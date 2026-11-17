"""One of ten paired-source FAD shards; embeds verified metadata, never audio."""
from pathlib import Path
import hashlib
import base64
import json
import time
import zlib


def main(spec):
    assert Path('/kaggle/input').exists() and spec['item']=='k1plus'
    import numpy as np
    from threadpoolctl import threadpool_limits
    from scale_contract import fad_shard
    assert len(spec['source_ids'])==len(set(spec['source_ids']))==64
    assert spec['start']==1000*spec['part'] and spec['stop']==spec['start']+1000
    assert 0<=spec['part']<10 and spec['draws']==10000 and spec['seed']==20261117
    assert hashlib.sha256(Path('pinned_fad.py').read_bytes()).hexdigest()==spec['pinned_fad_sha256']
    assert hashlib.sha256(Path('scale_contract.py').read_bytes()).hexdigest()==spec['contract_sha256']
    packed=spec['embedding_payload']
    assert packed['encoding']=='float32-le-zlib-base64-lossless' and packed['shape']==[2,3,64,512]
    assert packed['alignment_order']==['raw','aligned'] and packed['arm_order']==['C','S_on','S_off']
    values=np.frombuffer(zlib.decompress(base64.b64decode(packed['payload'])),dtype='<f4').reshape(packed['shape'])
    embeddings={key:{arm:values[i,j].tolist() for j,arm in enumerate(packed['arm_order'])} for i,key in enumerate(packed['alignment_order'])}
    encoded=json.dumps(embeddings,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
    assert hashlib.sha256(encoded).hexdigest()==spec['embeddings_sha256']
    out=Path('scale-fad');out.mkdir();started=time.perf_counter()
    with threadpool_limits(limits=2):result=fad_shard(embeddings,spec['start'],spec['stop'])
    records=result.pop('records');path=out/'draws.jsonl'
    with path.open('w') as stream:
        for row in records:stream.write(json.dumps(row,allow_nan=False)+'\n')
    result.update(status='COMPLETE_K1PLUS_SCALE_FAD_SHARD',part=spec['part'],item='k1plus',
        cohort_sha256=spec['cohort_sha256'],source_ids=spec['source_ids'],
        evaluator_binding=spec['evaluator_binding'],embeddings_sha256=spec['embeddings_sha256'],
        pinned_fad_sha256=spec['pinned_fad_sha256'],contract_sha256=spec['contract_sha256'],
        numpy_version=np.__version__,draw_table_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        wall_s=time.perf_counter()-started,gpu_h=0,official_split='train',fresh_test_accessed=False)
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
