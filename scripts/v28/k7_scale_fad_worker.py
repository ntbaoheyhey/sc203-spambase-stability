"""K7 uses unchanged paired-source pinned FAD; no surrogate covariance metric."""
from pathlib import Path
import hashlib
import json
import time
from k7_scale_contract import validate_contrast


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists()
    import numpy as np
    from threadpoolctl import threadpool_limits
    from heldout_scale_contract import heldout_fad_shard
    validate_contrast(spec['item'], spec['chosen'], spec['baseline'])
    assert len(spec['source_ids']) == len(set(spec['source_ids'])) == 56
    assert len(spec['selection_source_ids']) == len(set(spec['selection_source_ids'])) == 8
    assert not set(spec['source_ids']).intersection(spec['selection_source_ids'])
    assert 0 <= spec['part'] < 10 and spec['start'] == 1000*spec['part'] and spec['stop'] == spec['start']+1000
    assert spec['draws'] == 10000 and spec['seed'] == 20261117
    for path, key in [('pinned_fad.py', 'pinned_fad_sha256'), ('k7_scale_contract.py', 'contract_sha256'),
                      ('heldout_scale_contract.py', 'fad_helper_sha256')]: assert sha(path) == spec[key]
    from embedding_transport import decode_embeddings
    assert spec['embedding_payload']['shape'] == [2,3,56,512]
    assert spec['embedding_payload']['arm_order'] == ['C','candidate','baseline']
    embeddings = decode_embeddings(spec['embedding_payload'], spec['embeddings_sha256'])
    begin = time.perf_counter(); out = Path('k7-scale-fad'); out.mkdir()
    with threadpool_limits(limits=2): result = heldout_fad_shard(embeddings, spec['start'], spec['stop'])
    records = result.pop('records'); path = out/'draws.jsonl'
    with path.open('w') as stream:
        for row in records: stream.write(json.dumps(row, allow_nan=False)+'\n')
    keys = ['part', 'item', 'chosen', 'baseline', 'pilot_gate_sha256', 'source_ids', 'selection_source_ids',
            'cohort_sha256', 'evaluator_binding', 'embeddings_sha256', 'pinned_fad_sha256',
            'contract_sha256', 'fad_helper_sha256']
    result.update({k: spec[k] for k in keys}, status='COMPLETE_K7_SCALE_FAD_SHARD',
        numpy_version=np.__version__, draw_table_sha256=sha(path), wall_s=time.perf_counter()-begin,
        gpu_h=0, official_split='train', fresh_test_accessed=False, natural_contiguous_90s=False)
    (out/'result.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
