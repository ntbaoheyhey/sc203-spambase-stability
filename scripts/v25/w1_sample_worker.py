"""Kaggle CPU only: immutable stratified source sample, independent of outcomes."""
from collections import Counter
import csv,hashlib,json,time
from pathlib import Path


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def rank(namespace,value):return hashlib.sha256(('20261113:W1:'+namespace+':'+str(value)).encode()).hexdigest()
def write_csv(path,rows):
    with Path(path).open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)


def main(spec):
    assert Path('/kaggle/input').exists();begin=time.perf_counter()
    for name,pin in spec['inputs'].items():assert sha(name)==pin
    items=list(csv.DictReader(Path('test_items_7000.csv').open()))
    labels={r['source_id']:r for r in csv.DictReader(Path('vocal_labels.csv').open()) if r['split']=='test'}
    clean={r['source_id']:r for r in json.loads(Path('source_audio_1000.json').read_text())['sources']}
    assert len(items)==7000 and len(labels)==len(clean)==1000
    assert len({r['sample_id'] for r in items})==7000
    for sid,row in labels.items():assert row['clean_sha256']==clean[sid]['sha256']
    groups=['EQ-single','Dynamics-single','Reverb-single','Amplitude-single','Stereo-single','Multi']
    classes=['vocal','no_vocal'];eligible=[]
    for item in items:
        lab=labels[item['source_id']]
        if lab['vocal_class'] not in classes:continue
        assert item['input_group'] in groups
        eligible.append(dict(item,vocal_class=lab['vocal_class'],cell=item['input_group']+'/'+lab['vocal_class']))
    slots=[(g,c,i) for g in groups for c in classes for i in range(16)]
    slots.sort(key=lambda slot:rank('slot',slot));options={}
    for slot in slots:
        options[slot]=sorted([r for r in eligible if r['input_group']==slot[0] and r['vocal_class']==slot[1]],key=lambda r:rank(str(slot),r['sample_id']))
    assigned={};chosen={}
    def match(slot,seen):
        for row in options[slot]:
            sid=row['source_id']
            if sid in seen:continue
            seen.add(sid)
            if sid not in assigned or match(assigned[sid],seen):
                assigned[sid]=slot;chosen[slot]=row;return True
        return False
    for slot in slots:match(slot,set())
    initial_missing=[slot for slot in slots if slot not in chosen]
    for tier in ['other_class_same_group','Multi']:
        for slot in slots:
            if slot in chosen:continue
            if tier=='other_class_same_group':
                extra=[r for r in eligible if r['input_group']==slot[0] and r['vocal_class']!=slot[1]]
            else:
                extra=[r for r in eligible if r['input_group']=='Multi']
            existing={r['sample_id'] for r in options[slot]}
            options[slot]+=[r for r in sorted(extra,key=lambda r:rank(tier+str(slot),r['sample_id'])) if r['sample_id'] not in existing]
            match(slot,set())
    assert len(chosen)==192,'Cannot fill the preregistered sample even with fallback; do not alter cohort silently'
    rows=[]
    for slot in sorted(slots):
        row=dict(chosen[slot]);c=clean[row['source_id']];lab=labels[row['source_id']]
        row.update(target_cell=slot[0]+'/'+slot[1],fallback=row['cell']!=slot[0]+'/'+slot[1],
            clean_ref=c['ref'],clean_file=c['file'],clean_sha256=c['sha256'],
            stems_ref=lab['job_ref'],stems_file=lab['stems_file'],stems_sha256=lab['stems_sha256'])
        rows.append(row)
    assert len({r['source_id'] for r in rows})==192
    repeats=[]
    for cls in classes:
        candidates=sorted([r for r in rows if r['vocal_class']==cls],key=lambda r:rank('repeat',r['sample_id']))[:8]
        assert len(candidates)==8
        for row in candidates:repeats.append(dict(repeat_id='hidden-repeat-'+str(len(repeats)+1).zfill(2),sample_id=row['sample_id'],source_id=row['source_id'],vocal_class=cls,cell=row['cell']))
    out=Path('w1-sample');out.mkdir()
    write_csv(out/'sample_192.csv',rows);write_csv(out/'repeats_16.csv',repeats)
    result=dict(status='COMPLETE_W1_SAMPLE_ONLY_AUDIO_PENDING',n_sources=192,n_items=192,n_hidden_repeats=16,
        sample_sha256=sha(out/'sample_192.csv'),repeats_sha256=sha(out/'repeats_16.csv'),
        cell_counts=dict(Counter(r['cell'] for r in rows)),initial_unfilled_slots=initial_missing,
        fallback_rows=[dict(sample_id=r['sample_id'],target_cell=r['target_cell'],actual_cell=r['cell']) for r in rows if r['fallback']],
        inputs=spec['inputs'],seed=20261113,selection='SHA-ranked augmenting-path matching; source unique; no outcomes',
        wall_s=time.perf_counter()-begin,gpu_h=0,model_calls=0,metric_calls=0,audio_accessed=False)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
