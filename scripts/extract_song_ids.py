"""Audit official identity metadata. Never infer a song from an audio hash."""
import csv
import hashlib
import json
import time
from collections import Counter
from pathlib import Path
import requests
from remotezip import RemoteZip

OUT=Path('results/v2/song-ids-20261102')
RAW_REV='df8b2289f38a82c37a7ca04944fc2deaf52fb62e'
BENCH_REV='1b7087548d99cda8cec39be8525532bf67cce2af'
TEST_REV='03537c31013126c7f6426f2966a4e9edc66c6ecc'
KIT_REV='70b715d9f543993d458a6f5fa1600c8b9b2b1c35'


def fetch(url,name):
    r=requests.get(url,timeout=45);r.raise_for_status();p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(r.content)
    return {'url':url,'path':p.as_posix(),'sha256':hashlib.sha256(r.content).hexdigest(),'bytes':len(r.content)}


def csv_write(path,rows):
    f=path.open('w',newline='');w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows);f.close()


def main():
    OUT.mkdir(parents=True,exist_ok=False);start=time.perf_counter();sources=[];mapping=[]
    for split in ['train','test']:
        url=f'https://raw.githubusercontent.com/yongyizang/MSRKit/{KIT_REV}/data/data_split/Voc_{split}.txt'
        sources.append(fetch(url,f'official/Voc_{split}.txt'))
    train={Path(s).name for s in (OUT/'official/Voc_train.txt').read_text().splitlines() if s.strip()}
    test={Path(s).name for s in (OUT/'official/Voc_test.txt').read_text().splitlines() if s.strip()}
    raw_members=[];all_raw_songs=set();vocal_songs=set()
    for i in range(1,7):
        filename=f'RawStems_{i}.zip';url=f'https://huggingface.co/datasets/yongyizang/RawStems/resolve/{RAW_REV}/{filename}'
        archive=RemoteZip(url,timeout=45)
        try:names=archive.namelist()
        finally:archive.close()
        for member in names:
            parts=Path(member).parts
            if not member.lower().endswith(('.flac','.wav')):continue
            named=[part for part in parts if '|' in part]
            if len(named)!=1:continue
            song=named[0];all_raw_songs.add(song)
            if 'Voc' not in parts:continue
            vocal_songs.add(song)
            split='official_train' if song in train else ('official_test' if song in test else 'unassigned')
            raw_members.append({'archive':filename,'member':member,'song_id':song,'official_split':split,'source_url':url})
            mapping.append({'dataset':'RawStems','split':split,'clip_id':filename+':'+member,'song_id':song,
                'verified':True,'official_clip_label':'','basis':'original_artist_title_directory','source_url':url,'unit':'raw_vocal_track_not_10s_clip'})
        print(filename,'vocal_tracks',len(raw_members),'vocal_songs',len(vocal_songs),flush=True)
    csv_write(OUT/'rawstems_vocal_tracks.csv',raw_members)
    benchurl=f'https://huggingface.co/datasets/yongyizang/MSRBench/resolve/{BENCH_REV}/Vocals.zip'
    archive=RemoteZip(benchurl,timeout=45)
    try:names=archive.namelist()
    finally:archive.close()
    targets={Path(n).stem for n in names if '/target/' in n and n.endswith('.flac')}
    bench_rows=[]
    for name in names:
        if '/mixture/' not in name or not name.endswith('.flac'):continue
        label,dt=Path(name).stem.rsplit('_DT',1)
        if label not in targets:continue
        row={'dataset':'MSRBench','split':'validation','clip_id':Path(name).stem,'song_id':'','verified':False,
            'official_clip_label':label,'basis':'README_song_id_is_250_song_clips_no_original_song_mapping','source_url':benchurl,'unit':'10s_clip_condition'}
        mapping.append(row);bench_rows.append(row)
    metaurl=f'https://huggingface.co/datasets/MSRChallenge/2025TestSet/resolve/{TEST_REV}/metadata.jsonl'
    sources.append(fetch(metaurl,'official/challenge_metadata.jsonl'))
    challenge=[json.loads(s) for s in (OUT/'official/challenge_metadata.jsonl').read_text().splitlines()]
    vocal=[r for r in challenge if r['instrument']=='Vocals' and r['has_target']]
    for row in vocal:
        mapping.append({'dataset':'2025TestSet','split':'test','clip_id':row['file_id'],'song_id':'','verified':False,
            'official_clip_label':row['file_id'],'basis':'file_id_not_song_id','source_url':metaurl,'unit':'10s_clip'})
    old=json.loads(Path('results/v2/feasibility-20261102/msr_test_set.zip.members.json').read_text())
    raw_test_clips=[n for n in old if '/Voc/mixture_' in n and n.endswith('.wav')]
    for name in raw_test_clips:
        mapping.append({'dataset':'RawStems_msr_test_set','split':'test','clip_id':name,'song_id':'','verified':False,
            'official_clip_label':Path(name).stem,'basis':'numbered_synthetic_pair_no_song_provenance','source_url':f'https://huggingface.co/datasets/yongyizang/RawStems/resolve/{RAW_REV}/msr_test_set.zip','unit':'synthetic_pair'})
    csv_write(OUT/'clip_to_song.csv',mapping)
    pilot=[]
    for split in ['validation','test']:
        for line in Path(f'results/pilot_{split}/manifest.jsonl').read_text().splitlines():
            r=json.loads(line);mapped=next(x for x in mapping if x['clip_id']==r['clip_id'] and x['dataset']==('MSRBench' if split=='validation' else '2025TestSet'))
            pilot.append(mapped)
    csv_write(OUT/'pilot_clip_to_song.csv',pilot)
    result={'command':'python scripts/extract_song_ids.py','elapsed_seconds':time.perf_counter()-start,'sources':sources,
        'rawstems_archives':6,'rawstems_song_directories':len(all_raw_songs),'rawstems_vocal_songs':len(vocal_songs),
        'rawstems_vocal_source_files':len(raw_members),'official_rawstems_train_vocal_songs':len(train),'official_rawstems_test_vocal_songs':len(test),
        'official_rawstems_overlap':sorted(train&test),'bench_paired_clip_conditions':len(bench_rows),'bench_source_clip_labels':len(targets),
        'challenge_vocals_by_subset':dict(Counter(r['subset'] for r in vocal)),'rawstems_synthetic_vocal_pairs':len(raw_test_clips),
        'pilot_song_identity_gate':'FAIL','pilot_verified_song_rows':sum(r['verified'] for r in pilot),
        'pilot_val_test_disjoint_songs':'UNVERIFIABLE_NOT_ZERO_OVERLAP','test_confirmation_authorized':False,
        'note':'RawStems folder IDs establish its source-file identities only; do not map benchmark numeric clips or infer pretraining independence.'}
    (OUT/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps(result,ensure_ascii=False),flush=True)


if __name__=='__main__':main()
