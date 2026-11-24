"""Lock v29 metadata only. Never read waveforms, model weights or quality scores."""
from collections import Counter
from datetime import datetime, timezone
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v25']
from prepare_ear_pair import verified
from prepare_t0 import unpack

GROUPS = ['Amplitude-single', 'Dynamics-single', 'EQ-single', 'Multi',
          'Reverb-single', 'Stereo-single']
CLASSES = ['vocal', 'no_vocal']


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def table(path):
    with Path(path).open(newline='') as stream:
        return list(csv.DictReader(stream))


def pin(path):
    return dict(path=str(path), sha256=sha(path))


def write_new(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x') as stream:
        stream.write(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + '\n')


def check_manifest_file(manifest, path):
    matches = [p for p in manifest['outputs'] if p['path'] == str(path)]
    assert len(matches) == 1 and matches[0]['sha256'] == sha(path)
    assert matches[0]['bytes'] == Path(path).stat().st_size


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assert shutil.disk_usage('.').free >= 50_000_000_000
    assert subprocess.check_output(['git', 'branch', '--show-current'], text=True).strip() == 'research-v5-panel'
    for name in ['test60.json', 'train24.json']:
        assert not (Path('outputs/v29/cohorts') / name).exists(), 'Locked cohort is immutable'
    now = datetime.now(timezone.utc).isoformat()
    sample_path = Path('outputs/v25/sample_192.csv')
    item_path = Path('outputs/v24/test_items_7000.csv')
    clean_path = Path('outputs/v24/source_audio_1000.json')
    label_path = Path('outputs/v25/vocal_labels.csv')
    sample = table(sample_path)
    sp, sm, sample_result = verified('w1-sample-r1', 'w1-sample/result.json')
    ap, am, audio = verified('w1-audio-aajayagh-r2', 'w1-audio/result.json')
    assert sample_result['sample_sha256'] == audio['sample_sha256'] == sha(sample_path)
    sample_script = Path('outputs/v25/jobs/w1-sample-r1/run.py')
    assert sha(sample_script) == sm['script_sha256']
    sample_payload = unpack(sample_script)
    serialization = []
    for p in [item_path, clean_path, label_path]:
        # Historical packager used read_text(): CSV CRLF was normalized to LF.
        # Verify BOTH raw manifest binding and exact embedded serialized content.
        assert any(x['ref'] == str(p) and x['sha256'] == sha(p) for x in sm['inputs'])
        assert p.read_text() == sample_payload['files'][p.name]
        assert digest(p.read_text()) == sample_result['inputs'][p.name]
        serialization.append(dict(path=str(p), raw_sha256=sha(p),
            embedded_utf8_lf_sha256=digest(p.read_text()), normalized_newlines_only=True))
    assert audio['status'] == 'COMPLETE_W1_EXACT_AUDIO' and audio['n_items'] == 192
    assert am['account'] == 'aajayagh'
    assert len(sample) == len({r['source_id'] for r in sample}) == 192
    assert len(audio['rows']) == len({r['source_id'] for r in audio['rows']}) == 192
    labels = {r['source_id']: r for r in table(label_path) if r['split'] == 'test'}
    items = {r['sample_id']: r for r in table(item_path)}
    clean = {r['source_id']: r for r in read(clean_path)['sources']}
    waves = {r['source_id']: r for r in audio['rows']}
    assert len(labels) == len(clean) == 1000 and len(items) == 7000
    expected_config = dict(mode='EXACT', persistent=True, two_gpu=True, vae_fp16=False,
        amp=False, skip_redundant=True, stitch='official', save_chunks=False, steps=10,
        solver='Euler', guidance=1.0, seed=0, prompt_mode='given', vae_mode='mode',
        input_gain='none', clamp=True, vae_batch_size=10)
    audited = []
    for row in sample:
        sid = row['source_id']; label = labels[sid]; wave = waves[sid]
        assert row['source_id'].isdigit() and row['vocal_class'] in CLASSES
        assert row['cell'] == row['target_cell'] == row['input_group'] + '/' + row['vocal_class']
        assert row['fallback'] == 'False' and row['input_group'] in GROUPS
        assert label['vocal_class'] == row['vocal_class'] and label['split'] == 'test'
        assert row['clean_sha256'] == label['clean_sha256'] == clean[sid]['sha256']
        assert all(row[k] == value for k, value in items[row['sample_id']].items())
        assert wave['item_id'] == row['sample_id'] and wave['cell'] == row['cell']
        assert set(wave['arms']) == {'C', 'X', 'Cv', 'V', 'S'}
        for arm, data in wave['arms'].items():
            assert len(data['sha256']) == 64 and all(c in '0123456789abcdef' for c in data['sha256'])
            assert data['file'] == 'audio/' + row['sample_id'] + '/' + arm + '.wav'
            assert data['valid_frames'] == (1323000 if arm in ['C', 'X'] else 1320960)
            assert data['bytes'] > 0
        assert wave['arms']['C']['sha256'] == row['clean_sha256']
        assert wave['arms']['X']['sha256'] == row['input_sha256']
        inference = wave['inference']
        assert inference['config'] == expected_config
        assert inference['n_chunks'] == 1 and inference['starts'] == [0]
        assert inference['input_frames'] == inference['output_frames'] == 1323000
        assert inference['common_frames'] == inference['stitched_frames'] == 1320960
        assert inference['decoded_frames'] == [1320960]
        audited.append(dict(source_id=sid, item_id=row['sample_id'], official_split='test',
            group=row['input_group'], vocal_class=row['vocal_class'], cell=row['cell'],
            rank_sha256=digest('20261118' + sid), arms=wave['arms'],
            audio_ref=am['kernel_ref'], audio_result_sha256=sha(ap),
            input_metadata=items[row['sample_id']], label_ref=label['job_ref'],
            label_basis='existing HTDemucs automatic C-only label, not ground truth'))
    counts = Counter(r['cell'] for r in audited)
    assert counts == Counter({g + '/' + c: 16 for g in GROUPS for c in CLASSES})
    chosen = []
    for group in GROUPS:
        for label, n in [('vocal', 8), ('no_vocal', 2)]:
            options = sorted((r for r in audited if r['group'] == group and r['vocal_class'] == label),
                             key=lambda r: (r['rank_sha256'], r['source_id']))
            assert len(options) >= n
            chosen.extend(options[:n])
    chosen.sort(key=lambda r: (r['rank_sha256'], r['source_id']))
    ids = [r['source_id'] for r in chosen]
    assert len(ids) == len(set(ids)) == 60
    inputs = [pin(p) for p in [sample_path, item_path, clean_path, label_path, sp, ap, sample_script]]
    test = dict(status='LOCKED_V29_LOCALISATION_TEST60', utc=now, seed=20261118,
        selection='SHA256(UTF-8("20261118" + decimal source_id)); no delimiter/newline; '
                  'ascending within six group x vocal-class cells; 8 vocal and 2 no_vocal/cell; global hash order',
        source_ids=ids, source_list_sha256=digest(''.join(s + '\n' for s in ids)),
        source_list_encoding='UTF-8 source_id plus LF, including final LF, in rows order',
        rows=chosen, counts=dict(Counter(r['cell'] for r in chosen)), input_pins=inputs,
        dataset_revision=read(clean_path)['dataset_revision'], audio_owner='aajayagh',
        sonicmaster_config=expected_config, support_frames=1320960,
        f8_approved=False, method_selection_allowed=False, win_claim_allowed=False,
        authorization='docs/v29/TEST_SUBSET_RULING.md; reported approval 2026-11-18T04:42:00Z',
        waveform_bytes_verified_locally=False, new_audio_accessed=False, model_calls=0, metric_calls=0)

    pool_path = Path('outputs/v25/cohorts/train_pool.json'); pool = read(pool_path)
    tp, tm, train_stage = verified('train-c-batch-r3', 'train-stage/result.json')
    lp, lm, train_labels_result = verified('t6-vocals-train198-r1', 'v25-vocals/result.json')
    tlp = lp.with_name('vocal_labels.csv'); check_manifest_file(lm, tlp)
    assert sha(tlp) == train_labels_result['labels_sha256']
    assert train_stage['pool_sha256'] == sha(pool_path)
    assert tm['account'] == lm['account'] == 'lquangnhtt'
    train_labels = {r['source_id']: r for r in table(tlp)}
    train_clean = {r['source_id']: r for r in train_stage['rows'] if r['eligible_for_cohort']}
    assert len(train_labels) == 198 and not set(train_labels).intersection(labels)
    options = []
    for row in pool['rows']:
        sid = row['source_id']
        if sid not in train_labels or train_labels[sid]['vocal_class'] not in CLASSES:
            continue
        label = train_labels[sid]; c = train_clean[sid]
        assert row['official_split'] == label['split'] == 'train'
        assert label['clean_sha256'] == c['C_sha256']
        group = 'Multi' if '+' in row['group'] else row['group'] + '-single'
        assert group in GROUPS
        options.append(dict(row, input_group=group, vocal_class=label['vocal_class'],
            C_file=c['C_file'], C_sha256=c['C_sha256'], clean_stage_ref=tm['kernel_ref'],
            clean_stage_sha256=sha(tp), label_ref=lm['kernel_ref'], label_result_sha256=sha(lp)))
    selected, used = [], set()
    for group in GROUPS:
        for label in CLASSES:
            cell = [r for r in options if r['input_group'] == group and r['vocal_class'] == label]
            candidates = sorted({r['source_id'] for r in cell} - used,
                                key=lambda s: (digest('20261118:train:source:' + s), s))
            assert len(candidates) >= 2, 'No fallback or cohort enlargement'
            for sid in candidates[:2]:
                row = min((r for r in cell if r['source_id'] == sid),
                          key=lambda r: (digest('20261118:train:variant:' + r['id']), r['id']))
                selected.append(row); used.add(sid)
    selected.sort(key=lambda r: (digest('20261118:train:source:' + r['source_id']), r['source_id']))
    train_ids = [r['source_id'] for r in selected]
    assert len(train_ids) == len(set(train_ids)) == 24 and not set(train_ids).intersection(labels)
    train = dict(status='LOCKED_V29_TRAIN_SELECTION24', utc=now, seed=20261118,
        source_ids=train_ids, source_list_sha256=digest(''.join(s + '\n' for s in train_ids)),
        selection='fixed GROUPS order, vocal then no_vocal, 2 source-unique rows/cell; '
                  'SHA256(20261118:train:source:<id>), variant SHA256(20261118:train:variant:<id>); no outcome reads',
        rows=selected, group_order=GROUPS, counts=dict(Counter(r['input_group'] + '/' + r['vocal_class'] for r in selected)),
        input_pins=[pin(p) for p in [pool_path, tp, lp, tlp]],
        dataset_revision=pool['dataset_revision'], stage_owner='lquangnhtt',
        reuse_scope='already touched TRAIN; selection/calibration only, not fresh confirmation',
        label_limitation='HTDemucs-derived automatic vocal labels may favour HTDemucs; no manual ground truth',
        new_audio_accessed=False, model_calls=0, metric_calls=0)
    write_new('outputs/v29/cohorts/test60.json', test)
    write_new('outputs/v29/cohorts/train24.json', train)
    audit = dict(status='PASS_V29_COHORT_METADATA', utc=now, panel_sources_audited=192,
        five_version_records_audited=960, panel_cells=dict(counts),
        audio_manifest_result_binding_verified=True, all_panel_configs_identical=True,
        checked_fields=['source/item uniqueness', 'test label split/hash', 'catalogue row',
                        'C/X hash lineage', 'five arm hashes/support', 'EXACT FP32 SkipChunk config'],
        waveform_bytes_verified_locally=False, waveform_validation_required_on_kaggle=True,
        test60=pin('outputs/v29/cohorts/test60.json'), train24=pin('outputs/v29/cohorts/train24.json'),
        test_source_list_sha256=test['source_list_sha256'], train_source_list_sha256=train['source_list_sha256'],
        source_overlap=0, audio_accessed=False, model_calls=0, metric_calls=0,
        outside_test_subset_execution_allowed=False, w1_input_serialization=serialization,
        all_inputs=inputs + train['input_pins'])
    write_new('outputs/v29/provenance/cohort_metadata_audit.json', audit)
    print(json.dumps({k: audit[k] for k in ['status', 'panel_sources_audited', 'five_version_records_audited',
                                         'test60', 'train24', 'source_overlap']}))


if __name__ == '__main__':
    main()
