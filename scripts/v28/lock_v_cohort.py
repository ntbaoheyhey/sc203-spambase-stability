"""Metadata-only V allocation from verified C-only recruitment; no waveform work."""
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import sys
sys.path[:0] = ['scripts/v25', 'scripts/v26']
from prepare_ear_pair import verified
from lock_fresh_cohorts import source_ids

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def rank(value):
    return hashlib.sha256(('20261117:' + value).encode()).hexdigest()

def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    target = Path('outputs/v28/cohorts/v_train72.json')
    assert not target.exists(), 'Never overwrite a locked cohort'
    cp = Path('outputs/v26/cohorts/train_pool_extension_b2.json')
    frame = json.loads(cp.read_text())
    excluded = set(frame['excluded_source_ids'])
    inputs = [dict(ref=str(cp), sha256=sha(cp))]
    labels, clean, recruitment = {}, {}, {}
    for i in range(4):
        sp, sm, sr = verified(f'v26-train-c-b2-p{i}-r1', 'train-stage/result.json')
        lp, lm, lr = verified(f'v26-t6-extension-b2-p{i}-r1', 'v25-vocals/result.json')
        assert sm['account'] == lm['account'] == 'lquangnhtt'
        per = lp.with_name('per_source.jsonl')
        assert any(o['path'] == str(per) and o['sha256'] == sha(per) for o in lm['outputs'])
        assert sr['pool_sha256'] == sha(cp) and sr['dataset_revision'] == frame['dataset_revision']
        eligible = {r['source_id']: r for r in sr['rows'] if r['eligible_for_cohort']}
        current = {r['source_id']: r for r in map(json.loads, per.read_text().splitlines())}
        assert set(current) == set(eligible) and not set(current).intersection(labels)
        for sid, label in current.items():
            row = eligible[sid]
            assert label['split'] == 'train' and label['clean_sha256'] == row['C_sha256']
            clean[sid] = dict(C_file=row['C_file'], C_sha256=row['C_sha256'],
                clean_stage_ref=sm['kernel_ref'], clean_stage_sha256=sha(sp),
                label_ref=lm['kernel_ref'], label_result_sha256=sha(lp))
        labels.update(current)
        recruitment[lm['kernel_ref'].split('/sc203-')[1]] = current
        inputs.extend(dict(ref=str(p), sha256=sha(p)) for p in [sp, lp, per])
    before = {r['path']: r['sha256'] for r in frame['input_pins']}
    for p in sorted(Path('outputs').glob('v2*/cohorts/*.json')):
        if p == cp:
            continue
        digest = sha(p)
        if before.get(str(p)) != digest:
            excluded.update(source_ids(json.loads(p.read_text())))
        inputs.append(dict(ref=str(p), sha256=digest))
    registries = [Path('outputs/v25/RUN_REGISTRY.csv'),
        *sorted(Path('outputs/v25/RUN_REGISTRY.parts').glob('*.csv')),
        *sorted(Path('registry').glob('*.jsonl'))]
    for p in registries:
        digest = sha(p)
        inputs.append(dict(ref=str(p), sha256=digest))
        if before.get(str(p)) == digest:
            continue
        with p.open() as stream:
            rows = csv.DictReader(stream) if p.suffix == '.csv' else (json.loads(l) for l in stream if l.strip())
            for row in rows:
                params = json.loads(row['other_params_json']) if row.get('other_params_json') else {}
                sid = str(params.get('source_id', ''))
                job = row.get('job')
                if job in recruitment:
                    assert params.get('operation') == 'stem_analysis' and sid in recruitment[job]
                    assert params['waveform_sha256'] == recruitment[job][sid]['clean_sha256']
                    continue
                excluded.update(source_ids(row))
                excluded.update(source_ids(params))
    available = {s for s, l in labels.items() if l['vocal_class'] == 'vocal' and s not in excluded}
    options = {s: [] for s in available}
    for row in frame['rows']:
        if row['source_id'] in available and row['group'] in ['EQ', 'Reverb']:
            assert row['official_split'] == 'train'
            options[row['source_id']].append(dict(row, **clean[row['source_id']], vocal_class='vocal', stratum=row['group']))
    counts = {g: sum(any(r['group'] == g for r in options[s]) for s in available) for g in ['EQ', 'Reverb']}
    selected, phases = [], {}
    for phase, per_group in [('diagnostic', 4), ('pilot', 8), ('scale', 24)]:
        current = []
        for group in ['EQ', 'Reverb']:
            ids = sorted((s for s in available if any(r['group'] == group for r in options[s])), key=rank)
            if len(ids) < per_group:
                Path('outputs/v28/provenance/v_cohort_feasibility.json').write_text(json.dumps(dict(
                    status='INSUFFICIENT_EXISTING_FRAME', phase=phase, group=group,
                    available_counts=counts, cohort_written=False, restoration_scores_read=0), indent=2)+'\n')
                raise RuntimeError('Existing metadata frame cannot fill locked V quotas')
            for sid in ids[:per_group]:
                row = min((r for r in options[sid] if r['group'] == group), key=lambda r: rank(r['id']))
                current.append(row)
                available.remove(sid)
        current.sort(key=lambda r: rank(r['source_id']))
        phases[phase] = [r['source_id'] for r in current]
        selected.extend(current)
    assert len(selected) == len({r['source_id'] for r in selected}) == 72
    assert not {r['source_id'] for r in selected}.intersection(excluded)
    for p in [Path('docs/v28/V_SCOPE.md'), Path('docs/v28/prereg/V0_DIAGNOSTIC.md')]:
        inputs.append(dict(ref=str(p), sha256=sha(p)))
    result = dict(status='LOCKED_FRESH_TRAIN_V_COHORT', utc=datetime.now(timezone.utc).isoformat(),
        item='v0', seed=20261117, dataset_revision=frame['dataset_revision'],
        sampling_frame_sha256=sha(cp), recruitment_owner='lquangnhtt',
        source_ids=[r['source_id'] for r in selected], phase_source_ids=phases, rows=selected,
        excluded_source_ids=sorted(excluded), input_pins=inputs, available_counts_before=counts,
        selection='diagnostic4+4, pilot8+8, scale24+24; group order EQ then Reverb; earliest source SHA rank and earliest variant rank; no quality selection',
        metric_calls=0, restoration_scores_read=0, audio_accessed=False)
    target.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(dict(path=str(target), sha256=sha(target), sources=72, phases={k:len(v) for k,v in phases.items()}, available_counts=counts)))

if __name__ == '__main__':
    main()
