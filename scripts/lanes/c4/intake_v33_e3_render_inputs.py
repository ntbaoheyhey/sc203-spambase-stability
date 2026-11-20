"""Bind existing DEV_FIT4 native latents for the future no-X E3 renderer."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess

from guards import ROOT, check_local
from account_pool_c4 import metadata
from kaggle_access import authenticate
from intake_v33_dft0_renderer import remote_small
from src.lanes.c4.baselines.v33_e3_delivery import validate_e3_delivery, CODE


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(pin, path):
    return subprocess.check_output(['git', 'show', pin + ':' + path])


def main():
    check_local(ROOT)
    base = Path('outputs/lanes/c4/inputs/v33')
    dest = base / 'dft0_e3_render_inputs.json'
    latent_dest = base / 'e3_devfit4_latents.json'
    renderer_dest = base / 'dft0_e3_renderer_delivery.json'
    assert not dest.exists() and not latent_dest.exists() and not renderer_dest.exists()
    delivery = json.loads((base / 'devfit_p001_delivery.json').read_text())
    renderer = json.loads((base / 'dft0_renderer_delivery.json').read_text())
    training = validate_e3_delivery(json.loads((base / 'dft0_e3_delivery.json').read_text()))
    references = json.loads((base / 'devfit_p001_references.json').read_text())
    consumer_raw = (base / 'devfit_p001_consumer_receipt.json').read_bytes()
    consumer = json.loads(consumer_raw)
    assert sha(consumer_raw) == delivery['releases']['consumer']['result_sha256']
    assert consumer['status'] == 'PASS' and consumer['n_items'] == 28
    assert renderer['c2_code_commit'] == CODE
    for name, body in renderer['files'].items():
        assert sha(body.encode()) == renderer['file_hashes'][name]
        if name.startswith('iad/'):
            assert read(CODE, 'src/lanes/c2/' + name) == body.encode()
    for name in ['iad/model.py', 'iad/checkpoint.py', 'iad/render.py', 'iad/chunked_data.py']:
        assert renderer['files'][name] == training['intake']['c2_files'][name]
    source = delivery['releases']['latent']
    folder = 'outputs/lanes/c3/jobs/c3-v33-latent-fit4-r1/'
    manifest = json.loads(read(source['commit'], folder + 'manifest.json'))
    raw = read(source['commit'], folder + 'collected/' + manifest['result_path'])
    assert sha(raw) == source['result_sha256']
    api = authenticate('hoangan269')
    observed = metadata(api, 'kernel', source['ref'])
    assert all(observed[k] == source[k] for k in ['ref', 'private', 'version', 'source_sha256'])
    assert observed['private'] and observed['version'] == 1
    assert api.kernels_status(source['ref']).status.name == 'COMPLETE'
    assert remote_small(api, source['ref'], manifest['result_path'], sha(raw)) == raw
    wave = delivery['releases']['stage']
    wave_source = metadata(api, 'kernel', wave['ref'])
    assert all(wave_source[k] == wave[k] for k in ['ref', 'private', 'version', 'source_sha256'])
    assert renderer['dev_result_sha256'] == wave['result_sha256']
    assert remote_small(api, wave['ref'], 'c3-v33-waveforms/result.json', wave['result_sha256']) == (base / 'devfit_waveforms28_release.json').read_bytes()
    result = json.loads(raw)
    assert result['status'] == 'COMPLETE' and result['n_complete'] == result['n_requested'] == 28
    assert not result['failures'] and not result['remaining_ids']
    assert result['contract_sha256'] == training['training_contract']['latent_contract_sha256']
    assert result['split_lock_sha256'] == renderer['split_lock_sha256'] == consumer['split_lock_sha256']
    items = result['items']
    assert [i['row_id'] for i in items] == renderer['row_ids']
    receipts = {r['row_id']: r for r in consumer['receipts']}
    refs = {r['row_id']: r for r in references['items']}
    train_sources = set(training['intake']['source_ids'])
    dev_sources = set(i['source_id'] for i in items)
    assert len(train_sources) == 147 and len(dev_sources) == 4 and not train_sources & dev_sources
    bindings = []
    for item in items:
        receipt = receipts[item['row_id']]
        relative = receipt['latent_record']['path']
        record_raw = read(source['commit'], folder + 'collected/' + relative)
        assert sha(record_raw) == item['record_sha256'] == receipt['latent_record']['sha256']
        record = json.loads(record_raw)
        assert record['row_id'] == item['row_id'] and record['source_id'] == item['source_id']
        assert record['split'] == 'DEV_FIT' and record['inner_split'] == 'train'
        assert record['latent_shape'] == receipt['tensor_shape'] == [2, 64, 645]
        assert record['latent_dtype'] == receipt['tensor_dtype'] == 'float32'
        assert record['starts'] == [0, 880640] and record['valid_samples'] == [1320960, 442360]
        assert record['input_frames'] == 1323000 and record['score_support'] == [0, 1320960]
        assert record['contract_sha256'] == result['contract_sha256']
        assert record['split_lock_sha256'] == result['split_lock_sha256']
        for role in ['C', 'X']:
            arm = refs[item['row_id']]['arms'][role]
            assert record[role + '_flac_sha256'] == arm['sha256'] == receipt['arms'][role]['sha256']
            assert record[role + '_pcm_float32_sha256'] == arm['pcm_float32_sha256'] == receipt['arms'][role]['pcm_float32_sha256']
        latent_file = next(f for f in record['files'] if f['name'] == 'latents.npz')
        bindings.append(dict(row_id=item['row_id'], source_id=item['source_id'],
            record_path=relative, record_sha256=sha(record_raw), latent_sha256=latent_file['sha256']))
    proof = dict(schema='sc203-c4-e3-render-inputs-v1', utc=datetime.now(timezone.utc).isoformat(),
        phase='E3-round1', arm='DFT0_SONIC', strengths=[1.0], input_x_to_model=False,
        c2_code_commit=CODE, c3_commit=source['commit'], account_readback='hoangan269',
        latent_source=observed, latent_result_path=manifest['result_path'],
        latent_result_sha256=sha(raw), latent_contract_sha256=result['contract_sha256'],
        waveform_source=wave_source, waveform_result_sha256=wave['result_sha256'],
        split_lock_sha256=result['split_lock_sha256'], consumer_sha256=sha(consumer_raw),
        consumer_source=delivery['releases']['consumer'], row_bindings=bindings,
        n_pairs=28, n_dev_sources=4, n_train_sources=147, train_dev_disjoint=True,
        source_ids=renderer['source_ids'], row_ids=renderer['row_ids'],
        renderer_delivery_sha256=sha((base / 'dft0_renderer_delivery.json').read_bytes()),
        training_delivery_sha256=sha((base / 'dft0_e3_delivery.json').read_bytes()),
        render_science_hashes=renderer['file_hashes'], local_audio_reads=0,
        local_tensor_reads=0, numerical_execution=False, checkpoint_ready=False,
        submission_authorized=False, gate_eligible=False,
        scope='Input and source readiness only; reuse existing Kaggle consumer receipt; no E3 checkpoint, render or quality outcome')
    latent_dest.write_bytes(raw)
    dest.write_text(json.dumps(proof, indent=2) + '\n')
    renderer = dict(renderer, native_inputs=proof, latent_manifest_text=raw.decode())
    renderer_dest.write_text(json.dumps(renderer, indent=2) + '\n')
    print(json.dumps({k: proof[k] for k in ['arm', 'n_pairs', 'n_dev_sources', 'n_train_sources', 'train_dev_disjoint', 'checkpoint_ready']}))


if __name__ == '__main__':
    main()
