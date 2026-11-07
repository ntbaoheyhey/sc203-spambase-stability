"""Verify a sealed half-cohort independently of later transfers."""
import argparse,hashlib
from pathlib import Path
from sonic_refine.common import read_json,read_jsonl,write_json,sha,digest,now
from sonic_v8.audio_io import inspect_audio
OUT=Path('outputs/v8_20261107T051659Z')
def main(index):
    assert index in [1,2] and not Path('STOP').exists()
    rows=read_jsonl(OUT/'r2-manifest.jsonl')[(index-1)*237:index*237]
    missing=[r['id'] for r in rows if not (OUT/'inputs/audio'/r['id']/'audio.json').exists()]
    if missing:
        print({'shard':index,'verified_receipts':237-len(missing),'expected':237})
        return
    files={};formats={};sources=set();native_targets=set()
    for r in rows:
        folder=OUT/'inputs/audio'/r['id'];receipt=read_json(folder/'audio.json')
        assert receipt['row_sha256']==digest(r) and receipt['status']=='verified_unscored'
        sources.add(r['source_id'])
        for name,h in receipt['files'].items():
            p=folder/name;assert sha(p)==h
            audio,info=inspect_audio(p)
            assert hashlib.sha256(audio.tobytes()).hexdigest()==receipt['pcm_sha256'][name]
            files['audio/'+r['id']+'/'+name]=h
            formats['audio/'+r['id']+'/'+name]=info
            if name=='target.flac':
                assert info['native_pcm_sha256'] not in native_targets,'Duplicate native target within shard'
                native_targets.add(info['native_pcm_sha256'])
    assert len(sources)==237
    p=OUT/f'inputs/verification-s{index}.json'
    if not p.exists():write_json(p,{'utc':now(),'status':'verified','manifest_sha256':sha(OUT/'r2-manifest.jsonl'),'shard':index,'files':files,'formats':formats,'unique_sources':len(sources),'new_metrics_computed':False})
    else:assert read_json(p)['files']==files
    print({'shard':index,'status':'verified','mono_files':sum(v['native_channels']==1 for v in formats.values())})
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--index',type=int,required=True);a=p.parse_args();main(a.index)
