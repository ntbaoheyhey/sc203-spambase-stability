"""Run the frozen latent engine on previously staged gate inputs without scoring."""
import hashlib
import json
import shutil
import sys
from pathlib import Path


def main(spec,out):
    for name,body in spec.pop('files').items():
        path=Path(name);assert name.startswith('src/lanes/c3/latent/') and '..' not in path.parts
        path.parent.mkdir(exist_ok=True,parents=True);path.write_text(body)
    sys.path.insert(0,str(Path.cwd()))
    from src.lanes.c3.latent import worker
    from src.lanes.c3.latent.transport import validate_staged_record
    manifest=next((p for p in (Path.cwd().parent/'input').rglob('gate_stage/result.json')
                   if worker.sha(p)==spec['stage_hash']),None)
    if not manifest:raise FileNotFoundError('Pinned gate staging result')
    prior=json.loads(manifest.read_text())
    assert prior['split_lock']==spec['split_lock_sha256'] and prior['metric_calls']==0
    pins={r['row_id']:r['record_sha256'] for r in prior['items']}
    def staged(item,current):
        import numpy as np
        import soundfile as sf
        k=item['row_id'];src=manifest.parent/'items'/k
        record_path=src/'record.json';assert worker.sha(record_path)==pins[k]
        row=json.loads(record_path.read_text())
        validate_staged_record(row,item,current['split_lock_sha256'])
        dest=worker.OUT/'items'/k;dest.mkdir(parents=True,exist_ok=True)
        waves={};hashes={}
        for role in ('C','X'):
            path=src/(role+'.flac');digest=worker.sha(path)
            assert digest==row[role+'_flac_sha256']
            wave,rate=sf.read(path,dtype='float32',always_2d=True)
            assert rate==44100 and wave.shape==(1323000,2) and np.isfinite(wave).all()
            pcm=hashlib.sha256(wave.astype('<f4').tobytes()).hexdigest()
            assert pcm==row[role+'_pcm_float32_sha256']
            shutil.copyfile(path,dest/path.name)
            waves[role]=wave;hashes[role+'_flac_sha256']=digest;hashes[role+'_pcm_float32_sha256']=pcm
        return dest,waves,hashes
    worker.main(spec,stage_input=staged)
