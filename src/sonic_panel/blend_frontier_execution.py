"""Train-dev copy-X reporting from original baseline waveforms and seals.

No generation, training, selection or endpoint metric execution is available.
The caller supplies committed ownership, runtime and session bindings.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path
import time

import numpy as np

from sonic_panel.blend_frontier import CONTRACT, METRICS, blend_interior, metric_vector, require
from sonic_panel.fgd_contracts import pinned_json, sha256_file
from sonic_panel.fgd_f0_assets import FRAMES, contained, locate
from sonic_panel.fgd_f0_bindings import verify_baseline_owner
from sonic_panel.fgd_f0_scoring import import_verified_cache, verified_cache_root, write


INTERIOR = tuple(range(1, 10))
STATUS = 'COMPLETE_FIXED_TRAIN_DEV_BLEND_FRONTIER'


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def score_values(value):
    scores = {key: value[key] for key in METRICS if key != 'visqol'}
    scores['visqol'] = value['visqol']['value']
    metric_vector(scores)
    return scores


def verify_owner_order(spec, manifest_rows):
    """A committed serial chain makes every predecessor's seals available."""
    require(spec.get('ownership_plan') and spec.get('owner_name')
            and 'prior_blend_owners' in spec, 'Serial global blend ownership plan required')
    plan = pinned_json(spec['ownership_plan'])
    require(plan['contract'] == CONTRACT and plan['manifest_sha256'] == spec['manifest']['sha256']
            and plan['dispatch'] == 'SERIAL_AFTER_ALL_PREDECESSORS_COLLECTED', 'Blend ownership policy changed')
    seen, names = set(), set()
    for job in plan['jobs']:
        require(job['name'] not in names and isinstance(job['name'], str) and job['name'], 'Duplicate blend owner')
        names.add(job['name'])
        ids = job['sample_ids']
        require(len(set(ids)) == len(ids) and not set(ids) & seen and set(ids) <= set(manifest_rows),
                'Overlapping or unknown blend sample owner')
        counts = Counter(manifest_rows[sample]['source_id'] for sample in ids)
        require(counts and set(counts.values()) == {7}, 'Blend owners retain whole sources')
        seen.update(ids)
    require(seen == set(manifest_rows), 'Global blend plan lacks complete manifest support')
    order = [job['name'] for job in plan['jobs']]
    require(spec['owner_name'] in order, 'Unregistered blend owner')
    index = order.index(spec['owner_name'])
    require(set(plan['jobs'][index]['sample_ids']) == {row['id'] for row in spec['rows']},
            'Worker support differs from ownership plan')
    prior_names = []
    for owner in spec['prior_blend_owners']:
        result = pinned_json(owner['result'])
        require(result['status'] == STATUS and result['ownership_plan_sha256'] == spec['ownership_plan']['sha256'],
                'Predecessor is unfinished or uses another plan')
        prior_names.append(result['owner_name'])
    require(prior_names == order[:index], 'All completed predecessors must be inherited before this owner')


def verify_metric_values(root, row, branch, binding, visqol):
    """Tie the aggregate endpoint numbers back to actual sealed requests."""
    audio, clean, attrs = row['audio_hashes'][branch], row['clean_sha256'], row['attributes']
    requests = {
        'cheap': ('metrics', dict(audio=audio, clean=clean, attributes=list(attrs), kind='cheap', runtime=binding)),
        'pq': ('metrics', dict(audio=audio, clean=None, attributes=[], kind='pq', runtime=binding)),
        'visqol': ('visqol-metrics', dict(audio=audio, reference=clean, metric='ViSQOLAudio-3.3.3',
            build=visqol, runtime=binding, sample_rate=48000, resample='soxr_hq', mixdown='stereo mean',
            transport='PCM16 clamped',
            support='three disjoint equal crops covering all 1320960 frames; arithmetic MOS mean')),
    }
    observed = {}
    for kind, (directory, request) in requests.items():
        folder = root/directory/digest(request)
        result = json.loads((folder/'result.json').read_text())
        require(result['request'] == request, 'Endpoint metric request differs')
        require(json.loads((folder/'complete.json').read_text())['result_sha256']
                == sha256_file(folder/'result.json'), 'Endpoint metric seal changed')
        observed[kind] = result['value']
    wanted = score_values(row['scores'][branch])
    actual = dict(ssim=observed['cheap']['ssim'], kl_x1000=observed['cheap']['kl_x1000'],
                  pq=observed['pq'], visqol=observed['visqol']['value'])
    require(actual == wanted, 'Endpoint aggregate disagrees with sealed metric')
    return wanted


