"""PQ/CLAP only after stored cheap G2 results survive the futility boundary."""
import json
from pathlib import Path
import shutil
import time
from dev_worker import imported_cache, BRANCHES
from metric_runtime import Metrics, write, sha
from dev_analysis import check_records, gate


def main(spec):
    start=time.monotonic();out=Path('learned-dev');out.mkdir(exist_ok=False)
    previous={}
    for p in Path('/kaggle/input').rglob('dev-results/*/result.json'):
        row=json.loads(p.read_text())
        # Only a complete G2 receipt has all nine branches.
        if set(row['scores'])==set(BRANCHES):
            assert row['sample_id'] not in previous
            previous[row['sample_id']]=(p.parent,row)
    rows=[previous[r['id']][1] for r in spec['rows']]
    check_records(rows,[r['id'] for r in spec['rows']])
    cheap=gate(rows)
    assert not cheap['futility'], 'Futility stop; no learned metric requests permitted'
    imported=imported_cache();engine=Metrics(spec)
    records=[]
    for row in spec['rows']:
        parent,record=previous[row['id']];folder=out/row['id'];folder.mkdir()
        for branch in (*BRANCHES,'clean'):
            path=parent/(branch+'.wav')
            assert sha(path)==record['audio_hashes'][branch]
            pq=engine.score(path,None,[],'pq') if branch!='clean' else None
            embedding=engine.score(path,None,[],'clap')
            if branch!='clean':record['scores'][branch]['pq']=pq
            record.setdefault('embeddings',{})[branch]=embedding
        write(folder/'result.json',record);records.append(record)
        print(json.dumps(dict(completed=len(records),expected=len(spec['rows']))),flush=True)
    result=gate(records,learned=True)
    result.update(rows=records,wall_s=time.monotonic()-start,imported_metric_results=imported)
    write(out/'result.json',result)
