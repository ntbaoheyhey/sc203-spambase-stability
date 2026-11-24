"""Build and release C1-163 shared X/S/latent shards using the pinned design."""
import argparse
import ast
import csv
import hashlib
import io
import json
import math
import subprocess
import sys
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


def release(owner, name, shards, viewers, schema_python):
    """Validate the collected shard files and give the named lane accounts private read access."""
    from account_pool_c3 import grant_outputs
    from guard_c3 import lease_record
    dest = OUT / 'ext_v34' / name
    result = json.loads((dest / 'result.json').read_text())
    ref = owner + '/' + name
    if result['design_commit'] != DESIGN or result['ref'] != ref or not set(shards) <= set(result['shards']):
        raise ValueError('Wrong C1-163 release')
    schema = json.loads(pinned('docs/v35/C1_163_SHARD.schema.json'))
    design = list(csv.DictReader(io.StringIO(pinned(RECIPE_FILE).decode())))
    order = sorted({row['source_id'] for row in design})
    catalog = {row['source_id']:row for row in inputs()['rows']}
    levels = {}
    level_path = dest / 'levels.csv'
    if level_path.exists():
        with level_path.open(newline='') as f:
            for row in csv.DictReader(f):
                if row['row_id'] in levels:
                    raise ValueError('Duplicate measured input row')
                levels[row['row_id']] = row
    validation = ('import json,sys; from jsonschema import Draft202012Validator; '
                  'schema,document=json.load(sys.stdin); Draft202012Validator(schema).validate(document)')
    for shard in shards:
        m = json.loads((dest / (shard + '.json')).read_text())
        subprocess.run([str(schema_python), '-c', validation], input=json.dumps([schema,m]), text=True, check=True)
        start = SHARDS.index(shard) * 5
        rows = {r['row_id']:r for r in design if r['source_id'] in order[start:start+5]}
        if m['design_commit'] != DESIGN or m['shard_id'] != shard:
            raise ValueError('Manifest identity differs')
        seen = set()
        for entry in m['rows']:
            key = entry['row_id']
            if key in seen or any(entry[k]!=rows[key][k] for k in ('source_id','effect','prompt')):
                raise ValueError('Duplicate or inconsistent recipe key')
            seen.add(key)
            if entry['status'] != 'READY':
                continue
            for role in ('x','s','latent','s_float'):
                loc = entry[role]
                if loc['ref']!=ref or loc['version']!=1 or len(loc['sha256'])!=64:
                    raise ValueError('Invalid ready locator')
            row = levels[key]
            source = catalog[entry['source_id']]
            recipe = rows[key]
            if (any(row[k]!=source[k] for k in ('crop_start_frame','crop_stop_frame_exclusive'))
                    or row['train_recipe_row_id']!=recipe['train_recipe_row_id'] or row['effect']!=entry['effect']):
                raise ValueError('Recorded crop or donor recipe differs')
            peak = float(row['peak_before_conditional_normalization'])
            scaled = entry['effect']!='volume' and peak>1
            expected_peak = int(recipe['peak_percent_if_over_one'])/100 if scaled else peak
            if (row['normalized']!=str(scaled) or not math.isclose(float(row['peak_before_export']),expected_peak,abs_tol=1e-7)
                    or abs(float(row['peak_x'])-expected_peak)>1.0001/32768
                    or max(float(row['x_export_max_error']),float(row['s_export_max_error']))>1.0001/32768):
                raise ValueError('Conditional headroom or PCM16 export changed')
            if (row['frames'], row['score_frames'], row['sample_rate'], row['channels']) != ('1323000','1320960','44100','2'):
                raise ValueError('Native support differs')
            for field,expected in [('latent_shape',[2,64,645]),('starts',[0,880640]),('valid_samples',[1320960,442360])]:
                if json.loads(row[field])!=expected:
                    raise ValueError('PR5 geometry differs')
        if m['status']=='FINAL' and seen!=set(rows):
            raise ValueError('Final shard lacks registered IDs')
        usable=sum(r['status']=='READY' for r in m['rows'])
        print(shard,m['status'],usable,'/ 20 READY',flush=True)
    if viewers:
        allowed = lease_record()['leases']
        if not set(viewers) <= set(allowed['C2']+allowed['C4']):
            raise ValueError('Viewers must belong to the current consumer lanes')
        for row in grant_outputs(viewers,kernels=[ref]):
            print(row['status'],row['ref'],row['recipients'],flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('submit','collect','release'))
    p.add_argument('owner');p.add_argument('name')
    p.add_argument('--shard',choices=SHARDS,action='append',required=True)
    p.add_argument('--seconds',type=int,default=3600)
    p.add_argument('--resume',action='append',default=[])
    p.add_argument('--viewer',action='append',default=[])
    p.add_argument('--schema-python',default=sys.executable,help='Python with jsonschema for the release check')
    a=p.parse_args()
    if a.viewer and a.action!='release':p.error('--viewer is only for release')
    if a.action=='submit':
        s=specification(a.owner,a.name,a.shard,a.seconds,a.resume)
        submit(a.owner,a.name,program(WORKER,s,'ext_shared'),kernels=[STAGE,RUNTIME,*a.resume],
               datasets=[WHEELS],gpu=True,timeout=a.seconds)
    elif a.action=='release':
        release(a.owner,a.name,a.shard,a.viewer,a.schema_python)
    else:
        tables={'result.json','levels.csv',*(v+'.json' for v in a.shard)}
        collect(a.owner,a.name,tables,'ext_shared',OUT/'ext_v34'/a.name,include_failed=True,optional_on_failure=tables-{'result.json'})
