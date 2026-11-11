"""Read original F0 JSON seals on Kaggle; never score, render or alter evidence."""
import hashlib
import json
from pathlib import Path


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def pin(path):
    path = Path(path)
    assert path.is_file() and not path.is_symlink()
    return dict(path=str(path), sha256=sha(path), bytes=path.stat().st_size)


def key(request):
    return hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest()


def sealed_value(root, namespace, request):
    folder = Path(root) / namespace / key(request)
    assert read(folder / 'intent.json') == request, 'Metric intent mismatch'
    value = read(folder / 'result.json')
    assert value['request'] == request, 'Metric result request mismatch'
    assert sha(folder / 'result.json') == read(folder / 'complete.json')['result_sha256'], 'Broken metric seal'
    return value['value'], namespace + '/' + folder.name


def audit_owner(root, spec, expected_pins=None):
    """Verify every seal and tie each reported value to its waveform request."""
    from audit_metric_cache import snapshot
    root = Path(root)
    arm = spec['arm']
    assert arm in ('FGD', 'DFT')
    scored = root / (arm.lower() + '-f0-scored')
    paths = {name: scored / filename for name, filename in
             [('result', 'result.json'), ('run_lock', 'run-lock.json'), ('metric_audit', 'metric-audit.json')]}
    if expected_pins:
        for name, binding in expected_pins.items():
            assert sha(paths[name]) == binding['sha256'], 'Original summary bytes changed'
    result, lock, audit = (read(paths[name]) for name in ('result', 'run_lock', 'metric_audit'))
    expected_status = 'COMPLETE_DFT_F0_ORACLE_DEV' if arm == 'DFT' else 'COMPLETE_F0_ORACLE_DEV'
    assert result['status'] == expected_status
    assert result['official_split'] == 'train' and result['role'] == 'fgd-dev'
    assert result['selection'] is result['fresh_test_accessed'] is False
    assert result['clean_metric_calls'] == result['new_inference_calls'] == result['training_steps'] == 0
    for field, binding in [('manifest_sha256', 'manifest'), ('checkpoint_sha256', 'checkpoint'),
                           ('evaluation_spec_sha256', 'evaluation_spec'), ('sigma_receipt_sha256', 'sigma_receipt'),
                           ('phase_r_analysis_sha256', 'phase_r_analysis')]:
        assert result[field] == lock[field] == spec[binding]['sha256'], 'Mixed score binding'
    assert result['metric_binding'] == lock['metric_binding']
    assert result['metric_audit_sha256'] == sha(paths['metric_audit'])
    assert audit['status'] == 'PASS' and audit['pending_intents'] == audit['changed_imported_results'] == 0
    seals = snapshot(root)
    assert len(seals) == audit['sealed_requests'] == audit['imported_requests'] + audit['new_requests']
    assert len(audit['new_request_results']) == audit['new_requests']
    assert all(seals.get(k) == digest for k, digest in audit['new_request_results'].items())
    renders = {}
    for owner in spec['render_owners']:
        rel = Path(owner['result']['path'])
        assert not rel.is_absolute() and '..' not in rel.parts
        mounted = root / rel
        assert sha(mounted) == owner['result']['sha256'], 'Original render summary changed'
        render = read(mounted)
        for row in render['rows']:
            assert row['sample_id'] not in renders
            renders[row['sample_id']] = row
    expected = {row['id']: row for row in spec['rows']}
    observed = {row['sample_id']: row for row in result['rows']}
    assert len(observed) == result['samples'] == len(result['rows']) == len(expected)
    assert set(observed) == set(expected) == set(renders)
    used, extras = set(), []
    namespaces = ('dft',) if arm == 'DFT' else ('oracle', 'clean_condition', 'noise_condition')
    for sample, row in sorted(observed.items()):
        meta, render = expected[sample], renders[sample]
        assert row == read(scored / sample / 'result.json'), 'Reported row differs from original row'
        assert row['source_id'] == meta['source_id'] == render['source_id']
        assert row['attributes'] == meta['specifics'] == render['attributes']
        assert row['clean_sha256'] == render['clean_sha256']
        assert row['render_pairing'] == render['pairing'], 'Render pairing changed'
        assert set(row['scores']) == set(namespaces)
        for label in namespaces:
            audio = render['waves'][label]['sha256']
            cheap_req = dict(audio=audio, clean=row['clean_sha256'], attributes=list(row['attributes']),
                             kind='cheap', runtime=result['metric_binding'])
            vi_req = dict(audio=audio, reference=row['clean_sha256'], metric='ViSQOLAudio-3.3.3',
                          build=spec['visqol'], runtime=result['metric_binding'], sample_rate=48000,
                          resample='soxr_hq', mixdown='stereo mean', transport='PCM16 clamped',
                          support='three disjoint equal crops covering all 1320960 frames; arithmetic MOS mean')
            cheap, cheap_key = sealed_value(root, 'metrics', cheap_req)
            vi, vi_key = sealed_value(root, 'visqol-metrics', vi_req)
            assert row['scores'][label] == dict(ssim=cheap['ssim'], visqol=vi['value']), 'Score differs from original sealed metric'
            used.update((cheap_key, vi_key))
            extras.append(dict(sample_id=sample, arm=label, cheap_request=cheap_key,
                               visqol_request=vi_key, cheap=cheap, visqol=vi))
    assert set(audit['new_request_results']) <= used, 'Unexplained new metric request'
    files = [pin(path) for path in paths.values()]
    for request in sorted(seals):
        files.extend(pin(root / request / name) for name in ('intent.json', 'result.json', 'complete.json'))
    collection = dict(status='COMPLETE', files=files, metadata_only='Original mounted JSON seals verified on Kaggle')
    summary = dict(status='PASS_ORIGINAL_F0_SCORE_RECEIPTS', arm=arm, samples=result['samples'],
                   sources=result['sources'], result=pin(paths['result']), run_lock=pin(paths['run_lock']),
                   metric_audit=pin(paths['metric_audit']), sealed_requests=len(seals),
                   new_requests=audit['new_requests'], imported_requests=audit['imported_requests'],
                   row_requests=len(used), source_hash=sha(__file__),
                   collection_file_count=len(files), training_steps=0, model_calls=0, metric_calls=0,
                   statistical_calls=0, gpu_hours=0, mac_audio_bytes=0)
    return summary, collection, extras
