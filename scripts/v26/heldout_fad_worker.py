"""Ten paired-source shards on the 56 sources excluded from variant selection."""
from pathlib import Path
import hashlib,base64,json,time,zlib


def main(spec):
    assert Path('/kaggle/input').exists() and spec['item'] in ['k2','k3','k5','k6']
    import numpy as np
    from threadpoolctl import threadpool_limits
    from heldout_scale_contract import heldout_fad_shard
    assert len(spec['source_ids'])==len(set(spec['source_ids']))==56
    assert not set(spec['source_ids']).intersection(spec['selection_source_ids'])
    assert spec['start']==1000*spec['part'] and spec['stop']==spec['start']+1000
    assert 0<=spec['part']<10 and spec['draws']==10000 and spec['seed']==20261117
    assert hashlib.sha256(Path('pinned_fad.py').read_bytes()).hexdigest()==spec['pinned_fad_sha256']
    assert hashlib.sha256(Path('heldout_scale_contract.py').read_bytes()).hexdigest()==spec['contract_sha256']
    packed=spec['embedding_payload']
    assert packed['encoding']=='float32-le-zlib-base64-lossless' and packed['shape']==[2,3,56,512]
    assert packed['alignment_order']==['raw','aligned'] and packed['arm_order']==['C','candidate','baseline']
    values=np.frombuffer(zlib.decompress(base64.b64decode(packed['payload'])),dtype='<f4').reshape(packed['shape'])
    embeddings={key:{arm:values[i,j].tolist() for j,arm in enumerate(packed['arm_order'])} for i,key in enumerate(packed['alignment_order'])}
    encoded=json.dumps(embeddings,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
    assert hashlib.sha256(encoded).hexdigest()==spec['embeddings_sha256']
    out=Path('heldout-fad');out.mkdir();started=time.perf_counter()
    with threadpool_limits(limits=2):result=heldout_fad_shard(embeddings,spec['start'],spec['stop'])
    records=result.pop('records');path=out/'draws.jsonl'
    with path.open('w') as stream:
        for row in records:stream.write(json.dumps(row,allow_nan=False)+'\n')
    bindings={k:spec[k] for k in ['part','item','chosen','baseline','pilot_gate_sha256','source_ids','selection_source_ids',
        'cohort_sha256','evaluator_binding','embeddings_sha256','pinned_fad_sha256','contract_sha256']}
    result.update(bindings,status='COMPLETE_HELDOUT_SCALE_FAD_SHARD',numpy_version=np.__version__,
        draw_table_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),wall_s=time.perf_counter()-started,
        gpu_h=0,official_split='train',fresh_test_accessed=False)
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
