"""Read-only checks of preserved pilot files and descriptive statistics. No model execution."""
from pathlib import Path
import hashlib,json,math,statistics
ROOT=Path(__file__).resolve().parents[1]
def verify():
    files=json.loads((ROOT/'results/review/preserved_pilot_files.json').read_text())
    for name,record in files.items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==record['sha256'],name
    summaries={}
    for split,n,methods in [('pilot_validation',12,5),('pilot_test',8,6)]:
        rows=[json.loads(x) for x in (ROOT/'results'/split/'scores.jsonl').read_text().splitlines()]
        lookup={(r['clip_id'],r['method']):r for r in rows}
        assert len(rows)==n*methods and len(lookup)==len(rows)
        full=[r for r in rows if r['method']=='full']
        assert len(full)==n
        diffs=[r['si_sdr_db']-lookup[(r['clip_id'],'base')]['si_sdr_db'] for r in full]
        summaries[split]={'mean_full_minus_base_db':statistics.mean(diffs),'positive_clips':sum(v>0 for v in diffs),'n':n,'worst_clip':full[min(range(n),key=lambda i:diffs[i])]['clip_id'],'minimum_delta_db':min(diffs)}
    assert math.isclose(summaries['pilot_validation']['mean_full_minus_base_db'],-1.3005343567839485,abs_tol=1e-12)
    assert summaries['pilot_validation']['positive_clips']==4
    assert math.isclose(summaries['pilot_test']['mean_full_minus_base_db'],0.13599483531113454,abs_tol=1e-12)
    metadata=json.loads((ROOT/'demo/stems/run.json').read_text())
    assert not Path(metadata['input']).is_absolute() and (ROOT/metadata['input']).is_file()
    print(json.dumps({'preserved_files':len(files),'statistics':summaries},indent=2))
if __name__=='__main__':verify()
