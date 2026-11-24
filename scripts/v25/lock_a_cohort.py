"""Immutable metadata-only Phase A cohort; no waveform or metric access."""
from collections import Counter
from datetime import datetime, timezone
import csv
import hashlib
import json
from pathlib import Path


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    output = Path('outputs/v25/cohorts/a_train64.json')
    assert not output.exists(), 'Never silently replace a locked cohort'
    pp = Path('outputs/v25/cohorts/train_pool.json'); pool = json.loads(pp.read_text())
    sp = Path('outputs/v25/jobs/train-c-batch-r3/collected/train-stage/result.json')
    stage = json.loads(sp.read_text()); assert stage['pool_sha256'] == sha(pp)
    lp = Path('outputs/v25/jobs/t6-vocals-train198-r1/collected/v25-vocals/vocal_labels.csv')
    assert sha(lp) == json.loads(lp.with_name('result.json').read_text())['labels_sha256']
    clean = {r['source_id']:r for r in stage['rows'] if r['eligible_for_cohort']}
    labels = list(csv.DictReader(lp.open()))
    assert all(clean[r['source_id']]['C_sha256'] == r['clean_sha256'] for r in labels)
    kp = Path('outputs/v25/cohorts/k1_train12.json'); tp = Path('outputs/v25/cohorts/t5_train40.json')
    extra = set(json.loads(kp.read_text())['source_ids']) | {r['source_id'] for r in json.loads(tp.read_text())['items']}
    excluded = set(pool['excluded_source_ids']) | extra
    groups = ['EQ','Dynamics','Reverb','Amplitude','Stereo']
    targets = {'vocal':[7,7,6,6,6], 'no_vocal':[6,6,7,7,6]}
    def rank(kind,value): return hashlib.sha256(f'20261115:A:{kind}:{value}'.encode()).hexdigest()
    rows = []
    for label in targets:
        allowed = {r['source_id'] for r in labels if r['vocal_class'] == label} - excluded
        candidates = {g:[] for g in groups}
        for row in pool['rows']:
            if row['source_id'] in allowed and row['group'] in groups and int(row['id'].rsplit('deg',1)[1]) <= 4:
                candidates[row['group']].append(row)
        slots = [(g,i) for g,n in zip(groups,targets[label]) for i in range(n)]
        slots.sort(key=lambda s:rank('slot',str((label,s))))
        options = {slot:sorted(candidates[slot[0]],key=lambda r:rank(str(slot),r['id'])) for slot in slots}
        assigned = {}; chosen = {}
        def match(slot, seen):
            for row in options[slot]:
                sid = row['source_id']
                if sid in seen: continue
                seen.add(sid)
                if sid not in assigned or match(assigned[sid],seen):
                    assigned[sid] = slot; chosen[slot] = row
                    return True
            return False
        for slot in slots: assert match(slot,set()), f'Insufficient metadata for {label}/{slot}'
        for slot in slots:
            row = chosen[slot]; c = clean[row['source_id']]
            rows.append(dict(row,vocal_class=label,C_file=c['C_file'],C_sha256=c['C_sha256']))
    assert len(rows) == len({r['source_id'] for r in rows}) == 64
    assert all(int(r['id'].rsplit('deg',1)[1]) <= 4 for r in rows)
    assert all(r['official_split']=='train' and r['source_id'] not in excluded for r in rows)
    counts = dict(Counter(r['group'] for r in rows))
    result = dict(status='LOCKED_A_TRAIN64',created_utc=datetime.now(timezone.utc).isoformat(),
        seed=20261115,dataset_revision=pool['dataset_revision'],pool_sha256=sha(pp),
        clean_stage_sha256=sha(sp),labels_sha256=sha(lp),k1_sha256=sha(kp),t5_sha256=sha(tp),
        selection='Deterministic SHA256-ranked bipartite matching by vocal class and single-degradation group; no outcomes',
        source_ids=[r['source_id'] for r in rows],rows=rows,group_counts=counts,
        vocal_counts=dict(Counter(r['vocal_class'] for r in rows)),extra_excluded_sources=sorted(extra),
        inherited_excluded_sources=pool['excluded_sources'],metric_calls=0,audio_accessed=False)
    output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(dict(path=str(output),sha256=sha(output),sources=64,groups=counts,vocals=result['vocal_counts'])))


if __name__ == '__main__': main()
