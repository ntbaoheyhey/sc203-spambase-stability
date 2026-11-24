"""Verified transcription of main tables; appendix rows retained from PDF text."""
from pathlib import Path
from sonic_refine.common import write_json,sha
OUT=Path('outputs/v8_20261107T051659Z')
attrs='clarity boom airy bright dark mud warm vocal mic xband small big mix real comp punch clip volume stereo'.split()
a=[.0238,.3601,.0049,.0143,.0893,.4560,.4345,.2525,.2393,.1782,.4457,.4243,.5045,.4639,.0496,.1200,5.122,.1813,.4183]
b=[.0114,.0834,.0019,.0059,.0058,.0388,.0617,.0576,.0088,.0358,.3663,.3726,.3935,.3109,.0193,.0871,1.506,.0468,.1058]
record={'source_sha256':sha(OUT/'sources/sonicmaster-published.pdf'),'pages':[7,8],
 'table1':{k:{'input':a[i],'baseline':b[i],'scale':1,'last_digit':.0001} for i,k in enumerate(attrs[:10])},
 'table2':{k:{'input':a[i],'baseline':b[i],'scale':1000 if k=='clip' else 1,'last_digit':.001 if k=='clip' else .0001} for i,k in enumerate(attrs) if i>=10},
 'table3':{}}
for group,inp,base in [('single',[.061,3.859,.838,7.321],[.069,.696,.624,7.743]),('multi',[.184,6.827,.696,6.632],[.082,1.145,.589,7.654]),('all',[.106,5.131,.777,7.026],[.073,.888,.609,7.705])]:
 record['table3'][group]={k:{'input':x,'baseline':y,'scale':1000 if k=='kl' else 1,'last_digit':.001} for k,x,y in zip(['fad_original','kl','mel_ssim','pq'],inp,base)}
write_json(OUT/'paper-numbers.json',record)