def verify_inputs(spec):
    require(not Path('STOP').exists(), 'Root STOP')
    require(all(spec.get(key) for key in ('manifest', 'rows', 'baseline_owners')),
            'Original blend input bindings missing')
    require(spec.get('contract') == CONTRACT and spec.get('alpha_indices') == list(INTERIOR)
            and spec.get('selection') is False and spec.get('fresh_test') is False,
            'Fixed interior grid and train-only reporting required')
    manifest = pinned_json(spec['manifest'])
    all_rows = {row['id']: row for row in manifest['rows']}
    counts = Counter(row['source_id'] for row in manifest['rows'])
    require(manifest['role'] == 'fgd-dev' and manifest['sources'] == len(counts) == 64
            and len(all_rows) == len(manifest['rows']) == 448 and set(counts.values()) == {7}
            and all(row['role'] == 'fgd-dev' and row['official_split'] == 'train' for row in all_rows.values()),
            'Complete official-train dev manifest required')
    selected = {row['id']: row for row in spec['rows']}
    counts = Counter(row['source_id'] for row in spec['rows'])
    require(len(selected) == len(spec['rows']) and counts and set(counts.values()) == {7}
            and all(all_rows.get(key) == row for key, row in selected.items()),
            'Unique whole original source ownership required')
    verify_owner_order(spec, all_rows)
    samples, runtimes, visqols, requests, owners_seen = {}, set(), set(), set(), set()
    for owner in spec['baseline_owners']:
        result, lock, new_requests = verify_baseline_owner(owner)
        require(not requests & set(new_requests), 'Duplicate original metric ownership')
        requests.update(new_requests)
        require(result['status'] == 'COMPLETE_FIXED_TRAIN_DEV_BASELINES'
                and result['manifest_sha256'] == lock['manifest_sha256'] == spec['manifest']['sha256']
                and result['official_split'] == lock['official_split'] == 'train'
                and result['role'] == lock['role'] == 'fgd-dev'
                and result['selection'] is lock['selection'] is False
                and result['training'] is lock['training'] is False
                and result['fresh_test_accessed'] is False, 'Invalid original baseline owner')
        rows = {row['sample_id']: row for row in result['rows']}
        owned = Counter(row['source_id'] for row in result['rows'])
        require(len(rows) == len(result['rows']) == result['samples'] and len(owned) == result['sources']
                and set(owned.values()) == {7} and not set(rows) & owners_seen,
                'Incomplete or duplicate original baseline source')
        owners_seen.update(rows)
        subset = set(rows) & set(selected)
        # Other full-dev owners supply their original seals to the global
        # cache even when this shard has no waveforms from those sources.
        runtimes.add(lock['metric_binding'])
        visqols.add(json.dumps(lock['visqol'], sort_keys=True))
        root = Path(owner['result']['path']).parent.parent
        for sample in sorted(subset):
            row, meta = rows[sample], selected[sample]
            require(row['source_id'] == meta['source_id'] and row['attributes'] == meta['specifics']
                    and row['role'] == 'fgd-dev' and row['official_split'] == 'train'
                    and row['manifest_sha256'] == spec['manifest']['sha256']
                    and row['selection'] is False, 'Original endpoint sample identity differs')
            contained(root, sample)
            contained(root, row['source_id'])
            endpoints = {str(index): verify_metric_values(root, row, branch, lock['metric_binding'], lock['visqol'])
                         for index, branch in ((0, 'sonicmaster'), (10, 'input'))}
            # M1/B1-0 are reported from their existing seals, never rendered again.
            arms = {branch: verify_metric_values(root, row, branch, lock['metric_binding'], lock['visqol'])
                    for branch in ('M1', 'B1-0')}
            samples[sample] = dict(metadata=meta, row=row, owner=owner, endpoints=endpoints, arms=arms)
    require(set(samples) == set(selected) and len(runtimes) == len(visqols) == 1,
            'Missing support or mixed metric runtimes')
    return dict(samples=samples, metric_binding=next(iter(runtimes)), visqol=json.loads(next(iter(visqols))),
                manifest_sha256=spec['manifest']['sha256'], metric_calls=0, model_calls=0)


