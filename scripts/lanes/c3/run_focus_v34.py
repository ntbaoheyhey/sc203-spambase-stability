"""Run E0 on the explicit population locked by C1, without reading gate outcomes."""
from pathlib import Path
import argparse
import csv
import io
import json
import subprocess
from devfit32_inputs_v34 import cohort,load_scores,OUT
from kaggle_v34 import submit,program,collect

FOCUS_PIN='0096927e2665a03bf21786d93b3a0c1c21c72ce6'
TABLES={'focus_scores.csv','focus_covariance.csv','focus_planning.csv','matched_pq.csv','pq_repeatability.csv'}


def inputs():
    document=subprocess.check_output(['git','show',FOCUS_PIN+':docs/v34/FOCUS_v34.md'],text=True)
    assert '**LOCKED**' in document and all(x in document for x in ('dark','xband','comp','volume'))
    p=load_scores()
    originals={}
    repeats=[]
    for job in ['reference28-full-r3','blend-m1-full-s0-r1','blend-m1-full-s1-r1']:
        path=OUT/'jobs'/('c3-v33-'+job)/'collected/c3-v33-devfit-scores/result.json'
        for row in json.loads(path.read_text())['rows']:
            arm=row['arm']
            if arm not in ('S','X'):continue
            key=(row['row_id'],arm,row['audio_pins'][arm]['pcm_float32_sha256'])
            pq=row['audiobox']['PQ']
            if job=='reference28-full-r3': originals[key]=pq
            else:
                repeats.append(dict(source_id=row['source_id'],row_id=key[0],arm=arm,pq_first=originals[key],pq_repeat=pq))
    p['pq_repeats']=repeats
    p['focus_pin']=FOCUS_PIN
    return p


def hc1_panel_inputs():
    pin = '2c3ad082ea8d3a8c28e7e04d56604cad3c6553c4'
    path = 'outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-focus-r1/round_two_source_arm_metric.csv'
    data = subprocess.check_output(['git','show',pin+':'+path],text=True)
    family = 'IAD_PLABELS_VSTEM_SONIC'
    rows = [r for r in csv.DictReader(io.StringIO(data))
            if r['scope'] in ('FOCUS_union','vocal_panel') and r['arm'].startswith(family+'_w')
            and r['metric'] in ('pq','mel_ssim','mmsnr')]
    lock,members = cohort()
    return dict(rows=members, lock=lock, focus_pin=FOCUS_PIN, source_commit=pin,
                e0_candidate_family=family, panel_source_means=rows)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('collect','submit'))
    parser.add_argument('owner')
    parser.add_argument('name')
    parser.add_argument('--hc1-panel-scores',action='store_true',
                        help='Export absolute H-C1 points and pointwise source CIs for the two C1-156 panels')
    args = parser.parse_args()
    if args.action=='collect':
        if args.hc1_panel_scores:
            collect(args.owner,args.name,{'focus_scores.csv'},'focus',OUT/'devfit32_v34'/args.name)
        else:
            collect(args.owner,args.name,TABLES,'focus')
    else:
        spec = hc1_panel_inputs() if args.hc1_panel_scores else inputs()
        submit(args.owner,args.name,program(Path('src/lanes/c3/e0_focus_v34.py'),spec,'focus'),timeout=1800)
