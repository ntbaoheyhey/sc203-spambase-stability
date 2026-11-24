"""Recompute existing H1 TRAIN64 FAD points; no model/audio/bootstrap calls."""
import hashlib
import json
from pathlib import Path
import time


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def find(relative, digest):
    hits = [p for p in (Path('/')/'kaggle/input').rglob(relative) if p.is_file() and sha(p) == digest]
    assert len(hits) == 1, 'Pinned TRAIN metadata must be uniquely mounted'
    return hits[0]


def main(spec):
    assert (Path('/')/'kaggle/input').is_dir()
    started = time.perf_counter()
    for name, digest in spec['source_hashes'].items():
        assert sha(name) == digest
    from src.lanes.c4.eval.c1_runtime import materialize
    bundle = json.loads(Path('src/lanes/c4/eval/c1_sources.json').read_text())
    materialize(bundle, Path.cwd())
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(spec['offline_bootstrap'])
    import numpy as np
    from threadpoolctl import threadpool_info
    from src.lanes.c4.eval.distribution_fad import pinned_engine, matrix
    calculate = pinned_engine(Path('paired_metrics.py').read_text())
    pin = spec['reference']; ids = pin['source_ids']; assert len(ids) == 64
    target_path = find(pin['reference_path'], pin['reference_sha256'])
    target = json.loads(target_path.read_text())
    assert target['status'] == 'COMPLETE_H1_AGGREGATE'
    assert target['official_split'] == 'train' and target['source_ids'] == ids
    assert target['evaluator_binding'] == pin['evaluator_binding']
    for key in ['cohort_sha256','prereg_sha256']:
        assert target[key] == pin[key]
    rows = []; covered = []; input_files = []
    for part in pin['parts']:
        path = find('h1-score/result.json', part['sha256']); result = json.loads(path.read_text())
        assert result['status'] == 'COMPLETE_H1_SCORE' and result['source_ids'] == part['source_ids']
        for key in ['cohort_sha256','prereg_sha256','evaluator_binding']:
            assert result[key] == pin[key]
        assert result['source_hashes'] == pin['scorer_source_hashes']
        covered.extend(part['source_ids'])
        for file in result['files']:
            if not file['path'].startswith('embeddings/'):
                continue
            assert not Path(file['path']).is_absolute() and '..' not in Path(file['path']).parts
            p = path.parent/file['path']; assert sha(p) == file['sha256']
            input_files.append(dict(part=part['kernel_ref'], **file))
            for line in p.read_text().splitlines():
                row = json.loads(line)
                assert row['source_id'] in part['source_ids']
                assert row['domain'] == pin['items'][row['source_id']]['vocal_class']
                if row['region'] == 'whole' and row['arm'] in ('C','S_off','S_on','P5'):
                    rows.append(row)
    assert covered == ids and len(set(covered)) == 64
    contrasts = {'P5_minus_S_off':('P5','S_off'),'S_on_minus_P5':('S_on','P5'),'S_on_minus_S_off':('S_on','S_off')}
    comparisons = []; controls = {}; control_values = {}; points = {}
    # C1 calculates cohort points before entering its two-thread bootstrap block.
    # Preserve that point policy; there is no bootstrap in this job.
    threads = threadpool_info()
    for mode, aligned in [('raw',False),('aligned',True)]:
        group = {arm:matrix([r for r in rows if r['arm'] == arm and r['aligned'] == aligned], ids)
                 for arm in ('C','S_off','S_on','P5')}
        points[mode] = {arm:calculate(group[arm],group['C']) for arm in ('S_off','S_on','P5')}
        control_values[mode+'_self'] = abs(calculate(group['C'],group['C']))
        control_values[mode+'_paired_order'] = abs(calculate(group['P5'][::-1],group['C'][::-1])-points[mode]['P5'])
        controls[mode+'_self'] = control_values[mode+'_self'] <= 1e-7
        controls[mode+'_paired_order'] = control_values[mode+'_paired_order'] <= 1e-7
        old_points = target['fad'][mode]['P5_minus_S_off']['arm_points']
        for arm,value in points[mode].items():
            old = old_points[arm]; error = abs(value-old)
            comparisons.append(dict(mode=mode,kind='arm',name=arm,value=value,reference=old,
                absolute_error=error,passed=bool(error<=1e-7+1e-6*abs(old))))
        for name,(a,b) in contrasts.items():
            old = target['fad'][mode][name]['mean']; value = points[mode][a]-points[mode][b]; error = abs(value-old)
            comparisons.append(dict(mode=mode,kind='contrast',name=name,value=value,reference=old,
                absolute_error=error,passed=bool(error<=1e-7+1e-6*abs(old))))
    example = [r for r in rows if r['arm'] == 'C' and not r['aligned']]
    for name,cases in [('missing',example[:-1]),('duplicate',example+[example[0]])]:
        try:
            matrix(cases,ids)
        except ValueError:
            controls[name+'_rejected'] = True
        else:
            controls[name+'_rejected'] = False
    corrupted = [dict(r) for r in example]; corrupted[0] = dict(corrupted[0],embedding=[float('nan')]*512)
    try:
        matrix(corrupted,ids)
    except ValueError:
        controls['nonfinite_rejected'] = True
    else:
        controls['nonfinite_rejected'] = False
    passed = all(controls.values()) and all(r['passed'] for r in comparisons)
    out = Path('c4-fad-parity'); out.mkdir(exist_ok=False)
    result = dict(status='COMPLETE_C4_FAD_PARITY' if passed else 'FAIL_C4_FAD_PARITY',all_pass=passed,
        source_hashes=spec['source_hashes'],source_count=64,source_ids=ids,embedding_dimension=512,
        comparisons=comparisons,controls=controls,control_values=control_values,
        threadpools=[{k:v for k,v in t.items() if k!='filepath'} for t in threads],
        point_thread_policy='C1 original default; outside bootstrap thread limit',
        absolute_tolerance=1e-7,relative_tolerance=1e-6,
        input_files=input_files,reference_kernel=pin['reference_kernel'],reference_sha256=pin['reference_sha256'],
        evaluator_binding=pin['evaluator_binding'],wall_s=time.perf_counter()-started,gpu_h=0,
        official_split='train',audio_reads=0,model_calls=0,bootstrap_draws=0,scientific_gate=False,
        scope='Saved C1 embedding distribution points only; no MSR CLAP or bootstrap/quality admission')
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    assert passed, 'Distribution parity/control failed'
