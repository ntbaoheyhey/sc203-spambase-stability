"""Bind four disjoint POST shards to the existing equal-source paired worker."""
import argparse
import json
from pathlib import Path
from prepare_paired_e2_v33 import bound_score, sha
from package_v33 import package


def main(args):
    jobs = ['c3-v33-post-p%03d-fast-r1' % i for i in range(1, 5)]
    pins, originals, inputs = [], [], []
    for job in jobs + ['c3-v33-blend-m1-fast-r1']:
        pin, original, paths = bound_score(job)
        pins.append(pin); originals.append(original); inputs.extend(paths)
    sources = originals[0]['source_hashes']
    assert all(original['source_hashes'] == sources for original in originals)
    assert all(pin['candidate_arms'] == ['S', 'POST'] for pin in pins[:4])
    canonical = {}
    for original in originals[:4]:
        assert len(original['items']) == 7
        for item in original['items']:
            assert item['row_id'] not in canonical, 'POST source shards overlap'
            canonical[item['row_id']] = item
    assert len(canonical) == 28 and len({item['source_id'] for item in canonical.values()}) == 4
    assert set(canonical) == set(pins[4]['audio_pins_by_row'])
    rows_path = Path('outputs/lanes/c3/splits_v33/DEV_FIT_rows.jsonl')
    rows = list(map(json.loads, rows_path.read_text().splitlines()))
    cohort = dict(kind='Metadata cohort manifest; original request hashes are not rewritten',
                  score_requests=[dict(job=pin['job'], request_sha256=pin['request_sha256']) for pin in pins[:4]],
                  items=list(canonical.values()))
    worker = Path('src/lanes/c3/aggregate_paired_e2_v33.py')
    spec = dict(summary_kind='POST', cohort_manifest=cohort, score_results=pins[:4], cohort_baseline=pins[4],
                numerical_source_hashes=sources, canonical_items=list(canonical.values()),
                canonical_request_sha256=sha(json.dumps(cohort, sort_keys=True).encode()),
                split_lock_sha256=originals[0]['split_lock_sha256'], arms=['S', 'POST'],
                contrasts=[dict(candidate='S', reference='S'), dict(candidate='POST', reference='S')],
                seed=20261120, bootstrap_draws=10000,
                strata=dict(group=sorted({g for row in rows for g in row['groups']}),
                            type=sorted({t for row in rows for t in row['types']}),
                            vocal_label=sorted({row['vocal_label'] for row in rows})))
    inputs += [str(rows_path), 'scripts/lanes/c3/prepare_post_summary_v33.py',
               'scripts/lanes/c3/prepare_paired_e2_v33.py', 'scripts/lanes/c3/package_v33.py',
               'docs/lanes/c3/learn/D4_power.md']
    package(args.name, args.account, {str(worker): worker.read_text()}, spec, inputs,
            entrypoint='src.lanes.c3.aggregate_paired_e2_v33', result_root='c3-v33-paired-summary',
            task='D.7', kernels=[pin['kernel_ref'] for pin in pins])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--name', required=True)
    parser.add_argument('--account', default='vanthinhh')
    main(parser.parse_args())
