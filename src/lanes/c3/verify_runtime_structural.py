"""Prereg runtime and plan checks from retained TRAIN execution records."""
from decimal import Decimal
import json
import time
from pathlib import Path


def coverage_plan(length, chunk, stride):
    starts = []
    for start in range(0,length,stride):
        starts.append(start)
        if start+chunk >= length:
            break
    return starts


def run_runtime_structural(payload):
    assert Path.cwd().parts[:3] == ('/','kaggle','working'), 'Kaggle only'
    assert np.__version__ == '2.1.3'
    started = time.monotonic()
    comparisons = []
    structural = []
    arithmetic = []
    hardware = []
    for block in payload['blocks']:
        ids = block['source_ids']
        assert len(ids) == len(set(ids)) == 16
        plan = source_plan(16,20261119)
        assert hashlib.sha256(plan.astype('<i8').tobytes()).hexdigest() == block['indices_sha256']
        vectors = {}
        by_id = {r['source_id']:r for r in block['rows']}
        assert set(by_id) == set(ids) and len(by_id) == len(block['rows'])
        for arm in ['S_off','S_on']:
            vectors[arm] = np.array([by_id[sid]['arms'][arm]['record']['pipeline_s_including_export'] for sid in ids])
        assert all(np.isfinite(x).all() and (x>0).all() for x in vectors.values())
        difference = vectors['S_on']-vectors['S_off']
        targets = {'S_off':block['runtime']['per_arm']['S_off'],
                   'S_on':block['runtime']['per_arm']['S_on'],
                   'difference':block['runtime']['difference'],
                   'relative_change':block['runtime']['relative_change']}
        values = dict(vectors,difference=difference,relative_change=difference/vectors['S_off'])
        for label, vector in values.items():
            expected = targets[label]
            got = mean_interval(vector,plan)
            ci = [got['lower'],got['upper']]
            status = 'MATCH_INDEPENDENT'
            point = matches_point(got['mean'],expected['mean'])
            detail = {}
            if ci != expected['ci95']:
                repeats = [mean_interval(vector,source_plan(16,seed)) for seed in MC_SEEDS]
                sd = np.std([[x['lower'],x['upper']] for x in repeats],axis=0,ddof=1)
                bound = 3*math.sqrt(2)*sd
                match = bool(np.all(np.abs(np.array(ci)-expected['ci95']) <= bound))
                status = 'MATCH_WITHIN_MC' if match else 'MISMATCH'
                detail = dict(endpoint_mc_sd=sd.tolist(),three_mc_se_tolerance=bound.tolist())
            coverage = expected['n'] == expected['expected_n'] == 16 and expected['missing_ids'] == []
            if not point or not coverage:
                status = 'MISMATCH'
            comparisons.append(dict(study=block['study'],block=block['label'],metric=label,
                                    status=status,mean=got['mean'],ci95=ci,expected=expected,
                                    point_match=bool(point),coverage_match=coverage,**detail))
        for position,sid in enumerate(ids):
            row = by_id[sid]
            if block['study'] == 'h2q':
                length = int(Decimal(block['label'])*44100)
                off = list(range(0,length,882000))
                on = coverage_plan(length,1323000,882000)
                checks = dict(input_frames=row['input_frames'] == length,
                              common_frames=row['common_frames'] == min(length,1320960),
                              plans=row['plans'] == {'S_off':off,'S_on':on})
                if block['label'] in ['10','20']:
                    a,b = row['arms']['S_off'],row['arms']['S_on']
                    checks.update(alias=a.get('alias_of') == 'S_on',same_file=a['file'] == b['file'],
                                  same_hash=a['sha256'] == b['sha256'],same_record=a['record'] == b['record'])
                if block['label'] == '30':
                    checks['reused_30s'] = row['reused_30s'] is True
                    original = block['reused_original'][sid]
                    checks['original_record_hashes'] = all(
                        row['arms'][arm]['sha256'] == original['arms'][arm]['sha256'] and
                        row['arms'][arm]['record'] == original['arms'][arm]['record']
                        for arm in ['S_off','S_on'])
            else:
                sr = 48000 if block['label'] == 'audiosr' else 44100
                length = 28*sr
                off = list(range(0,length,13*sr))
                on = coverage_plan(length,15*sr,13*sr)
                if block['label'] == 'apollo':
                    off = on
                checks = dict(plans=row['plans'] == {'S_off':off,'S_on':on},
                              output_support=all(a['frames'] == 28*44100 for a in row['arms'].values()))
                if block['label'] == 'apollo':
                    a,b = row['arms']['S_on'],row['arms']['S_off']
                    checks.update(alias=a.get('alias_of') == 'S_off',same_file=a['file'] == b['file'],
                                  same_hash=a['sha256'] == b['sha256'],same_record=a['record'] == b['record'],
                                  one_execution=row['execution_order'] == ['S_off'])
                else:
                    order = ['S_off','S_on'] if position%2 == 0 else ['S_on','S_off']
                    checks['balanced_order'] = row['execution_order'] == order and row['cohort_index'] == position
            for arm, starts in [('S_off',off),('S_on',on)]:
                record = row['arms'][arm]['record']
                checks[arm+'_starts'] = record['starts'] == starts
                checks[arm+'_calls'] = record.get('model_calls',record.get('n_chunks')) == len(starts)
                component = record['wall_s'] if block['study'] == 'h2q' else record['inference_s']
                arithmetic.append(dict(study=block['study'],block=block['label'],source_id=sid,arm=arm,
                    pipeline_match=bool(matches_point(component+record['export_s'],record['pipeline_s_including_export']))))
            structural.append(dict(study=block['study'],block=block['label'],source_id=sid,
                                   checks=checks,all_match=all(checks.values())))
        if block['study'] == 'h3':
            hw = block['hardware']
            valid = bool(hw) and all(h['gpu'] == 'Tesla T4' and h['dtype'] == 'float32' for h in hw)
            total = min(h['total_memory_bytes'] for h in hw)
            valid = valid and all(a['record']['actual_device_fit'] and
                a['record']['peak_allocated_bytes'] <= total and a['record']['peak_reserved_bytes'] <= total
                for row in block['rows'] for a in row['arms'].values())
            ci = mean_interval(difference,plan)
            expected = block['runtime']
            hardware.append(dict(block=block['label'],recorded_hardware_valid=valid,
                hardware_flag_match=valid == expected.get('hardware_valid',valid),
                speedup_flag_match=(ci['upper']<0 and valid) == expected.get('speedup_confirmed',ci['upper']<0 and valid),
                scope='Retained record audit; no new timing or physical hardware measurement'))
        else:
            hardware.append(dict(block=block['label'],source_records=block['hardware'],
                hardware_matched_speed_claim=False,scope='Retain missing historical K1 hardware and original descriptive interpretation'))
    result = dict(status='COMPLETE_C3_RUNTIME_STRUCTURAL_VERIFICATION',compute_location='Kaggle',
        comparisons=comparisons,structural_checks=structural,pipeline_arithmetic_checks=arithmetic,hardware=hardware,
        c1_analysis_imported=False,source_code_reexecuted=False,waveforms_rehashed=False,
        timing_remeasured=False,verdict_changed=False,wall_s=time.monotonic()-started)
    dest = Path('c3-runtime-structural')
    dest.mkdir(exist_ok=True)
    (dest/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps(dict(status=result['status'],comparisons=len(comparisons),
        all_structural=all(r['all_match'] for r in structural),
        all_arithmetic=all(r['pipeline_match'] for r in arithmetic))),flush=True)
