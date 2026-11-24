"""Compute scalar summaries and the unchanged FAD bootstrap on the data-owning account."""
import hashlib
import json
from pathlib import Path
import time


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists() and spec['account'] == 'aajayagh'
    import numpy as np
    from threadpoolctl import threadpool_limits
    from pilot_aggregate import main as summarize
    from scale_contract import fad_shard
    from scale_finish_worker import main as finish
    started = time.perf_counter()
    assert sha('scale_contract.py') == spec['contract_sha256']
    assert sha('pinned_fad.py') == spec['pinned_fad_sha256']
    assert spec['analysis_regions'] == ['head','tail','whole']
    summarize(spec)
    ids = spec['analysis_source_ids']; assert len(ids) == len(set(ids)) == 64
    whole = {}; bindings = set()
    for pin in spec['parts']:
        hits = [p for p in Path('/kaggle/input').rglob('paired-score/result.json') if sha(p) == pin['sha256']]
        assert len(hits) == 1
        result = json.loads(hits[0].read_text()); base = hits[0].parent
        bindings.add(result['evaluator_binding'])
        for entry in result['files']:
            assert sha(base/entry['path']) == entry['sha256']
            if not entry['path'].startswith('embeddings/'): continue
            for line in (base/entry['path']).read_text().splitlines():
                row = json.loads(line)
                if row['region'] != 'whole' or row['arm'] not in ['C','S_on','S_off']: continue
                key = (row['source_id'], row['arm'], row['aligned'])
                assert key not in whole; whole[key] = row['embedding']
    assert len(bindings) == 1 and len(whole) == 64*3*2
    embedding = {key: {arm: [whole[sid,arm,aligned] for sid in ids] for arm in ['C','S_on','S_off']}
                 for key,aligned in [('raw',False),('aligned',True)]}
    encoded = json.dumps(embedding,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
    expected = dict(source_ids=ids,cohort_sha256=spec['cohort_sha256'],
                    evaluator_binding=next(iter(bindings)),embeddings_sha256=hashlib.sha256(encoded).hexdigest(),
                    pinned_fad_sha256=spec['pinned_fad_sha256'],contract_sha256=spec['contract_sha256'])
    desc = Path(spec['output_root'])
    payload = {'descriptive-result.json': (desc/'result.json').read_text(),
               'inference-runtime.json': (desc/'inference-runtime.json').read_text()}
    scalars = {key: {region: {} for region in ['tail','whole']} for key in ['raw','aligned']}
    for metric in ['pq','visqol','mel_ssim','kl']:
        for line in (desc/('contrasts-'+metric+'.jsonl')).read_text().splitlines():
            row = json.loads(line)
            if row['contrast'] != 'S_on-S_off' or row['region'] not in ['tail','whole']: continue
            if row['region'] == 'tail' and metric not in ['pq','visqol']: continue
            target = scalars['aligned' if row['aligned'] else 'raw'][row['region']]
            assert metric not in target; target[metric] = row
    payload['primary-scalars.json'] = json.dumps(scalars,sort_keys=True,allow_nan=False)
    root = Path('owner-aggregate'); root.mkdir()
    # Internal blocks preserve the already-tested index grid and merge contract.
    # No embedding transfer, new estimator, or new numerical fixture is introduced.
    with threadpool_limits(limits=2):
        for part in range(10):
            block_start = time.perf_counter()
            row = fad_shard(embedding,1000*part,1000*(part+1))
            records = row.pop('records')
            table = ''.join(json.dumps(r,allow_nan=False)+'\n' for r in records)
            row.update(expected,status='COMPLETE_K1PLUS_SCALE_FAD_SHARD',part=part,item='k1plus',
                       numpy_version=np.__version__,draw_table_sha256=hashlib.sha256(table.encode()).hexdigest(),
                       wall_s=time.perf_counter()-block_start,gpu_h=0,official_split='train',fresh_test_accessed=False)
            payload[f'fad-{part}-result.json'] = json.dumps(row,indent=2,allow_nan=False)+'\n'
            payload[f'fad-{part}-draws.jsonl'] = table
            (root/f'fad-{part}-result.json').write_text(payload[f'fad-{part}-result.json'])
            (root/f'fad-{part}-draws.jsonl').write_text(table)
            print('OWNER_FAD_BLOCK_COMPLETE',part,row['wall_s'],flush=True)
    for name,text in payload.items(): Path(name).write_text(text)
    finish(dict(item='k1plus',expected=expected,payload_hashes={n:sha(n) for n in payload},
                provenance=dict(owner='aajayagh',data_transfer=False,score_parts=spec['parts'],
                                parity_proof=spec['parity_proof'],score_bindings=spec['score_bindings'])))
    result = json.loads(Path('scale-finish/result.json').read_text())
    result.update(owner='aajayagh',embedding_transport=False,wall_s=time.perf_counter()-started,
                  files=[dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size)
                         for folder in [desc,root,Path('scale-finish')]
                         for p in sorted(folder.rglob('*')) if p.is_file()])
    (root/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
