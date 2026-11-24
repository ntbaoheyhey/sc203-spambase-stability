"""Fixed metadata shards over all three separators; no numerical execution."""
import argparse
import json
from pathlib import Path
import sys
sys.path[:0]=['scripts/v29','scripts/v25']
from package_localisation import package,sha
from prepare_t0 import unpack
from prepare_ear_pair import verified
from localisation_routing import PLAN, ATTEMPTS, owner_for, score_job


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--kind',choices=['core','supplement'],default='core')
    parser.add_argument('--part',type=int,required=True)
    args=parser.parse_args();assert 0<=args.part<(30 if args.kind=='core' else 60)
    cp=Path('outputs/v29/cohorts/test60.json');cohort=json.loads(cp.read_text())
    source_ids=(cohort['source_ids'][2*args.part:2*args.part+2] if args.kind=='core'
        else cohort['source_ids'][args.part:args.part+1])
    stage_path,stage_m,stage=verified('v29-test-stage-r1','v29-test-stage/result.json')
    selection_path=Path('outputs/v29/provenance/train_selection_residual_v29b.json')
    selection=json.loads(selection_path.read_text())
    index_path=Path('outputs/v29/provenance/test_inference_index.json')
    index=json.loads(index_path.read_text())
    assert index['cohort_sha256']==sha(cp) and index['selection_sha256']==sha(selection_path)
    inputs=[stage_path,index_path];kernels=[stage_m['kernel_ref']];separations={}
    for model in selection['selected_models']:
        job=index['jobs'][model]
        p,m,r=verified(job,'v29-test-separation/result.json')
        proof=Path('outputs/v29/provenance')/(job+'_verified.json')
        pr=json.loads(proof.read_text());assert pr['result_sha256']==sha(p)
        assert r['source_ids']==cohort['source_ids'] and r['selection_sha256']==sha(selection_path)
        separations[model]=dict(sha256=sha(p),kernel_ref=m['kernel_ref'])
        kernels.append(m['kernel_ref']);inputs += [p,proof]
    template_path=Path('outputs/v25/jobs/v26-k1plus-score-scale-p0-p2-r1/run.py')
    template=unpack(template_path);files=template['files'].copy()
    paths=[Path('scripts/v29/localisation_metric_helpers.py'),
        Path('scripts/v29/localisation_'+args.kind+'_worker.py')]
    if args.kind=='supplement':
        paths.append(Path('scripts/v29/localisation_features.py'))
    for p in paths:files[p.name]=p.read_text()
    spec={k:template['spec'][k] for k in ['offline_bootstrap','metric_pins','metric_sources','visqol','metric_cache_manifest_sha256']}
    spec.update(entrypoint='localisation_'+args.kind+'_worker',separations=separations,source_ids=source_ids,
        stage_sha256=sha(stage_path),calibration=selection['calibration'],part=args.part)
    if args.kind=='supplement':
        pin=Path('outputs/v29/provenance/librosa0102_wheel.json');inputs.append(pin)
        spec['feature_wheel']=json.loads(pin.read_text())['wheel']
    kernels.append('lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110')
    job=score_job(args.kind,args.part)
    previous=None;attempt=1
    if job.endswith('-r2'):
        old=json.loads((Path('outputs/v25/jobs')/(job[:-2]+'r1')/'manifest.json').read_text())
        assert old['status'] in ['ERROR','SUPERSEDED_PRE_SUBMIT'], 'Wait for original exact ref to terminate'
        assert old['status']=='SUPERSEDED_PRE_SUBMIT' or old['end_utc'], 'Dispatcher must collect failure first'
        previous=old['kernel_ref'];attempt=2
    package(job,'test_scoring',files,spec,
        [*inputs,*paths,template_path,PLAN,ATTEMPTS,Path('scripts/v29/localisation_routing.py'),Path('scripts/v29/prepare_localisation_score.py'),
         Path('docs/v29/LOCALISATION_IMPLEMENTATION.md')],
        kernels,['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'],
        result_root='v29-localisation-'+args.kind,timeout=43200,source_ids=source_ids,
        internet=args.kind=='supplement',owner=owner_for(args.kind,args.part),
        attempt=attempt,previous_failed_ref=previous)


if __name__=='__main__':main()
