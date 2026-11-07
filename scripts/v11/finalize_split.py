"""Deterministic metadata stratification; preserve initial draft split receipt."""
from prepare_pilot import *
s = json.loads((OUT/'split-metadata.json').read_text())
rs = [r for r in s['rows'] if r['v11_split']!='quarantine_consumed']
n=len(rs); quotas=[int(.6*n),int(.2*n),n-int(.6*n)-int(.2*n)]; left=quotas.copy(); names=['train','val','test']
labels={r['source_id']:set(r['group'].split('+'))|{'specific:'+x for x in r['specifics']} for r in rs}
remaining={r['source_id']:r for r in rs}
totals=collections.Counter(x for v in labels.values() for x in v)
desired=[{a:count*q/n for a,count in totals.items()} for q in quotas]
while remaining:
 counts=collections.Counter(a for k in remaining for a in labels[k]); rare=min(counts,key=lambda a:(counts[a],a))
 candidates=sorted((k for k in remaining if rare in labels[k]),key=lambda k:hashlib.sha256((k+'sc203-v11').encode()).hexdigest())
 for k in candidates:
  dest=max((i for i in range(3) if left[i]>0),key=lambda i:(desired[i][rare],left[i],-i))
  remaining.pop(k)['v11_split']=names[dest];left[dest]-=1
  for a in labels[k]:desired[dest][a]-=1
assert left==[0,0,0]
s['counts']=dict(collections.Counter(r['v11_split'] for r in s['rows']))
s['rule']='iterative multilabel stratification, rarest label first, deterministic source SHA256(source_id+sc203-v11) order, largest label deficit then remaining quota then train/val/test; exact global floor60/floor20/residual20; consumed quarantine'
s['attribute_counts']={a:dict(collections.Counter(label for r in rs if r['v11_split']==a for label in labels[r['source_id']])) for a in names}
s['initial_draft_sha256']=sha(OUT/'split-metadata.json');s['prelock_correction']='1/2 CPU code corrections: floor per tiny label-combination caused test195; no metric viewed, use fixed global quotas; initial receipt preserved'
put(OUT/'split-final.json',s)
p=P('docs/v11/PREREG_v11.md');t=p.read_text().replace('SHA256(source_id + `sc203-v11`), xếp trong (group, sorted specifics), floor 60% train, floor 20% val, phần còn lại test.','Phân tầng multilabel iterative: nhãn là group tách dấu + và từng specifics; chọn nhãn hiếm nhất trong phần chưa gán, nguồn xếp SHA256(source_id + `sc203-v11`), gán split còn quota có thiếu hụt nhãn lớn nhất, hòa theo quota còn lại rồi train/val/test. Quota toàn cục floor 60% train, floor 20% val, phần còn lại test (S18/S19).').replace('`split-metadata.json` ghi toàn bộ','`split-final.json` ghi toàn bộ')
p.write_text(t)
print(s['counts'])
