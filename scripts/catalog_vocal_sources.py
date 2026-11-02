"""Count published vocal metadata; do not treat these as independent MSR test data."""
import concurrent.futures
import csv
import hashlib
import json
import time
from pathlib import Path
import requests
import yaml

OUT=Path('results/v2/source-catalog-20261102')


def read(task):
    dataset,url,path=task
    try:
        r=requests.get(url,timeout=35);r.raise_for_status();d=yaml.safe_load(r.text)
        stems=d.get('stems',{}) or {};labels=[];nraw=0
        for stem in stems.values():
            instrument=str(stem.get('instrument','')).lower()
            if any(term in instrument for term in ['singer','vocal','rap','choir','beatbox']):
                labels.append(instrument);nraw+=len(stem.get('raw',{}) or {})
        return {'dataset':dataset,'song_id':Path(path).name.removesuffix('_METADATA.yaml'),
            'title':d.get('title',''),'artist':d.get('artist',''),'dataset_version':d.get('dataset_version','UNSPECIFIED'),
            'vocal_metadata':bool(labels),'vocal_stem_count':len(labels),'vocal_raw_count':nraw,
            'vocal_labels':';'.join(sorted(set(labels))),'instrumental':d.get('instrumental',''),
            'source_url':url,'source_sha256':hashlib.sha256(r.content).hexdigest(),'fetch_status':200}
    except Exception as e:
        return {'dataset':dataset,'song_id':Path(path).stem,'source_url':url,'fetch_status':type(e).__name__}


def main():
    start=time.perf_counter();inventory=json.loads((OUT/'public_metadata_inventory.json').read_text());mus=json.loads((OUT/'musdb25_file_inventory.json').read_text());tasks=[]
    for path in inventory['medleydb']['files']:
        tasks.append(('MedleyDB_metadata','https://raw.githubusercontent.com/marl/medleydb/'+inventory['medleydb']['revision']+'/'+path,path))
    for path in mus['files']:
        if path.endswith('_METADATA.yaml'):
            tasks.append(('MUSDB25','https://huggingface.co/datasets/kwatcharasupat/musdb25/raw/'+mus['revision']+'/'+path,path))
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:rows=list(pool.map(read,tasks))
    f=(OUT/'vocal_song_catalog.csv').open('w',newline='');fields=sorted(set().union(*(r.keys() for r in rows)));w=csv.DictWriter(f,fields);w.writeheader();w.writerows(rows);f.close()
    summary={}
    for dataset in sorted({r['dataset'] for r in rows}):
        rr=[r for r in rows if r['dataset']==dataset];valid=[r for r in rr if r['fetch_status']==200]
        summary[dataset]={'metadata_files':len(rr),'successfully_read':len(valid),'vocal_label_songs':sum(r['vocal_metadata'] for r in valid),
            'vocal_raw_files':sum(r['vocal_raw_count'] for r in valid),'versions':{v:sum(r.get('dataset_version')==v for r in valid) for v in sorted({r['dataset_version'] for r in valid},key=str)},
            'count_unit':'metadata song with explicit vocal label; no activity or raw-audio dry provenance validation'}
    url='https://raw.githubusercontent.com/moises-ai/moises-db/'+inventory['moisesdb']['revision']+'/benchmark/oracle4.csv'
    response=requests.get(url,timeout=35);response.raise_for_status();(OUT/'moises_oracle_header.txt').write_text('\n'.join(response.text.splitlines()[:3])+'\n')
    benchmark_rows=list(csv.DictReader(response.text.splitlines()))
    vocal_ids=sorted({r['track_id'] for r in benchmark_rows if r['stem']=='vocals'})
    f=(OUT/'moises_vocal_ids.csv').open('w',newline='');w=csv.writer(f);w.writerow(['song_id','source_url','evidence']);w.writerows([i,url,'published benchmark has vocal target row'] for i in vocal_ids);f.close()
    summary['MoisesDB']={'published_songs':240,'benchmark_header':response.text.splitlines()[0],'benchmark_rows':len(response.text.splitlines())-1,'source_url':url,'audio_not_downloaded':True}
    summary['command']='python scripts/catalog_vocal_sources.py';summary['elapsed_seconds']=time.perf_counter()-start
    (OUT/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n');print(json.dumps(summary,ensure_ascii=False))


if __name__=='__main__':main()
