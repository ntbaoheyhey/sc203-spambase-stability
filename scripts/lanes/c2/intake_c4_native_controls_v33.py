"""Bind C4's native-render admission controls; do not execute its numerical code."""
from datetime import datetime, timezone
import json
from pathlib import Path

from account_pool_c2 import c2_guard, metadata
from intake_c3_fast import read, remote_result, sha
from kaggle_access import authenticate

PIN = 'cf5629629232b11ea9678c1cc1ccc8032dc1a7cb'
FOLDER = 'outputs/lanes/c4/jobs/c4-v33-render-controls-r3'
ROOT = Path(__file__).resolve().parents[3]


def main():
    leases = c2_guard()
    manifest = json.loads(read(PIN, FOLDER + '/manifest.json'))
    assert manifest['status'] == 'COMPLETE' and manifest['private_verified'] and manifest['version'] == 1
    assert manifest['account'] in leases['leases']['C4']
    kernel = json.loads(read(PIN, FOLDER + '/kernel-metadata.json'))
    assert kernel['is_private'] and not kernel['enable_gpu']
    script = read(PIN, FOLDER + '/run.py')
    assert sha(script) == manifest['script_sha256']
    assert script == read(manifest['submission_commit'], FOLDER + '/run.py')
    for item in manifest['inputs']:
        assert sha(read(manifest['submission_commit'], item['ref'])) == item['sha256']
    raw = read(PIN, FOLDER + '/collected/' + manifest['result_path'])
    result = json.loads(raw)
    producer = json.loads(read(PIN, 'outputs/lanes/c4/provenance/c4-v33-render-controls-r3_verified.json'))
    assert sha(raw) == producer['result_sha256']
    assert result['status'] == 'COMPLETE_C4_RENDER_CONTROLS' and result['all_pass']
    assert result['training_controls'] == 11 and result['render_controls'] == 10
    assert all(result[key] == 0 for key in ['gpu_h', 'real_audio_reads', 'model_calls', 'metric_calls'])
    for path, digest in result['source_hashes'].items():
        assert sha(read(manifest['submission_commit'], path)) == digest == producer['source_hashes'][path]
    outputs = {entry['path']: entry['sha256'] for entry in manifest['outputs']}
    assert outputs[FOLDER + '/collected/' + manifest['result_path']] == sha(raw)
    for suite, count in [('test_v33_training.py', 11), ('test_v33_render.py', 10)]:
        path = FOLDER + '/collected/c4-v33-render-controls/' + suite + '.log'
        log = read(PIN, path)
        assert sha(log) == outputs[path]
        assert ('Ran ' + str(count) + ' tests') in log.decode() and log.decode().rstrip().endswith('OK')
    delivery_path = 'outputs/lanes/c4/inputs/v33/dft0_e3_renderer_delivery.json'
    delivery_raw = read(PIN, delivery_path)
    assert sha(delivery_raw) == result['source_hashes'][delivery_path]
    delivery = json.loads(delivery_raw)
    bound = {}
    for name, text in delivery['files'].items():
        path = 'src/lanes/c2/' + name if name.startswith('iad/') else 'tests/lanes/c2/' + name
        assert text.encode() == read(delivery['c2_code_commit'], path) == (ROOT / path).read_bytes()
        assert sha(text.encode()) == delivery['file_hashes'][name]
        bound[path] = sha(text.encode())
    native = delivery['native_inputs']
    assert native['phase'] == 'E3-round1' and native['arm'] == 'DFT0_SONIC' and native['n_pairs'] == 28
    assert native['latent_source']['ref'] == 'vanthinhh/sc203-c3-v33-latent-fit4-r1'
    assert native['latent_source']['private'] and native['latent_source']['version'] == 1
    assert native['n_dev_sources'] == 4 and native['n_train_sources'] == 147 and native['train_dev_disjoint']
    assert not native['input_x_to_model'] and not native['gate_eligible']
    assert native['strengths'] == [1.0]
    assert delivery['latent_manifest_text'].encode() == (ROOT / 'outputs/lanes/c2/c3_devfit4_latents_v33.json').read_bytes()
    assert native['latent_result_sha256'] == sha(delivery['latent_manifest_text'].encode())
    assert native['waveform_result_sha256'] == sha((ROOT / 'outputs/lanes/c2/c3_devfit4_waveforms_v33.json').read_bytes())
    api = authenticate(manifest['account'])
    observed = metadata(api, 'kernel', manifest['kernel_ref'])
    assert observed['private'] and observed['version'] == 1 and observed['source_sha256'] == sha(script)
    assert remote_result(api, manifest['kernel_ref'], manifest['result_path'], sha(raw)) == raw
    proof = dict(status='VERIFIED_C4_NATIVE_RENDER_ADMISSION_CONTROLS',
        utc=datetime.now(timezone.utc).isoformat(), c4_pin=PIN, result_sha256=sha(raw),
        source_sha256=sha(script), private_source=observed, producer_proof=producer,
        c2_science_bindings=bound, training_controls=11, render_controls=10,
        n_dev_sources=4, n_pairs=28, n_train_sources=147, native_inputs_match=True,
        local_scientific_compute=False, local_audio_reads=0, numerical_renderer_proven=False,
        scope='Metadata admission/source controls only; no E3 training, renderer outcome or efficacy')
    out = ROOT / 'outputs/lanes/c2/c4_native_render_controls_v33.json'
    assert not out.exists()
    out.write_text(json.dumps(proof, indent=2) + '\n')
    print(json.dumps({key: value for key, value in proof.items()
                      if key not in ['producer_proof', 'c2_science_bindings']}, indent=2))


if __name__ == '__main__':
    main()
