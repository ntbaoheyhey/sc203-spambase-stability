"""Publish a metadata index of the staged MedleyDB inputs covered by the SC203 rights register."""
import argparse
import csv
import io
import json
import subprocess
from pathlib import Path

from devfit32_inputs_v34 import OUT
from kaggle_v34 import collect, program, submit

STAGE='vanthinhh/sc203-c3-v34-ext-resume-r1'
REGISTER='d7ab51bdc90ae9edf83f1647f2087f17ffead30e'
ARTISTS='47ccf6c3cf108a5d6a3d0ad5a2c93e9f4f030929'


def table(pin,name):
    path='outputs/lanes/c3/ext_v34/'+name
    body=subprocess.check_output(['git','show',pin+':'+path],text=True)
    return list(csv.DictReader(io.StringIO(body)))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('submit','collect'))
    parser.add_argument('owner')
    parser.add_argument('name')
    args=parser.parse_args()
    if args.action=='collect':
        collect(args.owner,args.name,{'ext_sources.csv','result.json'},'ext_inputs',OUT/'ext_v34'/args.name)
    else:
        stage=json.loads(subprocess.check_output(['git','show',REGISTER+
            ':outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-resume-r1/result.json']))
        spec=dict(stage=STAGE,register_commit=REGISTER,artist_commit=ARTISTS,
                  rights=table(REGISTER,'license_retained.csv'),
                  overlap=table(ARTISTS,'sc203-c3-v34-ext-train-overlap-r2/overlap.csv'),
                  candidates=table(ARTISTS,'candidate_artists_v34.csv'),
                  crop_records={r['source_id']:r['record_sha256'] for r in stage['items']})
        worker=Path('src/lanes/c3/ext_inputs_v35.py')
        submit(args.owner,args.name,program(worker,spec,'ext_inputs'),kernels=[STAGE],timeout=900)
