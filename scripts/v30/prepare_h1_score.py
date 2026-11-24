"""Bind four fixed TRAIN sources to existing baseline and new PR5 outputs."""
import argparse
import json
from pathlib import Path
import sys
sys.path[:0] = ['scripts/v30', 'scripts/v25']
from package_h1 import package, sha
from prepare_t0 import unpack
from prepare_ear_pair import verified


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--part', type=int, choices=range(16), required=True)
    args = parser.parse_args(); infer_part = args.part//4
    phase = 'pilot' if infer_part == 0 else f'scale-p{infer_part-1}'
    cp = Path('outputs/v26/cohorts/k1plus_train64.json'); cohort = json.loads(cp.read_text())
    ids = cohort['source_ids'][4*args.part:4*(args.part+1)]
    sp, sm, staged = verified(f'v26-k1plus-stage-{phase}-r1', 'fresh-stage/result.json')
    bp, bm, baseline = verified(f'v26-k1plus-inference-{phase}-r1', 'k1plus-inference/result.json')
    job = f'v30-h1-infer-p{infer_part}-r1'
    pp, pm, pr5 = verified(job, 'h1-inference/result.json')
    proof = Path('outputs/v30/provenance')/(job+'_verified.json')
    assert json.loads(proof.read_text())['result_sha256'] == sha(pp)
    assert all(m['account']=='aajayagh' for m in [sm, bm, pm])
    assert all(r['cohort_sha256']==sha(cp) for r in [staged, baseline, pr5])
    assert pr5['reused_inference']['result_sha256'] == sha(bp)
    stages = {r['source_id']:r for r in staged['rows']}
    old = {r['source_id']:r for r in baseline['rows']}
    new = {r['source_id']:r for r in pr5['rows']}
    entries=[]
    for sid in ids:
        source=stages[sid]; arms={}
        for arm in ['C','X']:
            arms[arm]=dict(path='fresh-stage/'+source[arm+'_file'],sha256=source[arm+'_sha256'],
                source_id=sid,frames=1323000,source_ref=sm['kernel_ref'])
        for arm in ['S_off','S_on']:
            pin=old[sid]['arms'][arm]
            arms[arm]=dict(path='k1plus-inference/'+pin['file'],sha256=pin['sha256'],
                source_id=sid,frames=1323000,source_ref=bm['kernel_ref'])
        pin=new[sid]['arms']['P5']
        assert pin['frames']==1323000 and new[sid]['arms']['P5K1']['sha256']==pin['sha256']
        arms['P5']=dict(path='h1-inference/'+pin['file'],sha256=pin['sha256'],
            source_id=sid,frames=1323000,source_ref=pm['kernel_ref'])
        entries.append(dict(item_id=source['id'],id=source['id'],source_id=sid,official_split='train',
            domain=source['vocal_class'],group=source['group'],input_group='+'.join(source['specifics']),arms=arms))
    template_path=Path('outputs/v25/jobs/v26-k1plus-score-scale-p0-p2-r1/run.py')
    template=unpack(template_path); files=template['files'].copy()
    paths=[Path('scripts/v30/h1_score_worker.py'),Path('scripts/v30/package_h1.py')]
    for path in paths: files[path.name]=path.read_text()
    spec={k:template['spec'][k] for k in ['offline_bootstrap','metric_pins','metric_sources','visqol','metric_cache_manifest_sha256']}
    spec.update(item='h1',phase='score',part=args.part,entries=entries,source_ids=ids,
        arms=['C','X','S_off','S_on','P5'],scoring_profile='decision',support_frames=1320960,
        support_id='common',output_root='h1-score',
        reused_inference=dict(baseline_ref=bm['kernel_ref'],baseline_sha256=sha(bp),pr5_ref=pm['kernel_ref'],pr5_sha256=sha(pp)))
    package(f'v30-h1-score-p{args.part:02d}-r1','scoring',files,spec,
        [cp,sp,bp,pp,proof,template_path,*paths,Path('scripts/v30/prepare_h1_score.py')],
        [sm['kernel_ref'],bm['kernel_ref'],pm['kernel_ref'],'lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110'],
        'h1-score','h1_score_worker')


if __name__=='__main__': main()
