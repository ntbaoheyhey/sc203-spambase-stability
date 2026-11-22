"""Aggregate C1-163 original Kaggle score outputs by song and credited artist."""
import argparse
import csv
import io
import json
from pathlib import Path

from devfit32_inputs_v34 import OUT
from dispatch_io import exact_ref_before_submit
from guard_c3 import guard
from kaggle_v34 import collect, program, submit
from run_ext_codec_v35 import inputs
from run_ext_shared_v35 import DESIGN, RECIPE_FILE, SHARDS, pinned

WORKER=Path('src/lanes/c3/ext_summary_v35.py')
CLEAN_K4=OUT/'ext_v34/sc203-c3-v34-ext-codec-original-k4-r1/distances_k4.csv'


def specification(refs,part,groups=None,shards=None,primary_mix_only=False):
    if len(set(refs))!=len(refs) or not refs:
        raise ValueError('Expected distinct C3 score refs')
    for ref in refs:
        owner,slug=ref.split('/');guard(owner,ref)
        if not slug.startswith('sc203-c3-v34-ext-assess-'):raise ValueError('Expected an EXT measurement')
    with CLEAN_K4.open() as f:clean=list(csv.DictReader(f))
    for row in clean:
        if row['match']!='True':raise ValueError('Unverified C/Cv pair')
        row['active']=row['active']=='True'
        for k in ('d_clean_original','d_codec_original'): row[k]=float(row[k]) if row[k] else None
    energies={r['source_id']:float(r['mean_v_squared']) for r in clean}
    modules={}
    if part=='fad':
        for name in ('devfit32_fad_v34.py','fad_k4_v34.py'):
            modules[name]=pinned('src/lanes/c3/'+name).decode()
        modules['ext_fad_v35.py']=(WORKER.parent/'ext_fad_v35.py').read_text()
    catalog={r['source_id']:r for r in inputs()['rows']}
    selected_shards=list(shards or SHARDS)
    selected={sid for i,sid in enumerate(sorted(catalog)) if SHARDS[i//5] in selected_shards}
    recipes=[r for r in csv.DictReader(io.StringIO(pinned(RECIPE_FILE).decode())) if r['source_id'] in selected]
    return dict(design=DESIGN,modules=modules,groups=groups or ['pooled','dark','xband','comp','volume'],refs=refs,part=part,
                shard_ids=selected_shards,primary_mix_only=primary_mix_only,catalog={sid:catalog[sid] for sid in selected},
                energies={sid:energies[sid] for sid in selected},clean=[r for r in clean if r['source_id'] in selected],rows=recipes,
                helper=(WORKER.parent/'sonic_val_precision_v35.py').read_text())


def submit_summary(owner, name, spec):
    # Kaggle may allocate the job even when its save response rejects an input mount.
    for ref in spec['refs']:
        producer, _ = ref.split('/')
        state, _ = exact_ref_before_submit(producer, ref)
        if state is None:
            raise ValueError(f'Missing EXT input {ref}. Use the original kaggle_ref from RUNS.csv.')
    timeout = 21600 if spec['part'] == 'fad' else 2700
    submit(owner, name, program(WORKER, spec, 'ext_analysis'), kernels=spec['refs'], timeout=timeout)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=('submit','collect'));p.add_argument('owner');p.add_argument('name')
    p.add_argument('--part',choices=('localisation','matched','fad','clean-reference'),required=True);p.add_argument('--input-ref',action='append',default=[])
    p.add_argument('--group',choices=('pooled','dark','xband','comp','volume'),action='append')
    p.add_argument('--shard',choices=SHARDS,action='append')
    p.add_argument('--primary-mix-only',action='store_true')
    a=p.parse_args()
    if a.primary_mix_only and a.part!='matched':p.error('--primary-mix-only applies to matched analyses')
    if a.part=='clean-reference':
        source='vanthinhh/sc203-c3-v34-ext-codec-vocal40-r1'
        verification='vanthinhh/sc203-c3-v34-ext-codec-original-k4-r1'
        if a.action=='submit':
            s=dict(gpu=source,k4=verification,design=DESIGN,source_design='bda31c0cd429c9472eaefe50183097d3ef648785',
                   models=['htdemucs','scnet_small','melband_kj'])
            submit(a.owner,a.name,program(WORKER.parent/'ext_reference_levels_v35.py',s,'ext_analysis'),kernels=[source,verification],timeout=900)
        else:
            collect(a.owner,a.name,{'reference_levels.csv','result.json'},'ext_analysis',OUT/'ext_v34'/a.name)
    elif a.action=='submit':
        submit_summary(a.owner, a.name, specification(a.input_ref,a.part,a.group,a.shard,a.primary_mix_only))
    else:
        tables={'localisation.csv','per_variant.csv'} if a.part=='localisation' else ({'fad.csv'} if a.part=='fad' else {'matched.csv','arm_coordinates.csv'})
        collect(a.owner,a.name,{'result.json','missing.csv','SUMMARY.md',*tables},'ext_analysis',OUT/'ext_v34'/a.name,include_failed=True,optional_on_failure=tables)