def mounted_samples(verified, input_root):
    roots = {}
    output = {}
    for sample, record in verified['samples'].items():
        owner, row = record['owner'], record['row']
        key = owner['result']['sha256']
        if key not in roots:
            path = locate(input_root, 'fgd-baseline-scored/result.json', key)
            require(sha256_file(path.parent/'run-lock.json') == owner['run_lock']['sha256'], 'Mounted baseline lock differs')
            roots[key] = path.parent
        root = roots[key]
        folder = contained(root, sample)
        require(json.loads((folder/'result.json').read_text()) == row, 'Mounted baseline row changed')
        paths = {name: folder/(name+'.wav') for name in ('input', 'sonicmaster')}
        paths['clean'] = contained(root, row['source_id'])/'C.wav'
        for name, path in paths.items():
            wanted = row['clean_sha256'] if name == 'clean' else row['audio_hashes'][name]
            require(sha256_file(path) == wanted, 'Mounted original endpoint/reference bytes changed')
        output[sample] = dict(record, paths=paths)
    return output


def load_wave(path, wanted):
    import soundfile as sf
    require(sha256_file(path) == wanted, 'Original waveform changed on reuse')
    info = sf.info(path)
    require(info.samplerate == 44100 and info.subtype == 'PCM_16' and info.channels == 2 and info.frames == FRAMES,
            'Original endpoint PCM format changed')
    wave, rate = sf.read(path, dtype='float64', always_2d=True)
    require(np.isfinite(wave).all(), 'Nonfinite original endpoint')
    return wave


def render_interior(record, index, path):
    import soundfile as sf
    require(type(index) is int and index in INTERIOR, 'Endpoint rendering is forbidden')
    row = record['row']
    x = load_wave(record['paths']['input'], row['audio_hashes']['input'])
    s = load_wave(record['paths']['sonicmaster'], row['audio_hashes']['sonicmaster'])
    wave = blend_interior(x, s, index)
    require(np.all(wave >= -1) and np.all(wave < 1), 'Blend needs no clipping repair')
    with Path(path).open('xb') as stream:
        sf.write(stream, wave, 44100, format='WAV', subtype='PCM_16')
    return dict(alpha_index=index, alpha=index/10.0, sha256=sha256_file(path),
                arithmetic='float64 decoded original PCM16', export='PCM_16', clipped_samples=0)


def score_interior(engine, extra, record, path, index):
    require(type(index) is int and index in INTERIOR, 'Endpoint metric calls are forbidden')
    require(not Path('STOP').exists(), 'Root STOP')
    row = record['row']
    clean = record['paths']['clean']
    require(sha256_file(clean) == row['clean_sha256'], 'Original reference changed on reuse')
    cheap = engine.score(path, clean, row['attributes'], 'cheap')
    pq = engine.score(path, None, [], 'pq')
    visqol = extra.visqol(path, clean)
    values = dict(ssim=cheap['ssim'], kl_x1000=cheap['kl_x1000'], pq=pq, visqol=visqol['value'])
    metric_vector(values)
    return values


def verify_execution(spec):
    require(all(spec.get(key) for key in ('source_hashes', 'runtime_bootstrap', 'execution_feasibility')),
            'Blend runtime and complete-session bindings missing')
    for path, wanted in spec['source_hashes'].items():
        require(sha256_file(path) == wanted, 'Blend execution source changed')
    bootstrap = pinned_json(spec['runtime_bootstrap'])
    require(bootstrap['status'] == 'PASS_SYNTHETIC_BLEND_EXECUTION_CONTRACTS'
            and bootstrap['source_hashes'] == spec['source_hashes'], 'Blend runtime absent or stale')
    feasibility = pinned_json(spec['execution_feasibility'])
    require(spec.get('gpu') is False and feasibility['status'] == 'PASS_CPU_BLEND_SCORING'
            and feasibility['samples'] == len(spec['rows']) and feasibility['interior_alphas'] == 9
            and feasibility['gpu_hours'] == 0, 'Blend requires profiled CPU ownership')
    for field in ('setup_seconds_bound', 'sample_seconds_bound', 'finalization_seconds_bound', 'session_limit_seconds'):
        value = feasibility[field]
        require(type(value) in (int, float) and np.isfinite(value) and value > 0, 'Invalid session bound')
    require(feasibility['setup_seconds_bound'] + len(spec['rows'])*feasibility['sample_seconds_bound']
            + feasibility['finalization_seconds_bound'] <= feasibility['session_limit_seconds'] <= 43200,
            'Complete blend owner cannot fit its session')
    return feasibility


