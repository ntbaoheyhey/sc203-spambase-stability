"""Disjoint complete-source scoring, only after every immutable input is ready."""
import argparse
import hashlib
import json
from pack_job import BASE, pack
from prepare_development import dev_bundle, completed_codec_scores


def read(path):
    return json.loads(path.read_text())


def main(shard):
    account=('aajayagh','lquangnhtt')[shard-1]
    suffix=str(shard)
    dependencies={
        'inputs-'+suffix+'-headerfix': 'prepared-audio/result.json',
        'generation-remaining-'+suffix: 'generated/result.json',
        'codec-generate-'+suffix: 'codec-generated/result.json',
        'ablation-generate-'+suffix: 'ablation-generated/result.json',
        'codec-comparison-'+suffix+'-tempfix': 'codec-comparison/result.json',
        'codec-ms-cpu-'+suffix: 'codec-ms-cpu/result.json',
        'visqol-setup-'+suffix+'-localefix': 'visqol-build/result.json',
    }
    if shard==1:
        dependencies.update({'generation-pilot':'generated/result.json','g1':'dev-results/result.json'})
    kernels=[]
    for name,path in dependencies.items():
        folder=BASE/name
        assert read(folder/'latest-status.json')['status']=='COMPLETE', name+' still unfinished'
        receipt=read(folder/'collected'/path)
        assert receipt['status'] in ('COMPLETE','PASS','COMPLETE_DESCRIPTIVE'),name
        kernels.append(read(folder/'submission.json')['ref'].removeprefix('/code/'))
    build=read(BASE/('visqol-setup-'+suffix+'-localefix')/'collected/visqol-build/result.json')
    pin={k:build[k] for k in ('version','source_commit','binary_sha256','model_sha256')}
    files,spec=dev_bundle()
    codec_folders=completed_codec_scores(shard)
    for name in ('ablation_score.py','ablation_metrics.py','codec_worker.py','sensitivity_worker.py','audit_metric_cache.py'):
        files[name]='scripts/v20/'+name
    manifest=BASE.parent/'v20c/ablation-manifest.json'
    rows=[r for r in read(manifest)['rows'] if r['role']=='dev-'+suffix]
    sources=sorted({r['source_id'] for r in rows}); assert len(sources)==20
    spec.update(visqol=pin,manifest_sha256=hashlib.sha256(manifest.read_bytes()).hexdigest())
    for chunk in range(4):
        selected=set(sources[chunk*5:(chunk+1)*5])
        subset=[r for r in rows if r['source_id'] in selected];assert len(subset)==35
        owners=[folder for folder in codec_folders if selected <=
            {r['source_id'] for r in read(folder/'inputs.json')['rows']}]
        assert len(owners)==1, 'Exactly one sealed codec-score owner per ablation source partition'
        codec_ref=read(owners[0]/'submission.json')['ref'].removeprefix('/code/')
        print(pack('ablation-score-'+suffix+'-'+str(chunk+1),account,files,
            'from kaggle_runtime import configure\nconfigure()\nfrom ablation_score import main\nmain(bundle["spec"])',
            dict(spec,rows=subset,source_partition=dict(shard=shard,chunk=chunk+1,sources=sorted(selected))),
            timeout=43200,kernels=kernels+[codec_ref]))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('shard',type=int,choices=(1,2))
    main(p.parse_args().shard)
