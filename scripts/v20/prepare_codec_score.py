"""Full-support codec description, no fresh-test target or outcome selection."""
import argparse
from pack_job import pack, BASE
from prepare_phase_b_jobs import read, metric_bundle
from prepare_development import dev_bundle


def main(cohort, shard, parts=2):
    files,spec=dev_bundle()
    files['codec_worker.py']='scripts/v20/codec_worker.py'
    spec.update(mode='score',cohort=cohort)
    if cohort=='run1400':
        assert parts in (2,4) and 1<=shard<=parts
        assert read(BASE/'codec-generate-1/collected/codec-generated/result.json')['status']=='COMPLETE'
        assert read(BASE/'calibration50-aliasfix/collected/calibration/result.json')['status']=='COMPLETE_DESCRIPTIVE'
        rows=read(BASE.parent/'official-execution-preflight-v2/test_manifest.json')['rows']
        sources=sorted({r['source_id'] for r in rows})[shard-1::parts]
        spec['rows']=[dict(sample_id=r['sample_id'],source_id=r['source_id'],audio=r['audio'],
            attributes=r['attributes'],official_split='test') for r in rows if r['source_id'] in sources]
        assert len(sources)==200//parts and len(spec['rows'])==1400//parts
        spec['source_partition']=dict(parts=parts,shard=shard,sources=sources)
        for prior in BASE.glob('codec-score-run1400*/inputs.json'):
            owned=read(prior)['source_partition']
            assert owned['parts']==parts, 'Never mix two-part and four-part layouts'
            assert not set(owned['sources'])&set(sources), 'Source already assigned to a scoring bundle'
        account='aajayagh'
        kernels=[account+'/sonicmaster-1400-infer-'+str(i) for i in range(1,5)]
        kernels += [account+'/sc203-v20-codec-generate-1-20261110',account+'/sc203-v20-calibration50-aliasfix-20261110']
    else:
        assert cohort=='dev' and shard in (1,2) and parts==2
        account=('aajayagh','lquangnhtt')[shard-1]
        rows=read(BASE/'data/dev.json')['rows']
        spec['rows']=[dict(sample_id=r['id'],source_id=r['source_id'],attributes=r['specifics'],
            official_split='train') for r in rows if r['role']=='dev-'+str(shard)]
        assert len(spec['rows'])==168
        gen=BASE/('generation-remaining-'+str(shard))
        assert read(gen/'collected/generated/result.json')['status']=='COMPLETE'
        kernels=[account+'/sc203-v20-'+name+'-20261110' for name in
            ('inputs-'+str(shard)+'-headerfix','generation-remaining-'+str(shard),'codec-generate-'+str(shard))]
        if shard==1:
            # Reuse G1; later G2 imports this cache and never repeats X/V/S.
            assert read(BASE/'g1/collected/dev-results/result.json')['status'] in ('PASS','FAIL_G1')
            kernels += [account+'/sc203-v20-generation-pilot-20261110',account+'/sc203-v20-g1-20261110']
    suffix=('-4part' if cohort=='run1400' and parts==4 else '')
    print(pack('codec-score-'+cohort+suffix+'-'+str(shard),account,files,
        'from kaggle_runtime import configure\nconfigure()\nfrom codec_worker import main\nmain(bundle["spec"])',
        spec,timeout=43200,kernels=kernels))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('cohort',choices=['run1400','dev']);p.add_argument('shard',type=int)
    p.add_argument('--parts',type=int,choices=(2,4),default=2)
    a=p.parse_args();main(a.cohort,a.shard,a.parts)
