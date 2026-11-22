"""Aggregate C1-163 original Kaggle score outputs by song and credited artist."""
import argparse
import csv
import io
import json
from pathlib import Path

from devfit32_inputs_v34 import OUT
from guard_c3 import guard
from kaggle_v34 import collect, program, submit
from run_ext_codec_v35 import inputs
from run_ext_shared_v35 import DESIGN, RECIPE_FILE, pinned

WORKER=Path('src/lanes/c3/ext_summary_v35.py')
CLEAN_K4=OUT/'ext_v34/sc203-c3-v34-ext-codec-original-k4-r1/distances_k4.csv'


def specification(refs,part,groups=None):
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
    return dict(design=DESIGN,modules=modules,groups=groups or ['pooled','dark','xband','comp','volume'],refs=refs,part=part,catalog={r['source_id']:r for r in inputs()['rows']},energies=energies,
                clean=clean,rows=list(csv.DictReader(io.StringIO(pinned(RECIPE_FILE).decode()))),
                helper=(WORKER.parent/'sonic_val_precision_v35.py').read_text())


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=('submit','collect'));p.add_argument('owner');p.add_argument('name')
    p.add_argument('--part',choices=('localisation','matched','fad'),required=True);p.add_argument('--input-ref',action='append',default=[])
    p.add_argument('--group',choices=('pooled','dark','xband','comp','volume'),action='append')
    a=p.parse_args()
    if a.action=='submit':
        submit(a.owner,a.name,program(WORKER,specification(a.input_ref,a.part,a.group),'ext_analysis'),kernels=a.input_ref,timeout=21600 if a.part=='fad' else 2700)
    else:
        tables={'localisation.csv','per_variant.csv'} if a.part=='localisation' else ({'fad.csv'} if a.part=='fad' else {'matched.csv','arm_coordinates.csv'})
        collect(a.owner,a.name,{'result.json','missing.csv','SUMMARY.md',*tables},'ext_analysis',OUT/'ext_v34'/a.name,include_failed=True,optional_on_failure=tables)
