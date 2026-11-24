"""Validate cache identity before source CV; currently synthetic scope only.

Hashes bind evidence together; they do not prove that an evaluator actually ran.
A real adapter must construct trusted expectations from verified audio/runtime
receipts and check the gates before this contract can accept official validation.
"""
import copy
from dataclasses import asdict
from b1_trial_journal import canonical, digest
from b1_selection_cv import BRANCHES, validate_manifest, validate_scores

RUNTIME_PINS = {'scorer_sha256', 'transform_sha256', 'pcm_export_sha256',
                'package_lock_sha256', 'stft_lock_sha256'}


def hash_value(value):
    return digest(canonical(value))


def valid_hash(value):
    return isinstance(value, str) and len(value) == 64 and all(c in '0123456789abcdef' for c in value)


def validate_expectation(rows, config, input_pins, runtime, *, scope):
    if scope != 'synthetic':
        raise RuntimeError('Real cache provenance/gate adapter is not connected')
    validate_manifest(rows, scope)
    config.validate()
    if set(input_pins) != {r['sample_id'] for r in rows}:
        raise ValueError('Input pins must exactly cover the selection manifest')
    for pins in input_pins.values():
        if set(pins) != {'X','V','S','C'} or not all(valid_hash(v) for v in pins.values()):
            raise ValueError('Four verified waveform hashes required per sample')
    if set(runtime) != RUNTIME_PINS | {'support_frames', 'sample_rate', 'channels', 'pcm_subtype'}:
        raise ValueError('Complete canonical runtime and export identity required')
    if not all(valid_hash(runtime[k]) for k in RUNTIME_PINS):
        raise ValueError('Invalid runtime source hash')
    if type(runtime['support_frames']) is not int or runtime['support_frames'] < 2048 or runtime['sample_rate'] != 44100 or runtime['channels'] != 2 or runtime['pcm_subtype'] != 'PCM_16':
        raise ValueError('Explicit common support, stereo44.1kHz and PCM16 required')


def validate_bundle(bundle, *, rows, config, input_pins, runtime, scope):
    validate_expectation(rows, config, input_pins, runtime, scope=scope)
    if set(bundle) != {'schema', 'scope', 'manifest_sha256', 'config', 'input_pins', 'runtime', 'scores', 'receipts'}:
        raise ValueError('Unknown or incomplete score-cache schema')
    if bundle['schema'] != 1 or bundle['scope'] != scope or bundle['manifest_sha256'] != hash_value(rows):
        raise ValueError('Cache manifest or scope changed')
    if bundle['config'] != asdict(config) or bundle['input_pins'] != input_pins or bundle['runtime'] != runtime:
        raise ValueError('Cache configuration, inputs or runtime changed')
    table = bundle['scores']
    validate_scores(rows, table)
    ids = {r['sample_id'] for r in rows}
    if set(bundle['receipts']) != set(BRANCHES):
        raise ValueError('Missing branch receipts')
    for branch in BRANCHES:
        receipts = bundle['receipts'][branch]
        if set(receipts) != ids:
            raise ValueError('Missing or extra per-sample cache receipt')
        for sid, receipt in receipts.items():
            if set(receipt) != {'render', 'metric'}:
                raise ValueError('Render and metric receipts required')
            render = receipt['render']; metric = receipt['metric']
            config_pin = (hash_value(dict(baseline=branch)) if branch in ('X','S')
                          else hash_value(dict(config=asdict(config), resolved_variant=branch)))
            expected_render = dict(config_sha256=config_pin,
                transform_inputs_sha256=hash_value({b:input_pins[sid][b] for b in ('X','V','S')}),
                runtime_sha256=hash_value(runtime))
            if set(render) != set(expected_render) | {'pcm_sha256'} or not valid_hash(render['pcm_sha256']):
                raise ValueError('Invalid rendered waveform identity')
            if any(render[k] != v for k,v in expected_render.items()):
                raise ValueError('Render does not match the expected transform or inputs')
            expected_metric = dict(render_receipt_sha256=hash_value(render),
                audio_pcm_sha256=render['pcm_sha256'], clean_input_sha256=input_pins[sid]['C'],
                runtime_sha256=hash_value(runtime), score_sha256=hash_value(table[branch][sid]))
            if metric != expected_metric:
                raise ValueError('Metric does not match its audio, clean reference, runtime or values')
    if config.alpha == 0:
        for branch in ('B1-0', 'B1-C'):
            if table[branch] != table['S'] or any(bundle['receipts'][branch][sid]['render']['pcm_sha256'] !=
                bundle['receipts']['S'][sid]['render']['pcm_sha256'] for sid in ids):
                raise ValueError('Alpha0 must reuse exactly the SonicMaster PCM and scores')
    return copy.deepcopy(table), dict(bundle_sha256=hash_value(bundle), samples=len(rows),
        sources=len({r['source_id'] for r in rows}), scope=scope,
        external_execution_verified=False, provenance_contract='identity_binding_only')
