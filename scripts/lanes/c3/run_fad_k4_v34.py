"""Run C1-100 using only the original embedding outputs and the published scalar table."""
import argparse
from pathlib import Path

from devfit32_inputs_v34 import OUT, cohort
from kaggle_v34 import collect, program, submit


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('submit','collect'))
    parser.add_argument('owner')
    parser.add_argument('name')
    parser.add_argument('--resume')
    args=parser.parse_args()
    if args.action=='collect':
        collect(args.owner,args.name,{'fad_k4.csv'},'fad_k4',OUT/'devfit32_v34'/args.name)
    else:
        lock,rows=cohort()
        refs=dict(batch='cementtttt/sc203-c3-v34-e3-reference-clap32-r1',
                  e2_reference='vanthinhh/sc203-c3-v33-reference28-full-r3',
                  e2_clean='vanthinhh/sc203-c3-v33-clean-clap-r1',
                  exploration='vanthinhh/sc203-c3-v34-e3-reference-fad32-r1')
        spec=dict(lock=lock,rows=rows,**refs)
        kernels=list(refs.values())
        if args.resume:
            if not args.resume.startswith(args.owner+'/sc203-c3-v34-fad-k4-'):
                parser.error('Expected a previous independent FAD K4 on the same account')
            spec['resume']=args.resume
            kernels.append(args.resume)
        submit(args.owner,args.name,program(Path('src/lanes/c3/fad_k4_v34.py'),spec,'fad_k4'),
               kernels,timeout=43200)
