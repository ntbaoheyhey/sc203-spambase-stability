"""Resolve licensed MedleyDB subsets using official track lists, not every YAML."""
import csv,json,time
from pathlib import Path
import requests

out=Path('results/v2/source-catalog-20261102');start=time.perf_counter();inventory=json.loads((out/'public_metadata_inventory.json').read_text())
rows=list(csv.DictReader((out/'vocal_song_catalog.csv').open()));metadata={r['song_id']:r for r in rows if r['dataset']=='MedleyDB_metadata'};counts={};usable=[]
for subset in ['v1','v2','extra','bach10']:
    url='https://raw.githubusercontent.com/marl/medleydb/'+inventory['medleydb']['revision']+'/medleydb/resources/tracklist_'+subset+'.txt'
    r=requests.get(url,timeout=30);r.raise_for_status();(out/('medley_'+subset+'.txt')).write_bytes(r.content);songs=set(r.text.splitlines())
    voice=[song for song in sorted(songs) if song in metadata and metadata[song]['vocal_metadata']=='True']
    counts[subset]={'official_songs':len(songs),'vocal_metadata_songs':len(voice),'source_url':url}
    usable.extend({'dataset':'MedleyDB','subset':subset,'song_id':song,'vocal_metadata':song in voice,'source_url':url} for song in sorted(songs))
f=(out/'medley_official_subset_ids.csv').open('w',newline='');w=csv.DictWriter(f,list(usable[0]));w.writeheader();w.writerows(usable);f.close()
counts['MoisesDB']={'paper_published_songs':240,'benchmark_verified_vocal_song_ids':len(list(csv.DictReader((out/'moises_vocal_ids.csv').open()))),'note':'Five tracks absent from this benchmark: do not infer every published track was audited.'}
counts['elapsed_seconds']=time.perf_counter()-start;counts['command']='python scripts/refine_source_catalog.py';(out/'refined_counts.json').write_text(json.dumps(counts,indent=2)+'\n');print(json.dumps(counts,indent=2))
