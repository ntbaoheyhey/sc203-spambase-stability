"""Descriptive mean linear frame RMS; never alters or calls a score request."""
import argparse
import json
import math
from pathlib import Path
import resource
import time
from common import OUT, artifact, now, read, stop
from metadata import fresh


def run(kind):
    import torch
    import numpy as np
    import soundfile as sf
    from threadpoolctl import threadpool_limits
    from b1_analysis_contract import GROUPS, members
    from b1_collected_evidence import digest
    stop()
    assert (OUT/'v19/s2-run-result.json').exists()
    if kind == 'selected':
        assert read(OUT/'b1-selected-test/attempts/0000/result.json')['status'] == 'SELECTED_SCORES_COMPLETE_ANALYSIS_PENDING'
    dest=OUT/('v19/rms-'+kind)
    dest.mkdir()
    fresh(dest/'intent.json',dict(utc=now(),scope='official_test_descriptive',source=artifact(__file__),
        definition='Mean across unpadded 2048-frame mono-mean RMS windows, hop 1024; then arithmetic mean across sample IDs',
        criterion_changes=False,metric_requests=0,learned_model_calls=0))
    start=time.monotonic();cpu=time.process_time()
    limits=threadpool_limits(limits=2);torch.set_num_threads(2)
    fixed=OUT/'local-only/b1-official-fixed'
    tables=read(fixed/'campaign/tables.json')
    branches={'X':'input','V':'vae','S':'sonicmaster','B1-0':'B1-0','B1-C':'B1-C','C':'clean'} if kind=='fixed' else {'C*':'B1-selected'}
    score={(r['sample_id'],r['branch']):r['value'] for r in tables['scores'] if r['metric']=='comp'}
    cache={};samples=[];evidence=[]
    for row in tables['manifest']:
        stop();sid=row['sample_id']
        if kind=='fixed':
            render=read(fixed/'renders/samples'/(digest(sid)+'.json'))
            pins={label:render['branches'][b]['audio'] for label,b in branches.items()}
        else:
            render=read(OUT/'local-only/b1-selected-test/renders/selected'/sid/'result.json')
            pins={'C*':render['audio']}
            saved=read(OUT/'local-only/b1-selected-test/samples'/(sid+'.json'))
            if 'comp' in saved['scores']:score[sid,'B1-selected']=saved['scores']['comp']
        values={}
        for label,pin in pins.items():
            assert artifact(pin['path'])==pin
            if pin['sha256'] not in cache:
                wave,sr=sf.read(pin['path'],always_2d=True,dtype='float64')
                assert sr==44100 and wave.shape==(1320960,2) and np.isfinite(wave).all()
                mono=wave.mean(axis=1)
                frames=np.lib.stride_tricks.sliding_window_view(mono,2048)[::1024]
                value=float(np.sqrt(np.mean(frames*frames,axis=1)).mean())
                assert artifact(pin['path'])==pin
                cache[pin['sha256']]=value
            values[label]=cache[pin['sha256']]
            evidence.append(pin)
        samples.append(dict(sample_id=sid,source_id=row['source_id'],mean_frame_rms=values))
        if len(samples)%100==0:print(json.dumps(dict(kind=kind,samples=len(samples))),flush=True)
    by_id={r['sample_id']:r for r in samples}
    groups=[]
    for group in GROUPS:
        rows=members(tables['manifest'],group,'ssim')
        comp=[r for r in rows if 'comp' in r['attributes']]
        groups.append(dict(group=group,n_samples=len(rows),n_sources=len({r['source_id'] for r in rows}),
            comp_samples=len(comp),branches={label:dict(mean_frame_rms=math.fsum(by_id[r['sample_id']]['mean_frame_rms'][label] for r in rows)/len(rows),
                compression_absolute_error=(0.0 if b=='clean' else math.fsum(score[r['sample_id'],b] for r in comp)/len(comp)) if comp else None)
                for label,b in branches.items()}))
    limits.restore_original_limits()
    fresh(dest/'samples.json',samples)
    fresh(dest/'result.json',dict(utc=now(),status='PASS',scientific_label='DESCRIPTIVE ONLY',
        groups=groups,samples=1400,sources=200,unique_audio_hashes=len(cache),audio_pins=evidence,
        sample_results=artifact(dest/'samples.json'),compression_errors_source='Existing canonical per-sample comp scores; C is the identical clean reference',
        note='RMS averages all samples in the named group; compression errors average its comp-labelled subset. No normalization or criterion is changed.',
        wall_seconds=time.monotonic()-start,cpu_seconds_lower_bound=time.process_time()-cpu,
        new_gpu_hours=0,metric_requests=0))
    print(json.dumps(dict(status='PASS',kind=kind,groups=len(groups))),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('kind',choices=['fixed','selected'])
    run(parser.parse_args().kind)
