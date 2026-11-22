"""Build and release C1-163 shared X/S/latent shards using the pinned design."""
import argparse
import ast
import csv
import hashlib
import io
import json
import subprocess
from pathlib import Path

from devfit32_inputs_v34 import OUT
from guard_c3 import guard
from kaggle_v34 import collect, program, submit
from run_ext_codec_v35 import inputs
from run_ext_inputs_v35 import STAGE

DESIGN = 'b869ec0ad0330e5d3a6e713b0846dfc15d08cb41'
RECIPE_FILE = 'docs/v34/EXT_FOCUS_RECIPES.csv'
RECIPE_SHA = '842aa9ba77004b3766f07abb5934d624157fbc16c6751ee9556252d21a590fb4'
WORKER = Path('src/lanes/c3/ext_shared_v35.py')
VENDOR = 'src/lanes/c3/vendor/sonicmaster/dataset_scripts/'
CORE = Path('src/lanes/c3/latent')
SHARDS = tuple(f's{i:03d}' for i in range(1,9))
RUNTIME = 'lquangnhtt/sc203-v25-k0-stage-lquangnhtt-r1'
WHEELS = 'lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'


def pinned(path):
    return subprocess.check_output(['git','show',DESIGN+':'+str(path)])


def author_effects():
    source = pinned(VENDOR+'deg_functions.py').decode()
    names = {'normalize','lower_volume','shelf_filter','reduce_darkness','db_to_gain','peaking_eq','apply_peak_eq','compress_audio_file'}
    functions = [d for d in ast.parse(source).body if isinstance(d,ast.FunctionDef) and d.name in names]
    assert {d.name for d in functions} == names
    return ('import numpy as np\nfrom scipy.signal import sosfilt\nfrom compressor import FeedForwardCompressor\n\n'
            + '\n\n'.join(ast.get_source_segment(source,d) for d in functions) + '\n')


def specification(owner, name, shards, seconds, previous):
    if len(set(shards)) != len(shards) or not set(shards) <= set(SHARDS):
        raise ValueError('Expected distinct registered shard identifiers')
    content = pinned(RECIPE_FILE)
    if hashlib.sha256(content).hexdigest() != RECIPE_SHA:
        raise ValueError('Recipe table differs from C1-163')
    rows = list(csv.DictReader(io.StringIO(content.decode())))
    catalog = {r['source_id']:r for r in inputs()['rows']}
    by_source = {sid:SHARDS[i//5] for i,sid in enumerate(sorted(catalog))}
    effects = ('dark','xband','comp','volume')
    if len(rows)!=160 or {r['row_id'] for r in rows}!={f'{sid}_deg{i}' for sid in catalog for i in range(1,5)}:
        raise ValueError('C1-163 catalog coverage differs')
    for r in rows:
        if r['row_id'] != f"{r['source_id']}_deg{effects.index(r['effect'])+1}" or r['split']!='EXT' or not r['prompt']:
            raise ValueError('Unregistered EXT variant')
        r['shard_id'] = by_source[r['source_id']]
    files={str(path):pinned(path).decode() for path in CORE.rglob('*') if path.is_file()
           and (path.suffix in ('.py','.json','.yaml','.md','.txt') or path.name=='LICENSE')}
    files['compressor.py']=pinned(VENDOR+'compressor.py').decode()
    files['ext_author_effects.py']=author_effects()
    bootstrap = json.loads(files[str(CORE/'c1_metric_pins.json')])['offline_bootstrap']
    for ref in previous:
        producer, slug = ref.split('/')
        guard(producer,ref)
        if producer!=owner or not slug.startswith('sc203-c3-v34-ext-shared-'):
            raise ValueError('Expected a previous private C1-163 generation on the same account')
    generator=hashlib.sha256(json.dumps([DESIGN,RECIPE_SHA,files,WORKER.read_text()],sort_keys=True).encode()).hexdigest()
    return dict(ref=owner+'/'+name,design=DESIGN,stage=STAGE,catalog=catalog,shards=shards,
                items=[r for r in rows if r['shard_id'] in shards],files=files,generator=generator,
                previous=previous,worker_seconds=seconds-min(420,seconds//5),
                runtime_sha256='3e1c83a243629376639aa814aca6f0e896cd0855a9c02ec48cf60520b3bb4edb',
                offline_bootstrap=dict(bootstrap,account=owner))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('submit','collect'))
    p.add_argument('owner');p.add_argument('name')
    p.add_argument('--shard',choices=SHARDS,action='append',required=True)
    p.add_argument('--seconds',type=int,default=3600)
    p.add_argument('--resume',action='append',default=[])
    a=p.parse_args()
    if a.action=='submit':
        s=specification(a.owner,a.name,a.shard,a.seconds,a.resume)
        submit(a.owner,a.name,program(WORKER,s,'ext_shared'),kernels=[STAGE,RUNTIME,*a.resume],
               datasets=[WHEELS],gpu=True,timeout=a.seconds)
    else:
        tables={'result.json','levels.csv',*(v+'.json' for v in a.shard)}
        collect(a.owner,a.name,tables,'ext_shared',OUT/'ext_v34'/a.name,include_failed=True,optional_on_failure=tables-{'result.json'})
