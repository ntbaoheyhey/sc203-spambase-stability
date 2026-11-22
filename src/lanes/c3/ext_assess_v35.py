"""Measure preregistered C1-163 outputs on the original stereo prefix on Kaggle."""
import csv
import hashlib
import json
import sys
import tempfile
import time
from functools import lru_cache
from pathlib import Path

N=1320960
SR=44100


def file_sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()


def native_reader(root):
    import numpy as np
    import soundfile as sf
    roots={}
    @lru_cache(maxsize=10)
    def read(ref,path,expected,original=False):
        relative=Path(path)
        if relative.is_absolute() or '..' in relative.parts:raise ValueError('Unsafe input path')
        if ref not in roots:
            slug=ref.split('/')[1]
            hits=[p for p in root.rglob(path) if slug in p.parts and p.is_file()]
            if len(hits)!=1:raise ValueError('Ambiguous or missing mounted file '+path)
            roots[ref]=hits[0].parents[len(relative.parts)-1]
        p=roots[ref]/relative
        if expected and expected!=file_sha(p):raise ValueError('Waveform checksum differs: '+path)
        audio,rate=sf.read(p,dtype='float64' if original else 'float32',always_2d=True)
        if rate!=SR or audio.shape not in ((N,2),(1323000,2)) or not np.isfinite(audio).all():
            raise ValueError('Invalid stereo support: '+path)
        return audio[:N]
    return read


