"""Find identical registered native or scored clean audio across selector and evaluation source IDs."""
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path


def overlap_rows(rows):
    matches = []
    for column in ('clean_flac_sha256','native_pcm_sha256','scored_pcm_sha256'):
        groups = defaultdict(set)
        for record in rows:
            groups[record[column]].add((record['role'],record['source_id']))
        for value, group in sorted(groups.items()):
            if len(group)>1:
                matches.append(dict(measure=column, digest=value, n_sources=len(group),
                                    crosses_roles=len({role for role,_ in group})>1,
                                    sources=json.dumps(sorted(group),separators=(',',':'))))
    return matches


def main(spec,out):
    import soundfile as sf
    import numpy as np
    root=Path.cwd().parent/'input'
    if root.parent.name!='kaggle' or not root.is_dir():
        raise RuntimeError('Original audio identity checks require Kaggle')
    out.mkdir(exist_ok=True)
    by_source = defaultdict(lambda:defaultdict(list))
    computed = {}
    for mount in spec['inputs']:
        slug=mount['ref'].split('/')[1]
        manifest, = [p for p in root.rglob(mount['layout']+'/manifest.json') if slug in p.parts]
        raw=manifest.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=mount['sha256']:
            raise ValueError('Stage manifest changed')
        d=json.loads(raw)
        if (d['ref']!=mount['ref'] or d['version']!=1 or d['role']!=mount['role']
                or d['revision']!=spec['revision'] or d['roster_sha256']!=mount['roster_sha256']):
            raise ValueError('Wrong population or dataset revision')
        for r in d['rows']:
            if r['status']!='READY': continue
            loc=r['c']; key=loc['sha256']
            expected=f'{mount["layout"]}/items/{r["row_id"]}/C.flac'
            if (loc['ref'],loc['version'],loc['path'])!=(d['ref'],1,expected):
                raise ValueError('Unexpected C locator')
            if key not in computed:
                path=manifest.parent.parent/expected
                if hashlib.sha256(path.read_bytes()).hexdigest()!=key: raise ValueError('C file hash differs')
                info=sf.info(path)
                if (info.format,info.samplerate,info.channels,info.frames)!=('FLAC',44100,2,1323000):
                    raise ValueError('C header differs')
                wave,rate=sf.read(path,dtype='int32',always_2d=True)
                if wave.shape!=(1323000,2) or rate!=44100: raise ValueError('C PCM support differs')
                pcm=np.ascontiguousarray(wave,dtype='<i4')
                computed[key]=(hashlib.sha256(pcm.tobytes()).hexdigest(),
                               hashlib.sha256(pcm[:1320960].tobytes()).hexdigest(),info.subtype)
            by_source[d['role'],r['source_id']][key].append(r['row_id'])
        print('C_HASHES',d['role'],slug,len(computed),flush=True)
    rows=[]
    for (role,sid), versions in sorted(by_source.items()):
        for flac,keys in sorted(versions.items()):
            full,prefix,subtype=computed[flac]
            rows.append(dict(role=role,source_id=sid,clean_flac_sha256=flac,n_rows=len(keys),
                             row_ids=json.dumps(sorted(keys),separators=(',',':')),subtype=subtype,
                             native_pcm_sha256=full,scored_pcm_sha256=prefix))
    matches=overlap_rows(rows)
    for name,table,fields in [('source_hashes.csv',rows,list(rows[0])),
                              ('duplicate_sources.csv',matches,['measure','digest','n_sources','crosses_roles','sources'])]:
        with (out/name).open('w',newline='') as stream:
            wr=csv.DictWriter(stream,fieldnames=fields);wr.writeheader();wr.writerows(table)
    coverage={}
    for role in ('separator_selection','held_out_for_design'):
        subset=[r for r in rows if r['role']==role]
        coverage[role]=dict(n_sources=len({r['source_id'] for r in subset}),n_variants=sum(r['n_rows'] for r in subset),
                            distinct_native_pcm=len({r['native_pcm_sha256'] for r in subset}),
                            distinct_scored_pcm=len({r['scored_pcm_sha256'] for r in subset}))
    result=dict(status='COMPLETE',coverage=coverage,inputs=spec['inputs'],n_distinct_flac=len(computed),
                n_duplicate_groups=len(matches),n_cross_role_native_groups=sum(r['crosses_roles'] and
                    r['measure']=='native_pcm_sha256' for r in matches),
                n_cross_role_scored_groups=sum(r['crosses_roles'] and r['measure']=='scored_pcm_sha256' for r in matches),
                sources_with_multiple_encoded_c=sum(len(v)>1 for v in by_source.values()),
                pcm_representation='original stereo interleaved signed little-endian int32 from libsndfile',
                native_frames=1323000,scoring_support=[0,1320960],revision=spec['revision'],
                scope='staged selector and FOCUS/vocal evaluation excerpts',upstream_checkpoint_exposure='unknown')
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
