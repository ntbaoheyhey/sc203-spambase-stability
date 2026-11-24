"""Read-only diagnosis of blocked raw files; never modifies cohort or audio."""
from pathlib import Path
import soundfile as sf
from sonic_refine.common import read_jsonl,write_json,sha,now
OUT=Path('outputs/v8_20261107T051659Z');records=[]
for p in sorted((OUT/'inputs/audio').glob('*/fetch-error-2.json')):
    row=next(r for r in read_jsonl(OUT/'r2-manifest.jsonl') if r['id']==p.parent.name)
    files={}
    for f in p.parent.iterdir():
        if f.suffix in ['.flac','.part']:
            try:
                info=sf.info(f);files[f.name]={'sha256':sha(f),'sample_rate':info.samplerate,'channels':info.channels,'frames':info.frames,'subtype':info.subtype}
            except Exception as e:files[f.name]={'error_type':type(e).__name__}
    records.append({'id':row['id'],'source_id':row['source_id'],'files':files})
write_json(OUT/'input-diagnostic.json',{'utc':now(),'records':records,'metric_values_computed':False,'status':'blocked_raw_shape_mismatch'})
print(records)