def main(spec,out):
    start=time.monotonic(); deadline=start+spec['worker_seconds']
    root=Path.cwd().parent/'input'
    if root.parent.name!='kaggle' or not root.is_dir():raise RuntimeError('Scientific scores require Kaggle')
    for name,body in spec.pop('files').items():
        p=Path(name)
        if p.is_absolute() or '..' in p.parts:raise ValueError('Unexpected runtime file')
        p.parent.mkdir(exist_ok=True,parents=True);p.write_text(body)
    sys.path.insert(0,str(Path.cwd()))
    import numpy as np
    import soundfile as sf
    out.mkdir(exist_ok=True)
    read=native_reader(root)
    native_cache=spec.get('population',{}).get('release')=='C1-174'
    val_method=spec.get('population',{}).get('release')=='C1-183'
    if val_method:
        from sonic_native_cache_v35 import fidelity
        from sonic_val_method_scores_v35 import waveform_identity, write_normalized, public_status
    if native_cache:
        from sonic_native_cache_v35 import coverage, fidelity, identity
        if spec['kind']!='mix' or spec['components']!=['pq','fidelity'] or any(set(r['arms'])!={'X'} for r in spec['rows'].values()):
            raise ValueError('C1-174 admits only the three registered X endpoint measurements')
    rows=spec['rows'];components=spec['pin']['models'] if spec['kind']=='vocal' else spec['components']
    expected={(key,arm,c) for key,item in rows.items() for arm in item['arms'] for c in components}
    if spec['kind']=='mix' and 'clap' in components:
        expected.update((k,'C','clap') for k in rows)
    records={};errors={};ngpu=0;reused=0
    def waveform(loc):
        return read(loc['ref'],loc['path'],loc.get('sha256'))
    def reference(item,role):
        if role=='mixture' and 'c' in item:
            return waveform(item['c'])
        source=spec['catalog'][item['source_id']]
        return read(spec['stage'],source[role+'_path'],source[role+'_sha256'],role=='vocal')
    def output(final=False):
        if native_cache:
            coverage(spec,records,errors,out,final)
        wall=time.monotonic()-start
        summary=dict(design_commit=spec['design'],recipe=spec['recipe'],kind=spec['kind'],status='COMPLETE' if expected==records.keys() else 'PARTIAL',
                     n_requested=len(expected),n_complete=len(records),n_sources=len(spec['catalog']),n_variants=len(rows),
                     n_failures=len(errors),failure_examples=list(errors.values())[:6],wall_s=wall,n_gpu=ngpu,gpu_hours=ngpu*wall/3600,
                     missing_at_release=spec['missing_at_release'])
        if 'population' in spec:
            summary['population']=spec['population']
        temp=out/'result.tmp';temp.write_text(json.dumps(summary,allow_nan=False,indent=2)+'\n');temp.replace(out/'result.json')
        if val_method:
            if final:
                write_normalized(out,spec,records,errors)
            public_status(out,spec,summary,records,errors,reused,final)
            return
        if final:
            tmp=out/'measurements.tmp'
            fields=['row_id','source_id','credited_artist','effect','arm','component','metric','value','reason']
            with tmp.open('w',newline='') as f:
                writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader()
                for slot in sorted(expected):
                    key,arm,component=slot;item=rows[key];sid=item['source_id'];entry=records.get(slot)
                    base=dict(row_id=key,source_id=sid,credited_artist=spec['catalog'][sid]['credited_artist'],
                              effect=item['effect'],arm=arm,component=component)
                    if not entry:
                        writer.writerow(dict(base,metric='',value=None,reason=errors.get(slot,'PENDING')));continue
                    for metric,value in entry['values'].items():
                        if metric=='vector':
                            writer.writerow(dict(base,metric='has_clap_vector',value=1,reason=''))
                        else:
                            writer.writerow(dict(base,metric=metric,value=value,reason=entry.get('reason','')))
            tmp.replace(out/'measurements.csv')
    output()
    checkpoint=out/'records.jsonl'
    with checkpoint.open('w',buffering=1) as stream:
        def save(slot, values, reason=''):
            key,arm,comp=slot
            entry=dict(row_id=key,arm=arm,component=comp,values=values,reason=reason,recipe=spec['recipe'])
            if native_cache:
                entry['input_identity']=identity(rows[key],spec['population'])
            if val_method:
                entry['input_identity']=waveform_identity(rows[key],arm,spec['population']['role'])
            stream.write(json.dumps(entry,allow_nan=False)+'\n');records[slot]=entry
        for ref in spec['resume']:
            slug=ref.split('/')[1]
            prior,=[p for p in root.rglob(out.name+'/records.jsonl') if slug in p.parts]
            with prior.open() as f:
                for line in f:
                    r=json.loads(line);slot=(r['row_id'],r['arm'],r['component'])
                    if val_method and slot not in expected:
                        continue
                    if slot not in expected or r['recipe']!=spec['recipe']:raise ValueError('Incompatible score checkpoint')
                    if native_cache and r.get('input_identity')!=identity(rows[slot[0]],spec['population']):
                        raise ValueError('Original X/C or scorer differs from cached endpoint')
                    if val_method and r.get('input_identity')!=waveform_identity(rows[slot[0]],slot[1],spec['population']['role']):
                        raise ValueError('Original clean reference or rendered waveform differs from checkpoint')
                    if slot in records:
                        if r!=records[slot]:raise ValueError('Conflicting score checkpoint')
                    else:save(slot,r['values'],r['reason'])
        reused=len(records)
        try:
            if val_method and spec['kind']=='vocal':
                from src.lanes.c3.eval.extractors import prepare_runtime
                from sonic_val_method_scores_v35 import score_vocal
                assets,_=prepare_runtime(spec['pin'],spec['bundle'])
                import torch
                ngpu=torch.cuda.device_count()
                if not ngpu:
                    raise RuntimeError('GPU required for the frozen measurement separators')
                score_vocal(spec,records,errors,waveform,save,output,deadline,assets,ngpu)
            elif spec['kind']=='vocal':
                from src.lanes.c3.eval.extractors import prepare_runtime,ResidualExtractor
                from localisation_metric_helpers import distance
                from ext_codec_verify_v35 import independent_distance,agrees
                from concurrent.futures import ThreadPoolExecutor
                assets,_=prepare_runtime(spec['pin'],spec['bundle'])
                import torch
                ngpu=torch.cuda.device_count()
                if not ngpu:raise RuntimeError('GPU required for frozen separators')
                device={m:i%ngpu for i,m in enumerate(components)}
                nets={m:ResidualExtractor(m,assets,Path.cwd(),device=f'cuda:{device[m]}') for m in components}
                def extract(names,wave,original):
                    result={}
                    for model in names:
                        with torch.cuda.device(device[model]):
                            stem=nets[model](wave)[0][0].T
                        if stem.shape!=original.shape:raise ValueError('Vocal estimate changed support')
                        score=distance(stem,original);check=independent_distance(stem,original)
                        if not agrees(score,check):raise ValueError('Independent distance mismatch')
                        result[model]=dict(distance=score,distance_k4=check)
                    return result
                with ThreadPoolExecutor(max_workers=ngpu) as pool:
                    for key,item in rows.items():
                        if time.monotonic()>=deadline:break
                        sid=item['source_id'];original=reference(item,'vocal')
                        energy=float(np.mean(original*original))
                        if not np.isclose(energy,spec['energies'][sid],rtol=1e-13,atol=0):raise ValueError('V energy changed')
                        for arm,loc in item['arms'].items():
                            if time.monotonic()>=deadline:break
                            needed=[m for m in components if (key,arm,m) not in records]
                            if energy<1e-10:
                                for m in needed:save((key,arm,m),dict(distance=None,distance_k4=None),'V_BELOW_THRESHOLD')
                                continue
                            if not needed:continue
                            wave=np.ascontiguousarray(waveform(loc).T)
                            groups=[[m for m in needed if device[m]==i] for i in range(ngpu)]
                            futures=[(group,pool.submit(extract,group,wave,original)) for group in groups if group]
                            for group,future in futures:
                                try:
                                    for m,values in future.result().items():save((key,arm,m),values)
                                except (OSError,ValueError,RuntimeError) as e:
                                    for m in group:errors[key,arm,m]=type(e).__name__+' '+str(e)[:240]
                        output()
                        print('EXT_SCORES',key,len(records),len(expected),flush=True)
            else:
                from src.lanes.c3.eval.scorer_v33 import configure_runtime,Scorer
                from src.lanes.c3.eval.sonicmaster_types import evaluate
                from src.lanes.c3.eval.msr import multi_mel_snr
                from src.lanes.c3.eval.lsd import log_spectral_distance
                from src.lanes.c3.devfit32_batch_v34 import load_quality_model
                pins=configure_runtime(spec['account'],full=False)
                import torch
                torch.set_num_threads(2)
                if set(components)&{'pq','clap'}:
                    from stage_metric_cache import main as stage_models
                    stage_models(pins)
                scorer=Scorer(pins,profile='fast')
                with tempfile.TemporaryDirectory() as folder:
                    target=Path(folder)/'candidate.wav';clean_file=Path(folder)/'clean.wav'
                    for component in ('pq','fidelity','fast','clap','visqol'):
                        if component not in components or time.monotonic()>=deadline:continue
                        if component in ('pq','clap'):model=load_quality_model(component,pins['metric_pins'])
                        elif component=='visqol':
                            from ablation_metrics import Extras
                            model=Extras(scorer.engine,pins)
                        else:model=None
                        clean_vectors={}
                        for key,item in rows.items():
                            if time.monotonic()>=deadline:break
                            clean=reference(item,'mixture')
                            arms=dict(item['arms'])
                            if component=='clap':arms['C']=None
                            for arm,loc in arms.items():
                                if time.monotonic()>=deadline:break
                                slot=(key,arm,component)
                                if slot in records:continue
                                try:
                                    wave=clean if arm=='C' else waveform(loc)
                                    if component=='fidelity':
                                        vals=fidelity(scorer.engine.ns,wave,clean,multi_mel_snr)
                                    elif component=='fast':
                                        raw=scorer.engine.ns['scalar'](wave.astype(np.float64),clean.astype(np.float64),[])
                                        vals=dict(mel_ssim=raw['ssim'],kl=raw['kl_x1000']/1000,
                                                  mmsnr=multi_mel_snr(clean.T,wave.T,SR)['value'],lsd=log_spectral_distance(clean,wave)['value'])
                                        attrs=evaluate(clean,waveform(item['x']),wave,item.get('types') or [item['effect']])
                                        for typ,desc in attrs['metrics'].items():
                                            for k,v in (desc['values'] or {}).items():
                                                if k.endswith('abs_error_after'):vals['attr.'+typ+'.'+k]=v
                                    elif component=='clap':
                                        clean_key=item['c']['sha256'] if 'c' in item else item['source_id']
                                        if arm=='C' and clean_key in clean_vectors:vals=clean_vectors[clean_key]
                                        else:
                                            vals={'vector':list(map(float,model(wave.astype(np.float64))))}
                                            if arm=='C':clean_vectors[clean_key]=vals
                                    else:
                                        sf.write(target,wave,SR,subtype='FLOAT')
                                        if component=='pq':
                                            vals={'pq':float(model.forward([dict(path=str(target))])[0]['PQ'])}
                                        else:
                                            sf.write(clean_file,clean,SR,subtype='FLOAT')
                                            vals={'visqol':model.visqol(target,clean_file)['value']}
                                    if any(v is not None and not np.isfinite(v).all() for v in vals.values()):raise ValueError('Nonfinite metric')
                                    save(slot,vals)
                                except (OSError,ValueError,RuntimeError,AssertionError) as e:
                                    errors[slot]=type(e).__name__+' '+str(e)[:240]
                            output()
                        del model
        finally:
            output(final=True)
