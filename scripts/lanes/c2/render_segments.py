"""Checkpoint completed source groups within one Kaggle render session."""
from argparse import Namespace
import json
from pathlib import Path
import time


def render_segments(spec, args, working, render, started):
    finished = []
    wall_per_segment = []
    progress_dir = working / 'iad-render-runtime'
    for part in spec['segments']:
        # Preserve completed audio on Kaggle by yielding before the server limit.
        if wall_per_segment and time.monotonic() - started + max(wall_per_segment) * 1.25 + 180 >= spec['timeout_s']:
            break
        before = time.monotonic()
        dest = working / part['name']
        current = dict(args, row_start=part['row_start'], row_count=len(part['row_ids']), output=str(dest))
        if part.get('latent'):
            release = part['latent']
            latent = find_input('c3-v33-latents/result.json', release['result_sha256'])
            current.update(latent_manifest=str(latent), latent_data_root=str(latent.parent),
                           latent_manifest_sha256=release['result_sha256'], latent_kernel_ref=release['kernel_ref'])
        result = render(Namespace(**current))
        request = json.loads((dest / 'scoring_request.json').read_text())
        sources = {str(item['source_id']) for item in request['items']}
        ids = [item['row_id'] for item in request['items']]
        expected = {(row_id, arm) for row_id in ids for arm in request['candidate_arms']}
        actual = {(row['row_id'], row['arm']) for row in result['rows']}
        if (ids != part['row_ids'] or actual != expected or len(actual) != len(result['rows'])
                or result['checkpoint_sha256'] != spec['training']['checkpoint_sha256']
                or result['checkpoint_step'] != spec['training']['steps'] or len(sources) != part['n_sources']):
            raise ValueError('Incomplete cohort, strength sweep or wrong checkpoint in ' + part['name'])
        finished.append(dict(name=part['name'], sources=sorted(sources), n_pairs=len(ids),
                             n_outputs=len(actual), scoring_request=part['name'] + '/scoring_request.json'))
        wall_per_segment.append(time.monotonic() - before)
        snapshot = dict(status='PARTIAL_RENDER', segments=finished, kernel_ref=spec['kernel_ref'],
                        checkpoint_sha256=result['checkpoint_sha256'], x_source=args.get('x_source','x'))
        target = progress_dir / 'progress.json'
        temp = target.with_suffix('.tmp')
        temp.write_text(json.dumps(snapshot, indent=2) + '\n')
        temp.replace(target)
        print(json.dumps(dict(completed=part['name'], pairs=len(ids), waveforms=len(actual))), flush=True)
    return dict(status='COMPLETE_IAD_RENDER' if len(finished)==len(spec['segments']) else 'PARTIAL_RENDER',
                segments=finished, n_sources=len({s for p in finished for s in p['sources']}),
                n_pairs=sum(p['n_pairs'] for p in finished), n_rows=sum(p['n_outputs'] for p in finished),
                checkpoint_sha256=spec['training']['checkpoint_sha256'], wall_s=time.monotonic()-started,
                code_commit=spec['code_commit'], quality_metrics_computed=0)
