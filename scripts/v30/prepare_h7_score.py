"""Bind an existing H1 source group to H7; no audio read locally."""
import argparse
import json
from pathlib import Path
import sys
sys.path[:0]=['scripts/v30','scripts/v25']
from package_h7 import package,sha
from prepare_t0 import unpack
from prepare_ear_pair import verified
from account_pool import ensure_inputs


def main():
    p=argparse.ArgumentParser();p.add_argument('--part',type=int,choices=range(4),required=True);args=p.parse_args()
    ep,em,environment=verified('v30-h7-environment-r2','h7-environment/result.json')
    proof=Path('outputs/v30/provenance/v30-h7-environment-r2_verified.json')
    assert json.loads(proof.read_text())['result_sha256']==sha(ep)
    assert environment['status']=='COMPLETE_H7_ENVIRONMENT'
    entries=[];inputs=[ep,proof];kernels={em['kernel_ref']}
    for part in range(4*args.part,4*(args.part+1)):
        path=Path('outputs/v25/jobs')/f'v30-h1-score-p{part:02d}-r1'/'run.py'
        payload=unpack(path);inputs.append(path)
        for row in payload['spec']['entries']:
            row=dict(row,arms={a:pin for a,pin in row['arms'].items() if a!='X'})
            assert set(row['arms'])=={'C','S_off','S_on','P5'}
            entries.append(row);kernels.update(pin['source_ref'] for pin in row['arms'].values())
    ids=json.loads(Path('outputs/v26/cohorts/k1plus_train64.json').read_text())['source_ids'][16*args.part:16*(args.part+1)]
    assert [r['source_id'] for r in entries]==ids
    template_path=Path('outputs/v25/jobs/v30-h5-holm-r1/run.py');template=unpack(template_path);inputs.append(template_path)
    files={n:template['files'][n] for n in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json']}
    worker=Path('scripts/v30/h7_score_worker.py');files[worker.name]=worker.read_text();inputs.append(worker)
    spec=dict(source_ids=ids,entries=entries,offline_bootstrap=template['spec']['offline_bootstrap'],
        environment=dict(kernel_ref=em['kernel_ref'],sha256=sha(ep)))
    access=ensure_inputs('hoangan269',kernels=sorted(kernels),datasets=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'])
    package(f'v30-h7-score-p{args.part}-r1','scoring',files,spec,
        [*inputs,Path('scripts/v30/prepare_h7_score.py')],sorted(kernels),'h7-score','h7_score_worker',access)


if __name__=='__main__':main()
