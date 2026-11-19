"""Package four fixed TRAIN sources at one preregistered length, metadata only."""
import argparse
import json
from pathlib import Path
import sys
sys.path[:0] = ['scripts/v30', 'scripts/v25']
from package_h2 import package, sha
from prepare_t0 import unpack
from prepare_ear_pair import verified

LENGTHS = {'10':441000, '20':882000, '20.1':886410, '25':1102500, '29.9':1318590, '30':1323000}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--length', choices=LENGTHS, required=True)
    parser.add_argument('--part', type=int, choices=range(4), required=True)
    args = parser.parse_args()
    cp = Path('outputs/v26/cohorts/k1plus_train64.json'); cohort = json.loads(cp.read_text())
    ids = cohort['source_ids'][4*args.part:4*(args.part+1)]
    sp, sm, stage = verified('v26-k1plus-stage-pilot-r1', 'fresh-stage/result.json')
    bp, bm, baseline = verified('v26-k1plus-inference-pilot-r1', 'k1plus-inference/result.json')
    job = f'v30-h2-length-infer-p{args.part//2}-r1'
    ip, im, inferred = verified(job, 'h2-length-inference/result.json')
    proof = Path('outputs/v30/provenance') / (job + '_verified.json')
    assert json.loads(proof.read_text())['result_sha256'] == sha(ip)
    assert inferred['reused_inference']['result_sha256'] == sha(bp)
    assert inferred['stage_sha256'] == sha(sp)
    assert all(m['account'] == 'aajayagh' for m in [sm, bm, im])
    stages = {row['source_id']: row for row in stage['rows']}
    rows = {row['source_id']: row for row in inferred['rows']}
    entries = []
    for sid in ids:
        source = stages[sid]; length = rows[sid]['lengths'][args.length]; arms = {}
        assert length['input_frames'] == LENGTHS[args.length]
        for arm in ['C', 'X']:
            arms[arm] = dict(path='fresh-stage/' + source[arm+'_file'], sha256=source[arm+'_sha256'],
                source_id=sid, frames=1323000, source_ref=sm['kernel_ref'])
        for arm in ['S_off', 'S_on']:
            pin = length['arms'][arm]
            arms[arm] = dict(path=pin['file'], sha256=pin['sha256'], source_id=sid,
                frames=pin['frames'], source_ref=pin['source_ref'])
        entries.append(dict(item_id=source['id'], id=source['id'], source_id=sid,
            official_split='train', domain=source['vocal_class'], group=source['group'],
            input_group='+'.join(source['specifics']), input_frames=LENGTHS[args.length], arms=arms))
    template_path = Path('outputs/v25/jobs/v26-k1plus-score-scale-p0-p2-r1/run.py')
    template = unpack(template_path); files = template['files'].copy()
    paths = [Path('scripts/v30/h2_length_score_worker.py'), Path('scripts/v30/h2_length_score_entry.py')]
    for path in paths: files[path.name] = path.read_text()
    spec = {key: template['spec'][key] for key in ['offline_bootstrap', 'metric_pins',
        'metric_sources', 'visqol', 'metric_cache_manifest_sha256']}
    spec.update(item='h2', phase='score', part=args.part, entries=entries, source_ids=ids,
        arms=['C', 'X', 'S_off', 'S_on'], scoring_profile='decision',
        support_frames=min(LENGTHS[args.length], 1320960), support_id='h2_length_'+args.length,
        length_label=args.length, output_root='h2-length-score',
        inference_sha256=sha(ip), reused_inference_sha256=sha(bp))
    name = f'v30-h2-length-score-l{args.length.replace(".", "p")}-p{args.part}-r1'
    package(name, 'scoring', files, spec,
        [cp, sp, bp, ip, proof, template_path, *paths, Path('scripts/v30/prepare_h2_length_score.py')],
        [sm['kernel_ref'], bm['kernel_ref'], im['kernel_ref'],
         'lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110'],
        'h2-length-score', 'h2_length_score_entry')


if __name__ == '__main__': main()
