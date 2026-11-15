"""Metadata-only K1 selection; no waveform or scientific calculation on Mac."""
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    output = Path('outputs/v25/cohorts/k1_train12.json')
    assert not output.exists(), 'The cohort is immutable once locked'
    pool_path = Path('outputs/v25/cohorts/train_pool.json')
    stage_path = Path('outputs/v25/jobs/train-c-batch-r3/collected/train-stage/result.json')
    label_path = Path('outputs/v25/jobs/t6-vocals-train198-r1/collected/v25-vocals/vocal_labels.csv')
    labels_result = json.loads(label_path.with_name('result.json').read_text())
    assert sha(label_path) == labels_result['labels_sha256']
    pool, stage = json.loads(pool_path.read_text()), json.loads(stage_path.read_text())
    assert stage['pool_sha256'] == sha(pool_path)
    eligible = {r['source_id']: r for r in stage['rows'] if r['eligible_for_cohort']}
    labels = list(csv.DictReader(label_path.open()))
    assert set(eligible) == {r['source_id'] for r in labels}
    assert all(r['clean_sha256'] == eligible[r['source_id']]['C_sha256'] for r in labels)
    def rank(tag, value):
        return hashlib.sha256(f'20261114:K1:{tag}:{value}'.encode()).hexdigest()
    sources = []
    for label in ['vocal', 'no_vocal']:
        candidates = [r['source_id'] for r in labels if r['vocal_class'] == label]
        for sid in sorted(candidates, key=lambda s: rank('source', s))[:6]:
            sources.append(dict(source_id=sid, vocal_class=label, clean=eligible[sid]))
    assert len(sources) == 12 and not ({r['source_id'] for r in sources} & set(pool['excluded_source_ids']))
    rows = []
    for source in sources:
        variants = [r for r in pool['rows'] if r['source_id'] == source['source_id']]
        assert len(variants) == 7 and len({(r['clip_start'], r['clip_end']) for r in variants}) == 1
        for kind, predicate in [('single', lambda r: int(r['id'].rsplit('deg', 1)[1]) <= 4),
                                ('multi', lambda r: int(r['id'].rsplit('deg', 1)[1]) >= 5)]:
            selected = min((r for r in variants if predicate(r)), key=lambda r: rank(kind, r['id']))
            rows.append(dict(selected, vocal_class=source['vocal_class'], variant_stratum=kind,
                             C_file=source['clean']['C_file'], C_sha256=source['clean']['C_sha256']))
    result = dict(status='LOCKED_K1_TRAIN12_24', created_utc=datetime.now(timezone.utc).isoformat(),
        seed=20261114, selection='SHA256 rank by source within T6 vocal/no_vocal; then single/multi variant',
        dataset_revision=pool['dataset_revision'], pool_sha256=sha(pool_path),
        clean_stage_sha256=sha(stage_path), labels_sha256=sha(label_path),
        excluded_sources=pool['excluded_sources'], source_ids=[r['source_id'] for r in sources], rows=rows,
        longform_status='UNAVAILABLE_IN_LOCKED_POOL', available_contiguous_90s=pool['available_contiguous_90s'],
        longform_note='Seven degradation variants share one 30 s interval; not consecutive source clips.',
        metric_calls=0, audio_accessed=False)
    output.write_text(json.dumps(result, indent=2, ensure_ascii=False)+'\n')
    print(json.dumps(dict(path=str(output), sources=12, items=24, vocal=6, no_vocal=6, sha256=sha(output))))


if __name__ == '__main__':
    main()
