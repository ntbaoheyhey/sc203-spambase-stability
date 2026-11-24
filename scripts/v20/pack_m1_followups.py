"""Prospective M1 followups: sealed cheap gate, inherited caches, CPU only."""
import argparse
from pack_job import BASE,pack
from prepare_development import dev_bundle,read
from dev_analysis import check_records,gate


def main(step):
    files,spec=dev_bundle()
    files['dev_analysis.py']='scripts/v20/dev_analysis.py'
    spec['rows']=[r for r in read(BASE/'data/dev.json')['rows'] if r['role']=='dev-1']
    assert len(spec['rows'])==168
    if step=='learned':
        prior=BASE/'g2';data=read(prior/'collected/dev-results/result.json')
        assert data['status']=='CHEAP_COMPLETE'
        check_records(data['rows'],[r['id'] for r in spec['rows']])
        cheap=gate(data['rows'])
        assert not cheap['futility'],'Registered futility stop: no learned scores'
        files['learned_worker.py']='scripts/v20/learned_worker.py'
        entry='from learned_worker import main\nmain(bundle["spec"])'
        name='g2-learned'
    else:
        assert step=='report';prior=BASE/'g2-learned'
        data=read(prior/'collected/learned-dev/result.json')
        assert data['status'] in ('PASS_G2','FAIL_G2','STOP_FUTILITY')
        check_records(data['rows'],[r['id'] for r in spec['rows']])
        files['train_report.py']='scripts/v20/train_report.py'
        entry='from train_report import main\nmain(bundle["spec"])'
        name='g2-report'
    assert read(prior/'latest-status.json')['status']=='COMPLETE'
    spec['prior_result_kind']=data['status']
    ref=read(prior/'submission.json')['ref'].removeprefix('/code/')
    # G2 outputs include the imported G1, codec and ablation metric caches.
    print(pack(name,'aajayagh',files,
        'from kaggle_runtime import configure\nconfigure()\n'+entry,
        spec,timeout=43200,kernels=[ref]))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('step',choices=('learned','report'))
    main(p.parse_args().step)
