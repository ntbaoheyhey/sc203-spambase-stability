"""Measure five new blend coordinates around DEV_FIT E3 PQ crossings."""
from pathlib import Path
import hashlib
import json
import time


def main(spec):
    import numpy as np
    import soundfile as sf
    from sonicmaster_cli_worker import mounted, sha
    root=Path('/')/'kaggle'/'input'
    if not root.is_dir() or spec['arm']!='MIDPOINTS':
        raise RuntimeError('Expected a private DEV_FIT render on Kaggle')
    started=time.monotonic()
    levels=spec['hundredths']
    if levels!=[5,15,25,35,45]:
        raise ValueError('Only the frozen midpoints are supported')
    out=Path('c4-v34');out.mkdir()
    results=[]
    for part in spec['parts']:
        rows=json.loads(Path(part['manifest']).read_text())['rows']
        source=mounted('c3-v33-latents/result.json', part['latent_sha']).parent
        if [r['pair_id'] for r in rows]!=part['ids'] or [r['source_id'] for r in rows]!=part['sources']:
            raise ValueError('Input source membership differs')
        for row in rows:
            waves={}
            for label in ('X','S'):
                pin=row['inputs'][label]
                path=source/Path(pin['path']).relative_to('c3-v33-latents')
                if sha(path)!=pin['sha256']:
                    raise ValueError('Input digest differs')
                value,rate=sf.read(path,dtype='float32',always_2d=True)
                if (rate!=44100 or value.shape!=(1323000,2) or not np.isfinite(value).all()
                        or sf.info(path).subtype!=pin['subtype']):
                    raise ValueError('Input geometry or samples differ')
                waves[label]=value[:1320960].astype(np.float64)
            folder=out/row['pair_id'];folder.mkdir()
            outputs={}
            for hundredths in levels:
                alpha=hundredths/100
                value=((1-alpha)*waves['S']+alpha*waves['X']).astype(np.float32)
                name=f'BLEND_A{hundredths:03}'
                path=folder/(name+'.wav')
                sf.write(path,value,44100,subtype='FLOAT')
                observed,rate=sf.read(path,dtype='float32',always_2d=True)
                if rate!=44100 or not np.array_equal(value,observed):
                    raise ValueError('FLOAT blend differs after export')
                outputs[name]=dict(path=path.as_posix(),sha256=sha(path),frames=len(value),channels=2,
                    sample_rate=rate,subtype='FLOAT',scoring_support=[0,1320960],
                    pcm_float32_sha256=hashlib.sha256(observed.astype('<f4').tobytes()).hexdigest())
            results.append(dict(row_id=row['pair_id'],source_id=row['source_id'],outputs=outputs))
    if len(results)!=224 or len({r['source_id'] for r in results})!=32:
        raise ValueError('Incomplete DEV_FIT32 result')
    result=dict(status='COMPLETE_C4_BLEND_MIDPOINTS', all_pass=True,arm=spec['arm'],split='DEV_FIT',
                kernel_ref=spec['kernel_ref'],n_sources=32,rows=results,hundredths=levels,
                n_outputs=sum(len(r['outputs']) for r in results),wall_s=time.monotonic()-started,gpu_h=0)
    (out/'result.json').write_text(json.dumps(result,allow_nan=False)+'\n')
