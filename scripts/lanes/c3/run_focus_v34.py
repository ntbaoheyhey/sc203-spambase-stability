"""Run E0 on the explicit population locked by C1, without reading gate outcomes."""
from pathlib import Path
from collections import defaultdict
import json,subprocess,sys
from devfit32_inputs_v34 import load_scores,OUT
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

if __name__=='__main__':
    action,owner,name=sys.argv[1:]
    if action=='collect':collect(owner,name,TABLES,'focus')
    elif action=='submit':
        submit(owner,name,program(Path('src/lanes/c3/e0_focus_v34.py'),inputs(),'focus'),timeout=1800)
