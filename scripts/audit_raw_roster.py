"""Audit complete archive folder roster, including folders absent from split files."""
import csv,json,time
from pathlib import Path
from remotezip import RemoteZip

out=Path('results/v2/song-ids-20261102');start=time.perf_counter();top=set();plain=set()
for i in range(1,7):
    z=RemoteZip(f'https://huggingface.co/datasets/yongyizang/RawStems/resolve/df8b2289f38a82c37a7ca04944fc2deaf52fb62e/RawStems_{i}.zip',timeout=45)
    names=z.namelist();z.close()
    for n in names:
        if n.endswith(('.flac','.wav')):
            p=Path(n).parts[0];top.add(p)
            if '|' not in p:plain.add(p)
rows=list(csv.DictReader((out/'rawstems_vocal_tracks.csv').open()));vocal={r['song_id'] for r in rows}
train={Path(x).name for x in (out/'official/Voc_train.txt').read_text().splitlines()};test={Path(x).name for x in (out/'official/Voc_test.txt').read_text().splitlines()}
result={'all_audio_top_directories':len(top),'names_without_artist_title_separator':sorted(plain),'vocal_archive_song_ids':len(vocal),
'official_train_ids_found_in_vocal_archive':len(train&vocal),'official_test_ids_found_in_vocal_archive':len(test&vocal),
'official_roster_missing_from_vocal_archive':sorted((train|test)-vocal),'archive_vocal_ids_not_in_official_roster':sorted(vocal-(train|test)),
'elapsed_seconds':time.perf_counter()-start,'command':'python scripts/audit_raw_roster.py'}
(out/'roster_completeness.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps(result,ensure_ascii=False))
