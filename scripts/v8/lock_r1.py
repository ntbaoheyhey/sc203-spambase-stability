"""Cross-check repeated paper values and lock R1 before GPU."""
import math,re
from pathlib import Path
from sonic_refine.common import read_json,write_json,sha,now,digest
OUT=Path('outputs/v8_20261107T051659Z')
if Path('STOP').exists():raise SystemExit('STOP')
if (OUT/'r1-lock.json').exists():raise SystemExit('R1 already locked; preserve it')
nums=read_json(OUT/'paper-numbers.json'); checks=[];tables={}
for table,page,n,width in [('table8',21,10,4),('table9',22,9,4),('table10',23,12,3)]:
    p=OUT/f'sources/paper-page-{page:02}.txt';rows=[]
    for line in p.read_text().splitlines():
        if line.strip().startswith(('SonicMaster','-w')):
            values=re.findall(r'\d+\.\d+',line)
            if len(values)<n:continue
            values=[float(v[:v.index('.')+1+(3 if table=='table9' and i==6 else width)]) for i,v in enumerate(values[:n])]
            label=re.split(r'\d+\.\d+',line)[0].strip();rows.append({'label':label,'values':values})
    assert len(rows)>=14
    tables[table]={'page':page,'text_sha256':sha(p),'rows':rows,'status':'transcribed_from_pdf_text_pending_full_visual_check'}
    ref=rows[0]['values']
    if table=='table8':expected=[v['baseline'] for v in nums['table1'].values()]
    elif table=='table9':expected=[nums['table2'][k]['baseline'] for k in 'small big mix real comp punch clip volume stereo'.split()]
    else:expected=[nums['table3'][g][k]['baseline'] for g in ['single','multi','all'] for k in ['fad_original','kl','mel_ssim','pq']]
    # JSON dictionary order is canonical alphabetical; use printed EQ order.
    if table=='table8':expected=[nums['table1'][k]['baseline'] for k in 'clarity boom airy bright dark mud warm vocal mic xband'.split()]
    assert ref==expected,(table,ref,expected)
    checks.append({'table':table,'page':page,'verified_cells':len(ref),'expected':expected,'observed':ref})
write_json(OUT/'appendix-paper-tables.json',tables)
receipt={'utc':now(),'status':'verified','new_metrics':False,'waveform_check':'N/A: R1 performs no inference or metrics',
         'checked_values':sum(x['verified_cells'] for x in checks),'main_input_baseline_cells':62,'required_5pct':math.ceil(.05*62),
         'method':'Compare main-table transcription visually checked on pages 7/8 to independently extracted repeated baselines in appendix pages 21/22/23',
         'checks':checks,'metric_synthetic_test':str(OUT/'metric-tests.log'),'metric_synthetic_test_sha256':sha(OUT/'metric-tests.log')}
write_json(OUT/'r1-independent-check.json',receipt)
prereg=Path('docs/v8/PREREG_v8.md');checksum=sha(prereg)
Path('docs/v8/PREREG_v8.sha256').write_text(checksum+'  docs/v8/PREREG_v8.md\n')
files=[prereg,Path('docs/v8/REPRO_MATRIX.md'),OUT/'selection.json',OUT/'r2-manifest.jsonl',OUT/'r2-projection.json',OUT/'paper-numbers.json',OUT/'appendix-paper-tables.json',OUT/'r1-independent-check.json']
files+=list(Path('src/sonic_v8').glob('*.py'))
write_json(OUT/'r1-lock.json',{'utc':now(),'status':'verified_R1','prereg_sha256':checksum,'files':{str(p):sha(p) for p in files},'gpu_charged_t4_hours':read_json(OUT/'budget-ledger.json')['charged_t4_hours']})
print({'prereg_sha256':checksum,'lock_sha256':sha(OUT/'r1-lock.json'),'verified_paper_cells':31})
