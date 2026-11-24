"""Metadata-only 40-source stratification; never reads scores or audio."""
import collections
import hashlib
import json
from pathlib import Path

BASE=Path('outputs/v16_20261108T162135Z')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    path=BASE/'v20b/data/dev.json'; dev=json.loads(path.read_text())
    rows=dev['rows']; assert len(rows)==336 and all(r['official_split']=='train' for r in rows)
    grouped=collections.defaultdict(list)
    for row in rows: grouped[row['source_id']].append(row)
    assert len(grouped)==48 and all(len(v)==7 for v in grouped.values())
    labels={s:set(a for r in rr for a in r['specifics']) for s,rr in grouped.items()}
    attrs=sorted(set.union(*labels.values())); assert len(attrs)==19
    selected=set(grouped)
    # Delete four from each fixed 24-source half, balancing multilabel source counts.
    trace=[]
    for role in ('dev-1','dev-2'):
        pool={s for s in selected if grouped[s][0]['role']==role}
        full={a:sum(a in labels[s] for s in pool) for a in attrs}
        for n in range(24,20,-1):
            def cost(s):
                kept=pool-{s}
                counts={a:sum(a in labels[t] for t in kept) for a in attrs}
                loss=sum(((counts[a]-full[a]*(n-1)/24)/max(1,full[a]))**2 for a in attrs)
                return (sum(v==0 for v in counts.values()),loss,hashlib.sha256(('20261110:'+s).encode()).hexdigest())
            removed=min(pool,key=cost); trace.append(dict(role=role,removed=removed,cost=cost(removed)))
            pool.remove(removed);selected.remove(removed)
    chosen=[r for r in rows if r['source_id'] in selected]
    coverage={a:sum(a in labels[s] for s in selected) for a in attrs}
    assert len(chosen)==280 and len(selected)==40 and min(coverage.values())>0
    output=BASE/'v20c/ablation-manifest.json';assert not output.exists()
    result=dict(seed=20261110,selection='metadata-only sequential multilabel stratification, 20 sources per dev half',
        parent=dict(path=str(path),sha256=sha(path)),dataset_revision=dev['dataset_revision'],
        sources=sorted(selected),rows=chosen,source_coverage=coverage,selection_trace=trace,
        metric_calls=0,audio_accessed=False,official_split='train')
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(path=str(output),sha256=sha(output),sources=40,samples=280,coverage=coverage)))

if __name__=='__main__': main()
