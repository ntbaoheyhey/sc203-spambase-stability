"""Package fixed four-source H3 scores from verified native paired outputs."""
import argparse
import json
from pathlib import Path
import sys
sys.path[:0] = ['scripts/v30', 'scripts/v25']
from package_h3 import package, sha, OWNERS
from prepare_t0 import unpack
from prepare_ear_pair import verified


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('model', choices=OWNERS)
    parser.add_argument('--part', type=int, choices=range(4), required=True)
    args = parser.parse_args()
    cp = Path('outputs/v30/cohorts/h3_train16.json'); cohort = json.loads(cp.read_text())
    ids = cohort['source_ids'][4 * args.part:4 * (args.part + 1)]
    job = f'v30-h3-{args.model}-infer-r1'
    path, manifest, result = verified(job, 'h3-inference/result.json')
    proof = Path('outputs/v30/provenance') / (job + '_verified.json')
    assert json.loads(proof.read_text())['result_sha256'] == sha(path)
    assert result['source_ids'] == cohort['source_ids'] and result['n_sources'] == 16
    assert result['model'] == args.model and manifest['account'] == OWNERS[args.model]
    rows = {row['source_id']: row for row in result['rows']}
    stage_path, _, stage = verified('v26-k1plus-stage-pilot-r1', 'fresh-stage/result.json')
    metadata = {row['source_id']: row for row in stage['rows']}
    entries = []
    for sid in ids:
        row = rows[sid]; item = metadata[sid]; arms = {}
        assert row['item_id'] == item['id'] and row['input_seconds'] == 28
        for arm, pin in dict(row['reference_pins'], **row['arms']).items():
            arms[arm] = dict(path='h3-inference/' + pin['file'], sha256=pin['sha256'],
                source_id=sid, frames=pin['frames'], source_ref=manifest['kernel_ref'])
        assert set(arms) == {'C', 'X', 'S_off', 'S_on'}
        entries.append(dict(item_id=item['id'], id=item['id'], source_id=sid,
            official_split='train', domain=item['vocal_class'], group=item['group'],
            input_group='+'.join(item['specifics']), input_frames=1234800, arms=arms))
    template_path = Path('outputs/v25/jobs/v26-k1plus-score-scale-p0-p2-r1/run.py')
    template = unpack(template_path); files = template['files'].copy()
    paths = [Path('scripts/v30/h3_score_worker.py'), Path('scripts/v30/h3_score_entry.py')]
    files.update({p.name: p.read_text() for p in paths})
    spec = {key: template['spec'][key] for key in ['offline_bootstrap', 'metric_pins',
        'metric_sources', 'visqol', 'metric_cache_manifest_sha256']}
    spec.update(item='h3', phase='score', part=args.part, entries=entries, source_ids=ids,
        arms=['C', 'X', 'S_off', 'S_on'], scoring_profile='decision',
        support_frames=1234800, support_id='h3_' + args.model, output_root='h3-score',
        inference_sha256=sha(path))
    package(f'v30-h3-{args.model}-score-p{args.part}-r1', 'scoring', args.model, files, spec,
        [cp, path, proof, stage_path, template_path, *paths, Path('scripts/v30/prepare_h3_score.py')],
        [manifest['kernel_ref'], 'lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110'],
        'h3-score', 'h3_score_entry',
        datasets=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'])


if __name__ == '__main__': main()
