"""Score only released C1-163 waveforms, retaining original EXT identities."""
import argparse
import csv
import fcntl
import hashlib
import json
import subprocess
from pathlib import Path

from build_scoring_batch_v34 import ASSETS, WHEELS
from devfit32_inputs_v34 import OUT
from guard_c3 import guard
from kaggle_v34 import program, submit, collect
from run_ext_codec_v35 import inputs, ENERGY_REF
from run_ext_shared_v35 import DESIGN, pinned

H = 'IAD_PLABELS_VSTEM_SONIC_w0500'
GRID = (0,5,10,15,20,25,30,35,40,45,50,60,70,80,90,100)
WORKER = Path('src/lanes/c3/ext_assess_v35.py')


def ext_worker_source():
    # The original EXT batches include the executable bytes in their resume key.
    return subprocess.check_output(['git','show','83ce298eac92c06251fcd123d2893c618c89d58a:'+str(WORKER)],text=True)


def record_assessment(owner, name, kind):
    directory = OUT/'ext_v34'/name
    result = directory/'result.json'
    if not result.is_file():
        return
    ref = owner+'/'+name
    guard(owner, ref)
    summary = json.loads(result.read_bytes())
    if summary['design_commit'] != DESIGN or kind != summary['kind']:
        raise ValueError('Assessment summary differs from the requested design or kind')
    measurements = directory/'measurements.csv'
    components = []
    if measurements.is_file():
        with measurements.open(newline='') as stream:
            components = sorted({r['component'] for r in csv.DictReader(stream)})
    with (OUT/'RUNS.csv').open('a+', newline='') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        stream.seek(0)
        reader = csv.DictReader(stream)
        if any(row['kaggle_ref']==ref for row in reader):
            return
        csv.DictWriter(stream, fieldnames=reader.fieldnames).writerow(dict(
            id=name, purpose='C1-163, chấm '+('giọng theo V thu gốc' if kind=='vocal' else 'bản phối'),
            configuration='v1, [0,1320960), '+', '.join(components),
            commit='C1 '+DESIGN+', worker 83ce298eac, recipe '+summary['recipe'],
            dataset=f"EXT MedleyDB, {summary['n_sources']} bài/{summary['n_variants']} biến thể",
            key_result=f"{summary['status']} · {summary['n_complete']}/{summary['n_requested']} thành phần đã ghi, "
                       f"{summary['n_failures']} lỗi. Worker {summary['wall_s']:.3f} giây, {summary['n_gpu']} GPU.",
            gpu_hours=summary['gpu_hours'], claim_id='C3,H-C1', n_sources=summary['n_sources'],
            kaggle_ref=ref, result_path=str((measurements if measurements.is_file() else result).relative_to(Path.cwd()))))


def locator(loc):
    path = Path(loc['path'])
    if (type(loc['version']) is not int or loc['version'] < 1 or path.is_absolute() or '..' in path.parts
            or not path.parts or loc['ref'].count('/')!=1):
        raise ValueError('Unexpected private waveform locator')
    if 'sha256' in loc and len(loc['sha256'])!=64:
        raise ValueError('Malformed SHA256')
    return loc


def mixture_runtime_files():
    files = {}
    names=['scorer_v33.py','manifest_v33.py','c1_runtime.py','c1_sources.json','c1_metric_pins.json',
           'msr.py','lsd.py','sonicmaster_types.py','vendor/msrkit/calculate_metrics.py']
    for name in ['src/lanes/c3/eval/'+n for n in names]+['src/lanes/c3/vendor/sonicmaster/evaluation/evaluate_control_multiple_degs_mass.py','src/lanes/c3/devfit32_batch_v34.py']:
        files[name]=pinned(name).decode()
    return files


