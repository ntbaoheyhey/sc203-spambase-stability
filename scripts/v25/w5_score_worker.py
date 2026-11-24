"""W5 mixture scoring with frozen TRAIN ears; no fitting or label fusion."""
import csv
import json
from pathlib import Path
import time
from types import SimpleNamespace


def main(spec):
    assert Path('/kaggle/input').exists(), 'Kaggle-only W5 measurements'
    import numpy as np
    import torch
    from artifact_features import basic_compare
    from detectors import comb_features
    from ear_transport import HeadroomVisqol
    from w2_w4_stats import ear_decision
    from w5_score_inputs import ARMS, EARS, sha, validate_entries, validate_calibrations, read_wave
    from runlog import append_run, FIELDS
    torch.set_num_threads(2)
    start = time.monotonic()
    for name, digest in spec['source_hashes'].items():
        assert sha(name) == digest
    validate_entries(spec['entries'], spec['source_ids'], spec['forbidden_sources'])
    validate_calibrations(spec['code'], spec['validation_domains'], spec['source_hashes'])
    out = Path('w5-score'); out.mkdir()
    quality = HeadroomVisqol(spec['visqol'], out)
    cfg = SimpleNamespace(mode='W5_TRAIN_LOCKED_CPU', persistent=True, two_gpu=False,
        vae_fp16=False, amp=False, skip_redundant=True, steps=0, solver='none', guidance=1.,
        seed=20261116, vae_mode='none', prompt_mode='none', input_gain='none', clamp=False, stitch='none')
    count = 0
    for item in spec['entries']:
        validation = spec['validation_domains'].get(item['domain'])
        waves = {arm: read_wave(item['arms'][arm], '/kaggle/input') for arm in ARMS} if validation else {}
        for arm in ARMS[1:]:
            tick = time.monotonic(); features = {}
            if validation:
                candidate, reference = waves[arm], waves['C']
                if spec['code'] == 'E9':
                    value = comb_features(candidate, reference)
                    dsp = dict(available=bool(value['valid_windows']), score=value['summary']['target_excess'])
                else:
                    dsp = basic_compare(candidate, reference, codes=[spec['code']])[spec['code']]
                features = dict(primary_DSP=dsp, ViSQOL_shared_headroom=quality.compare(candidate, reference))
            for ear in EARS:
                feature = features.get(ear, {})
                score = feature.get('score')
                if ear == 'primary_DSP' and not feature.get('available'):
                    score = None
                if score is not None and not np.isfinite(score):
                    score = None
                calibration = validation['ears'][ear]['calibration'][spec['code']] if validation else {}
                decision = ear_decision(score, calibration, bool(validation), bool(validation))
                row = dict(cohort=item['cohort'], item_id=item['item_id'], source_id=item['source_id'],
                    input_group=item['input_group'], specifics=item['specifics'], domain=item['domain'],
                    arm=arm, code=spec['code'], ear=ear, score=score, **decision, present=None,
                    pair_validated=bool(validation), ear_adopted=bool(validation), eligible=bool(validation),
                    unavailable_reason=(feature.get('unavailable_reason') if validation else 'domain_not_validated_on_TRAIN'),
                    audio_sha256=item['arms'][arm]['sha256'], reference_sha256=item['arms']['C']['sha256'],
                    common_frames=1320960, original_frames=item['arms'][arm]['frames'],
                    threshold=calibration.get('threshold'), features=feature or None,
                    validation_sha256=validation['validation_sha256'] if validation else None)
                with (out/'per_ear.jsonl').open('a') as stream:
                    stream.write(json.dumps(row, allow_nan=False)+'\n')
                count += 1
            append_run(out/'RUN_REGISTRY.csv', spec, cfg,
                dict(id=item['cohort']+':'+item['item_id']+':'+arm, source_id=item['source_id'], official_split='train'),
                time.monotonic()-tick, dict(operation='W5_frozen_ear_scoring', code=spec['code'], arm=arm,
                    domain=item['domain'], eligible=bool(validation), threshold_fitting=False, method_selection=False,
                    routing_sha256=spec['routing_sha256'], bindings_sha256=spec['bindings_sha256']))
        print('W5_SCORED', spec['code'], item['cohort'], item['item_id'], flush=True)
    with (out/'RUN_REGISTRY.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    for row in rows:
        row['gpu_h'] = '0'; row['metrics_ref'] = spec['kernel_ref']+'/w5-score/per_ear.jsonl'
    with (out/'RUN_REGISTRY.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS); writer.writeheader(); writer.writerows(rows)
    result = dict(status='COMPLETE_W5_RAW_SCORES', code=spec['code'], n_sources=len(spec['source_ids']),
        n_items=len(spec['entries']), n_rows=count, per_ear_sha256=sha(out/'per_ear.jsonl'),
        validation_domains=spec['validation_domains'], routing_sha256=spec['routing_sha256'],
        bindings_sha256=spec['bindings_sha256'], official_split='train', reserve_accessed=False,
        threshold_fitting=False, method_selection=False, final_presence_status='PENDING_SOURCE_CLUSTERED_AGGREGATE',
        wall_s=time.monotonic()-start, gpu_h=0,
        limitations=['automatic labels only; no human listening', 'legacy PCM16 and finite common support',
                    'ambiguous or unvalidated domains remain NA; no independent variant sample size'])
    (out/'result.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
