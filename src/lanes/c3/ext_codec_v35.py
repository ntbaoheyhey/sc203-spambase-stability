"""Original-vocal energy and clean codec comparisons on the locked C1-161 panel."""
import csv
import json
import sys
from pathlib import Path

FRAMES = 1320960
RATE = 44100
MIN_ENERGY = 1e-10


def write_rows(path, rows):
    tmp = path.with_suffix('.tmp')
    with tmp.open('w',newline='') as stream:
        writer = csv.DictWriter(stream,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    tmp.replace(path)


def read_crop(stage, row, role):
    from localisation_metric_helpers import read
    return read(stage,dict(path=row[role+'_path'],sha256=row[role+'_sha256']))


def original_energy(voice):
    import numpy as np
    if voice.ndim!=2 or voice.shape[1]!=2 or len(voice)<FRAMES:
        raise ValueError('Original vocal does not cover the registered stereo prefix')
    prefix = np.asarray(voice[:FRAMES],dtype=np.float64)
    if not np.isfinite(prefix).all():
        raise ValueError('Nonfinite original vocal')
    return float(np.mean(prefix*prefix))


def energy_rows(catalog, stage):
    rows = []
    for row in catalog:
        result = {k:row[k] for k in ('source_id','credited_artist','track','upstream_stem_note')}
        result.update(frames=FRAMES,sample_rate=RATE,channels=2,mean_v_squared=None,active=None,reason='')
        try:
            energy = original_energy(read_crop(stage,row,'vocal'))
            result.update(mean_v_squared=energy,active=energy>=MIN_ENERGY,
                          reason='' if energy>=MIN_ENERGY else 'V_BELOW_THRESHOLD')
        except (OSError,ValueError,RuntimeError,AssertionError) as error:
            result['reason']='INPUT_ERROR '+type(error).__name__+' '+str(error)
        rows.append(result)
    return rows


def main(spec,out):
    for name,body in spec['files'].items():
        path=Path(name)
        if path.is_absolute() or '..' in path.parts:
            raise ValueError('Unexpected code path')
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(body)
    sys.path.insert(0,str(Path.cwd()))
    root=Path.cwd().parent/'input'
    stage_slug=spec['stage'].split('/')[1]
    manifest,=(p for p in root.rglob('c3-v33-ext-clean/result.json') if stage_slug in p.parts)
    stage=manifest.parent.parent
    out.mkdir(exist_ok=True)
    if spec['mode'] == 'codec':
        from ext_codec_measure_v35 import measure
        return measure(spec, root, stage, out)
    if spec['mode'] == 'verify':
        from ext_codec_verify_v35 import verify
        return verify(spec, root, stage, out)
    if spec['mode'] != 'energy':
        raise ValueError('Unknown EXT measurement')
    rows=energy_rows(spec['rows'],stage)
    active=[r for r in rows if r['active'] is True]
    measured=sum(r['active'] is not None for r in rows)
    write_rows(out/'energy.csv',rows)
    summary=dict(status='COMPLETE' if measured==len(rows) else 'PARTIAL',split='EXT',design=spec['design'],
                 frames=FRAMES,sample_rate=RATE,channels=2,threshold=MIN_ENERGY,n_requested=len(rows),
                 n_measured=measured,n_active=len(active),n_silent=measured-len(active),
                 n_artists=len({r['credited_artist'] for r in rows}),n_active_artists=len({r['credited_artist'] for r in active}))
    (out/'result.json').write_text(json.dumps(summary,allow_nan=False,indent=2)+'\n')