def assessment(owner, kind, shared_paths, candidates, controls, reference, components, resume, seconds):
    common=inputs()
    catalog={r['source_id']:r for r in common['rows']}
    rows, shared, reasons = {}, {}, []
    for path in shared_paths:
        m=json.loads(path.read_text())
        if m['design_commit']!=DESIGN or m['shard_id'] in shared:
            raise ValueError('Wrong design or duplicate shared manifest')
        source=json.loads((path.parent/'result.json').read_text())
        shared[m['shard_id']] = dict(ref=source['ref'],version=1,path='ext_shared/'+path.name)
        for r in m['rows']:
            k=r['row_id']
            if k in rows or r['source_id'] not in catalog:
                raise ValueError('Duplicate or unknown source')
            if r['status']!='READY':
                reasons.append([k,'shared',r['reason']]);continue
            x,s=locator(r['x']),locator(r['s'])
            rows[k]=dict(row_id=k,source_id=r['source_id'],effect=r['effect'],x=x,shard_id=m['shard_id'],
                         s=s,arms={'S':s,'X':x} if reference else {})
    for role,paths in [('H',candidates),('blend',controls)]:
        for path in paths:
            m=json.loads(path.read_text());shard=m['shard_id']; origin=m['input_manifest']
            if m['design_commit']!=DESIGN or shard not in shared or any(origin[k]!=v for k,v in shared[shard].items()):
                raise ValueError('Candidate/control used a different C3 input shard')
            for r in m['rows']:
                key=r['row_id']
                if r['status']!='READY':
                    reasons.append([key,role,r['reason']]);continue
                current=rows[key]
                if r['source_id']!=current['source_id'] or current['shard_id']!=shard:
                    raise ValueError('Source or shard differs')
                loc=locator(r['audio'])
                if role=='H':
                    if r['arm']!=H or r['w']!=.5: raise ValueError('Wrong frozen H-C1 arm')
                    arm=H
                else:
                    alpha=round(100*r['alpha'])
                    if alpha not in GRID or abs(alpha/100-r['alpha'])>1e-10: raise ValueError('Wrong blend node')
                    if alpha in (0,100):
                        alias='X' if alpha else 'S'
                        origin_wave=current[alias.lower()]
                        if r['alias_of']!=alias or any(loc[k]!=origin_wave[k] for k in ('ref','version','path')):
                            raise ValueError('Wrong endpoint alias')
                        if loc.get('sha256',origin_wave.get('sha256'))!=origin_wave.get('sha256'):
                            raise ValueError('Endpoint file checksum differs')
                        continue
                    if r['alias_of'] is not None:raise ValueError('Unexpected interior alias')
                    arm=f'BLEND_{alpha:03d}'
                if arm in current['arms'] and current['arms'][arm]!=loc:raise ValueError('Conflicting output for '+key)
                current['arms'][arm]=loc
    rows={k:r for k,r in rows.items() if r['arms']}
    if not rows:raise ValueError('No released waveforms in selected manifests')
    with (OUT/'ext_v34'/ENERGY_REF.split('/')[1]/'energy.csv').open() as f:
        energies={r['source_id']:float(r['mean_v_squared']) for r in csv.DictReader(f)}
    sources={r['source_id'] for r in rows.values()}
    files={}
    kernels={common['stage']}
    for r in rows.values():
        kernels.update(loc['ref'] for loc in [r['x'],*r['arms'].values()])
    if kind=='vocal':
        sep=json.loads(pinned('src/lanes/c3/eval/separator_pins.json'))
        bundle=json.loads(pinned('src/lanes/c3/eval/separator_sources.json'))
        kernels.update(sep['kernel_sources']);datasets=sep['dataset_sources']
        for name in ('src/lanes/c3/eval/extractors.py','src/lanes/c3/eval/c1_runtime.py'):
            files[name]=pinned(name).decode()
        for nm in ('ext_codec_verify_v35.py','ext_codec_effects_v35.py'):
            files[nm]=(WORKER.parent/nm).read_text()
        files.update(common['files'])
    else:
        sep,bundle={},{}
        kernels.add(ASSETS);datasets=[WHEELS]
        files.update(mixture_runtime_files())
    for ref in resume:
        producer,slug=ref.split('/');guard(producer,ref)
        if producer!=owner or not slug.startswith('sc203-c3-v34-ext-assess-'):raise ValueError('Unexpected resume source')
        kernels.add(ref)
    recipe=hashlib.sha256(json.dumps([DESIGN,kind,rows,components,files,ext_worker_source()],sort_keys=True).encode()).hexdigest()
    spec=dict(design=DESIGN,kind=kind,account=owner,stage=common['stage'],rows=rows,catalog={s:catalog[s] for s in sources},
              energies={s:energies[s] for s in sources},pin=sep,bundle=bundle,files=files,components=components,
              resume=resume,recipe=recipe,missing_at_release=reasons,worker_seconds=seconds-min(360,seconds//5))
    return spec,sorted(kernels),datasets


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=('collect','submit'));p.add_argument('owner');p.add_argument('name')
    p.add_argument('--kind',choices=('mix','vocal'),required=True)
    for nm in ('shared','hc1','blend'):p.add_argument('--'+nm,type=Path,action='append',default=[])
    p.add_argument('--references',action='store_true');p.add_argument('--components',nargs='+',choices=('pq','fast','visqol','clap'),default=['pq','fast','visqol','clap'])
    p.add_argument('--resume',action='append',default=[]);p.add_argument('--seconds',type=int,default=14400)
    a=p.parse_args()
    if a.action=='collect':
        collect(a.owner,a.name,{'measurements.csv','result.json'},'ext_scores',OUT/'ext_v34'/a.name,
                include_failed=True,optional_on_failure={'measurements.csv'})
        record_assessment(a.owner,a.name,a.kind)
    else:
        s,k,d=assessment(a.owner,a.kind,a.shared,a.hc1,a.blend,a.references,a.components,a.resume,a.seconds)
        submit(a.owner,a.name,program(WORKER,s,'ext_scores',worker_source=ext_worker_source()),kernels=k,datasets=d,gpu=a.kind=='vocal',timeout=a.seconds)
