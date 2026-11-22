"""Run C1-161 on the registered MedleyDB crops and collect scalar results."""
import argparse
import csv
import io
import subprocess
from pathlib import Path

from devfit32_inputs_v34 import OUT
from kaggle_v34 import collect, program, submit
from run_ext_inputs_v35 import STAGE

DESIGN = 'bda31c0cd429c9472eaefe50183097d3ef648785'
INDEX = 'outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-medley40-inputs-r1/ext_sources.csv'
WORKER = Path('src/lanes/c3/ext_codec_v35.py')


def inputs():
    body = subprocess.check_output(['git','show',DESIGN+':'+INDEX],text=True)
    rows = list(csv.DictReader(io.StringIO(body)))
    assert len(rows)==len({r['source_id'] for r in rows})==40 and len({r['credited_artist'] for r in rows})==30
    assert all(r['stage_ref']==STAGE and r['catalog_source']=='MedleyDB' and r['split']=='EXT'
               and r['research_terms']=='NONCOMMERCIAL_RESEARCH_BY_NC_SA_4_0'
               and (r['frames'],r['sample_rate'],r['channels'])==('1323000','44100','2') for r in rows)
    helpers = subprocess.check_output(['git','show',DESIGN+':scripts/v29/localisation_metric_helpers.py'],text=True)
    return dict(rows=rows,stage=STAGE,design=DESIGN,files={'localisation_metric_helpers.py':helpers})


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('submit','collect'))
    parser.add_argument('owner')
    parser.add_argument('name')
    parser.add_argument('--energy',action='store_true',required=True)
    args = parser.parse_args()
    if args.action=='collect':
        collect(args.owner,args.name,{'energy.csv','result.json'},'ext_codec',OUT/'ext_v34'/args.name,include_failed=True)
    else:
        spec = dict(inputs(),mode='energy')
        submit(args.owner,args.name,program(WORKER,spec,'ext_codec'),kernels=[STAGE],timeout=900)
