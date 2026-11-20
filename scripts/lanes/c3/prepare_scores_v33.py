"""Package a committed arbitrary-arm request against canonical DEV_FIT metadata."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import re
import subprocess
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from src.lanes.c3.eval.manifest_v33 import validate_request
from package_v33 import package


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('request');parser.add_argument('--name',required=True)
    parser.add_argument('--account',default='vanthinhh')
    args=parser.parse_args()
    request=Path(args.request)
    assert str(request).startswith('outputs/lanes/c3/') and '..' not in request.parts
    spec=json.loads(request.read_text())
    rows=Path('outputs/lanes/c3/splits_v33/DEV_FIT_rows.jsonl')
    lock=Path('outputs/lanes/c3/splits_v33/lock.json')
    assert spec['split_lock_sha256']==hashlib.sha256(lock.read_bytes()).hexdigest()
    membership={r['row_id']:r for r in map(json.loads,rows.read_text().splitlines())}
    validate_request(spec,membership)
    spec['membership']=[membership[item['row_id']] for item in spec['items']]
    spec['request_sha256']=hashlib.sha256(request.read_bytes()).hexdigest()
    paths=['src/lanes/c3/eval/'+name for name in [
        'scorer_v33.py','manifest_v33.py','devfit_score_worker.py','c1_runtime.py',
        'c1_sources.json','c1_metric_pins.json','sonicmaster_types.py','msr.py','lsd.py']]
    paths+=['src/lanes/c3/latent/transport.py',
        'src/lanes/c3/vendor/sonicmaster/evaluation/evaluate_control_multiple_degs_mass.py']
    paths.append('src/lanes/c3/eval/vendor/msrkit/calculate_metrics.py')
    files={path:Path(path).read_text() for path in paths}
    requested_commit=spec.get('requested_harness_commit')
    if requested_commit:
        assert re.fullmatch(r'[0-9a-f]{40}',requested_commit)
        for path,source in files.items():
            assert subprocess.check_output(['git','show',requested_commit+':'+path])==source.encode(), \
                'Requested harness differs from packaged source: '+path
    kernels=spec.pop('kernel_sources');datasets=spec.pop('dataset_sources',[])
    assert all(ref.startswith(tuple(a+'/' for a in ['vanthinhh','hngnguynqucc','vyonle','doanemily',
        'sirvesta128','vientaifjs','khanhvyk','gianghuongtruong','mnhcutephoomaique','hoangan269',
        'tietietie','cementtttt','tnpham1710','lquangnhtt','aajayagh','nthkhanh','maitvng'])) and
        ref.split('/')[1].startswith('sc203-') for ref in kernels+datasets)
    datasets=sorted(set(datasets+['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110']))
    package(args.name,args.account,files,spec,
        [str(request),str(rows),str(lock),'scripts/lanes/c3/prepare_scores_v33.py',
         'scripts/lanes/c3/package_v33.py','docs/lanes/c3/SCORING_API_v33.md'],
        entrypoint='src.lanes.c3.eval.devfit_score_worker',task='D.7',
        result_root='c3-v33-devfit-scores',kernels=kernels,datasets=datasets,
        gpu=spec['profile']=='full')


if __name__=='__main__':main()
