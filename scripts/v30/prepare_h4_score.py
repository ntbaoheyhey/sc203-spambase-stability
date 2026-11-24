"""Bind H4 factorial cells to the frozen metric evaluator, four sources per job."""
import argparse
import json
from pathlib import Path
import sys
sys.path[:0] = ['scripts/v25','scripts/v30']
from prepare_t0 import unpack
from prepare_ear_pair import verified
from package_h4 import package, sha


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--part',type=int,choices=range(4),required=True)
    args = parser.parse_args()
    cp = Path('outputs/v30/cohorts/h4_train16.json'); cohort = json.loads(cp.read_text())
    ids = cohort['source_ids'][4*args.part:4*(args.part+1)]
    ip, im, inference = verified('v30-h4-infer-r2','h4-inference/result.json')
    proof = Path('outputs/v30/provenance/v30-h4-infer-r2_verified.json')
    assert json.loads(proof.read_text())['result_sha256'] == sha(ip)
    assert inference['source_ids'] == cohort['source_ids'] and inference['n_sources'] == 16
    sp, sm, stage = verified('v26-k1plus-stage-pilot-r1','fresh-stage/result.json')
    bp, bm, baseline = verified('v26-k1plus-inference-pilot-r1','k1plus-inference/result.json')
    meta = {r['source_id']:r for r in stage['rows']}
    old = {r['source_id']:r for r in baseline['rows']}
    new = {r['source_id']:r for r in inference['rows']}; entries = []
    for sid in ids:
        item = meta[sid]; arms = {}
        for arm in ['C','X']:
            arms[arm] = dict(path='fresh-stage/'+item[arm+'_file'],sha256=item[arm+'_sha256'],
                source_id=sid,frames=1323000,source_ref=sm['kernel_ref'])
        pin = old[sid]['arms']['S_off']
        arms['Z1'] = dict(path='k1plus-inference/'+pin['file'],sha256=pin['sha256'],
            source_id=sid,frames=1323000,source_ref=bm['kernel_ref'])
        assert new[sid]['baseline']['sha256'] == pin['sha256']
        for arm in ['Z0','R1','R0']:
            pin = new[sid]['arms'][arm]
            arms[arm] = dict(path='h4-inference/'+pin['file'],sha256=pin['sha256'],
                source_id=sid,frames=pin['frames'],source_ref=im['kernel_ref'])
        entries.append(dict(item_id=item['id'],id=item['id'],source_id=sid,official_split='train',
            domain=item['vocal_class'],group=item['group'],input_group='+'.join(item['specifics']),
            input_frames=1323000,arms=arms))
    tp = Path('outputs/v25/jobs/v26-k1plus-score-scale-p0-p2-r1/run.py'); template = unpack(tp)
    files = template['files'].copy()
    paths = [Path('scripts/v30')/n for n in ['h4_score_worker.py','h4_score_entry.py']]
    files.update({p.name:p.read_text() for p in paths})
    spec = {key:template['spec'][key] for key in ['offline_bootstrap','metric_pins','metric_sources','visqol','metric_cache_manifest_sha256']}
    spec.update(item='h4',phase='score',part=args.part,entries=entries,source_ids=ids,
        arms=['C','X','Z1','Z0','R1','R0'],scoring_profile='decision',support_frames=1320960,
        support_id='h4_sonicmaster',output_root='h4-score',inference_sha256=sha(ip))
    package(f'v30-h4-score-p{args.part}-r1','scoring','sonicmaster',files,spec,
        [cp,ip,proof,sp,bp,tp,*paths,Path('scripts/v30/prepare_h4_score.py')],
        [im['kernel_ref'],sm['kernel_ref'],bm['kernel_ref'],'lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110'],
        'h4-score','h4_score_entry',datasets=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'])


if __name__ == '__main__': main()