def main(spec, input_root='/kaggle/input', output='blend-frontier-scored', session_started=None):
    verified = verify_inputs(spec)
    feasibility = verify_execution(spec)
    require(type(session_started) in (int, float) and np.isfinite(session_started), 'Pre-bootstrap session clock required')
    require(0 <= time.monotonic()-session_started <= feasibility['setup_seconds_bound'], 'Setup envelope exhausted')
    require(not Path(output).exists(), 'Preserve original blend output; no automatic replay')
    samples = mounted_samples(verified, input_root)
    require('prior_blend_owners' in spec, 'Explicit prior metric ownership inventory required')
    for owner in spec['baseline_owners']:
        import_verified_cache(owner)
    for owner in spec['prior_blend_owners']:
        _, _, prior = verified_cache_root(owner)
        value, lock = prior['result'], prior['run_lock']
        require(value['status'] == STATUS and lock['contract'] == CONTRACT
                and lock['manifest_sha256'] == verified['manifest_sha256']
                and lock['metric_binding'] == verified['metric_binding']
                and value['ownership_plan_sha256'] == lock['ownership_plan_sha256'] == spec['ownership_plan']['sha256'],
                'Changed prior blend scope/runtime')
        require(not {row['sample_id'] for row in value['rows']} & set(samples), 'Blend sample already has an owner')
        import_verified_cache(owner)
    from audit_metric_cache import snapshot, closeout
    from metric_runtime import Metrics
    from ablation_metrics import Extras
    before = snapshot()
    engine = Metrics(spec)
    extra = Extras(engine, spec)
    require(engine.binding == verified['metric_binding'] and extra.pin == verified['visqol'], 'Pinned metric runtime differs')
    require(time.monotonic()-session_started <= feasibility['setup_seconds_bound'], 'Setup exceeded measured envelope')
    output = Path(output); output.mkdir(exist_ok=False)
    write(output/'run-lock.json', dict(contract=CONTRACT, manifest_sha256=verified['manifest_sha256'],
        metric_binding=verified['metric_binding'], visqol=verified['visqol'], alpha_indices=list(INTERIOR),
        baseline_owners=spec['baseline_owners'], source_hashes=spec['source_hashes'], selection=False,
        owner_name=spec['owner_name'], ownership_plan_sha256=spec['ownership_plan']['sha256']))
    rows = []
    try:
        for sample, record in sorted(samples.items()):
            elapsed = time.monotonic()-session_started
            require(elapsed+feasibility['sample_seconds_bound']+feasibility['finalization_seconds_bound']
                    <= feasibility['session_limit_seconds'], 'Next complete sample cannot fit session')
            require(not Path('STOP').exists(), 'Root STOP')
            folder = contained(output, sample); folder.mkdir(exist_ok=False)
            write(folder/'render-intent.json', dict(sample_id=sample, original_baseline=record['owner']['result'],
                  alpha_indices=list(INTERIOR), endpoint_metric_calls=0, new_generation=False))
            scores, waves = dict(record['endpoints']), {}
            for index in INTERIOR:
                path = folder/('alpha-'+str(index)+'.wav')
                waves[str(index)] = render_interior(record, index, path)
                scores[str(index)] = score_interior(engine, extra, record, path, index)
            row = dict(sample_id=sample, source_id=record['metadata']['source_id'], role='fgd-dev',
                official_split='train', scores=scores, inherited_arms=record['arms'], waves=waves,
                endpoint_owner=record['owner']['result'], clean_sha256=record['row']['clean_sha256'])
            write(folder/'result.json', row); rows.append(row)
            print(json.dumps(dict(completed=len(rows), expected=len(samples), phase='FIXED_BLEND_FRONTIER')), flush=True)
        audit = closeout(before)
        write(output/'metric-audit.json', audit)
        result = dict(status=STATUS, contract=CONTRACT, rows=rows, samples=len(rows),
            sources=len({row['source_id'] for row in rows}), manifest_sha256=verified['manifest_sha256'],
            metric_audit_sha256=sha256_file(output/'metric-audit.json'), selection=False, fresh_test_accessed=False,
            official_split='train', role='fgd-dev', endpoint_metric_calls=0, model_generation_calls=0,
            training_steps=0, gpu_hours=0, wall_seconds=time.monotonic()-session_started,
            owner_name=spec['owner_name'], ownership_plan_sha256=spec['ownership_plan']['sha256'])
        write(output/'result.json', result)
        return result
    except Exception as exc:
        write(output/'failure.json', dict(status='PARTIAL_BLEND_PRESERVED_NO_REPLAY', error_type=type(exc).__name__,
              completed_samples=len(rows), endpoint_metric_calls=0))
        raise
