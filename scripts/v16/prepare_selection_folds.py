"""Metadata-only source folds; no audio, target features, trials or selection."""
from common import *
from collections import Counter, defaultdict
import csv


def assign(rows, k, salt):
    sources = defaultdict(list)
    for r in rows: sources[str(r['source_id'])].append(r)
    strata = defaultdict(list)
    for sid, values in sources.items():
        key = tuple(sorted({r['group'] for r in values}))
        strata[key].append(sid)
    counts = Counter(); group_counts = defaultdict(Counter); folds = {}
    for group in sorted(strata):
        order = sorted(strata[group], key=lambda s: hashlib.sha256((s + salt).encode()).hexdigest())
        for sid in order:
            fold = min(range(k), key=lambda f: (group_counts[group][f], counts[f], f))
            folds[sid] = fold; counts[fold] += 1; group_counts[group][fold] += 1
    return folds


def coverage(rows):
    return dict(samples=len(rows), sources=len({str(r['source_id']) for r in rows}),
                labels=dict(Counter(a for r in rows for a in r['specifics'])),
                groups=dict(Counter(r['group'] for r in rows)))


def main():
    ctx = launch('selection-folds-prospective', __file__, parameters=dict(
        metadata_only=True, outer_folds=5, inner_folds=4, trials_total_maximum=150,
        sampler_seeds=list(range(20261108,20261113)), new_methods_scored=False))
    dest = OUT / 'selection-folds-prospective'; dest.mkdir()
    spec_path = OUT / 'kaggle-val64/spec.json'; spec = read(spec_path)
    rows = spec['rows']
    assert len(rows) == len({r['id'] for r in rows}) == len({r['source_id'] for r in rows}) == 64
    assert all(r['official_split'] == 'val' for r in rows)
    # These metadata-only identities already have a verified split audit.
    run_ids = {r['source_id'] for r in csv.DictReader((OUT/'local-only/run1400_handoff_light/manifest1400.csv').open())}
    assert not ({r['source_id'] for r in rows} & run_ids)
    for r in rows:
        if not isinstance(r['specifics'], list):
            raise ValueError('Expected pre-parsed specifics list from pinned generation manifest')
    outer = assign(rows, 5, 'v16-outer-source-fold')
    folds = []; manifest = []
    for r in rows:
        manifest.append(dict(sample_id=r['id'], source_id=r['source_id'], official_split=r['official_split'],
                             group=r['group'], specifics=r['specifics'], prompt=r['prompt'],
                             outer_fold=outer[r['source_id']]))
    for f in range(5):
        fit = [r for r in rows if outer[r['source_id']] != f]
        held = [r for r in rows if outer[r['source_id']] == f]
        inner = assign(fit, 4, 'v16-inner-source-fold-' + str(f))
        assert {r['source_id'] for r in fit}.isdisjoint({r['source_id'] for r in held})
        partitions = []
        for j in range(4):
            train = [r for r in fit if inner[r['source_id']] != j]
            valid = [r for r in fit if inner[r['source_id']] == j]
            assert {r['source_id'] for r in train}.isdisjoint({r['source_id'] for r in valid})
            assert len(train) + len(valid) == len(fit)
            partitions.append(dict(inner_fold=j, fitting_sources=sorted({r['source_id'] for r in train}),
                held_out_sources=sorted({r['source_id'] for r in valid}), fitting_coverage=coverage(train),
                held_out_coverage=coverage(valid)))
        folds.append(dict(outer_fold=f, sampler_seed=20261108+f, trials_maximum=30,
            fitting_sources=sorted({r['source_id'] for r in fit}), held_out_sources=sorted({r['source_id'] for r in held}),
            fitting_coverage=coverage(fit), held_out_coverage=coverage(held), inner_partitions=partitions))
    put(dest/'intent.json', dict(utc=now(), inputs=[artifact(spec_path),artifact(DOCS/'WS5_PROSPECTIVE_SELECTION.md')],
        parameters=ctx['parameters']))
    put(dest/'folds.json', dict(rows=manifest, folds=folds, algorithm='source hash within group, minimum group count/total count/fold ID'))
    result = dict(utc=now(), status='PASS_METADATA_ONLY', coverage=coverage(rows),
        outer_held_out_sizes=[f['held_out_coverage']['sources'] for f in folds],
        source_leakage=False, run1400_source_overlap=0, audio_read=False, trials_started=0,
        selected_configuration=None, frozen_selection_created=False, gates_unchanged=True)
    put(dest/'result.json',result)
    record(ctx,'v16_selection_folds_prospective',[dest/'intent.json',dest/'folds.json',dest/'result.json'],
           status=result['status'],split='official_val_metadata')
    print(json.dumps(result))


if __name__ == '__main__': main()
