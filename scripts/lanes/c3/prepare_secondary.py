"""Select/hash existing TRAIN rows; all scientific arithmetic stays on Kaggle."""
import base64
import gzip
import hashlib
import json
from pathlib import Path
from guard_c3 import ROOT,guard
from prepare_initial import make
from prepare_primary import PINS,read,result,IDENTITY


def block(job,label,study):
    target,manifest=result(job);rows=[];ids=[]
    for pin in manifest['inputs']:
        if '-score/result.json' not in pin['ref']:continue
        score=json.loads(read(pin['ref'],pin['sha256']))
        if study=='h2q' and score['length_label']!=label:continue
        assert score['official_split']=='train'
        ids.extend(score['source_ids'])
        if study=='h7':
            assert score['coverage_complete'] and not score['missing']
            rows.extend(dict(source_id=r['source_id'],scores=r['scores']) for r in score['rows'])
            continue
        arms={'Z1','Z0','R1','R0'} if study=='h4' else {'S_off','S_on'}
        for item in score['files']:
            if not item['path'].startswith('rows/'):continue
            ref=str(Path(pin['ref']).parent/item['path'])
            for line in read(ref,item['sha256']).splitlines():
                r=json.loads(line)
                if r['arm'] in arms and r['region'] in ['head','tail','whole']:
                    rows.append({k:r[k] for k in (*IDENTITY,'pq','visqol','mel_ssim','kl') if k in r})
    assert len(ids)==len(set(ids))==len(target['source_ids']) and set(ids)==set(target['source_ids'])
    keys=['source_ids','seed','bootstrap_draws','contrasts']
    keys+=['per_arm'] if study=='h7' else ['decisions','verdict']
    out=dict(label=label,expected={k:target[k] for k in keys},rows=rows)
    if study=='h7':
        ref='outputs/v25/jobs/'+job+'/collected/h7-aggregate/concordance.json'
        pin=next(x for x in target['files'] if x['path']=='concordance.json')
        out['concordance']=json.loads(read(ref,pin['sha256']))
        ref='outputs/lanes/c3/jobs/c3-primary-r1/collected/c3-primary/result.json'
        proof=json.loads(read('outputs/lanes/c3/provenance/primary_verified.json'))
        out['primary_verified']=json.loads(read(ref,proof['result_sha256']))['h1']['comparisons']
    return out


def main():
    guard()
    for study in ['h3','h4','h7','h2q']:
        PINS.clear()
        if study=='h3':blocks=[block('v30-h3-'+model+'-aggregate-r1',model,study) for model in ['audiosr','resemble']]
        elif study=='h4':blocks=[block('v30-h4-aggregate-r1','factorial',study)]
        elif study=='h7':blocks=[block('v30-h7-aggregate-r1','secondary',study)]
        else:blocks=[block('v30-h2-length-aggregate-r1',length,study) for length in ['10','20','20.1','25','29.9','30']]
        prereg='docs/v30/prereg/'+('H2' if study=='h2q' else study.upper())+'.md';read(prereg);read('docs/lanes/c3/CLEAN_ROOM.md')
        raw=json.dumps(dict(study=study,blocks=blocks),separators=(',',':'),allow_nan=False).encode()
        packed=gzip.compress(raw,mtime=0)
        refs=['src/lanes/c3/independent_stats.py','src/lanes/c3/verify_secondary.py']
        code='\n'.join((ROOT/p).read_text() for p in refs)+'\nimport base64,gzip\n'
        code+='payload_bytes=gzip.decompress(base64.b85decode('+repr(base64.b85encode(packed).decode())+'))\n'
        code+='assert hashlib.sha256(payload_bytes).hexdigest()=='+repr(hashlib.sha256(raw).hexdigest())+'\n'
        code+='run_secondary(json.loads(payload_bytes))\n'
        make('c3-secondary-'+study+'-r1','vanthinhh',code,'c3-secondary',inputs=sorted(PINS),
             source_files=refs+['scripts/lanes/c3/prepare_secondary.py'],priority=3)


if __name__=='__main__':main()
