"""Independently bind C3's CPU mount audit to the paired E2 full draft."""
import ast
import base64
from datetime import datetime, timezone
import json
from pathlib import Path
import zlib

from intake_c3_fast import read, remote_result, sha
from account_pool_c2 import c2_guard, metadata
from kaggle_access import authenticate

PIN = 'f94b6271da3b7ab42a4f30ca6531d584a09841d3'
AUDIT = 'outputs/lanes/c3/jobs/c3-v33-e2-full-runtime-audit-r2'
DRAFT = 'outputs/lanes/c3/jobs/c3-v33-e2-full-vocal-draft-r2'
ROOT = Path(__file__).resolve().parents[3]


def bundle(raw):
    values = [ast.literal_eval(node.value) for node in ast.parse(raw).body
              if isinstance(node, ast.Assign) and any(isinstance(target, ast.Name)
              and target.id == 'BLOB' for target in node.targets)]
    assert len(values) == 1
    return json.loads(zlib.decompress(base64.b64decode(values[0])))


def main():
    leases = c2_guard()
    manifest = json.loads(read(PIN, AUDIT + '/manifest.json'))
    assert manifest['status'] == 'COMPLETE' and manifest['worker_status'] == 'PASS'
    assert manifest['version'] == 1 and manifest['private_verified']
    assert manifest['account'] in leases['leases']['C3']
    script = read(PIN, AUDIT + '/run.py')
    assert sha(script) == manifest['script_sha256']
    audit = bundle(script)
    spec = audit['spec']
    draft_script = read(PIN, DRAFT + '/run.py')
    draft = bundle(draft_script)
    assert sha(draft_script) == '1303eeb8fd91542e1d61079673720e0b067d943e6c103a59c4d843d705fbff2a'
    draft_metadata = json.loads(read(PIN, DRAFT + '/kernel-metadata.json'))
    audit_metadata = json.loads(read(PIN, AUDIT + '/kernel-metadata.json'))
    assert not audit_metadata['enable_gpu'] and draft_metadata['enable_gpu']
    for field, spec_field in [('kernel_sources', 'mount_kernel_sources'),
                              ('dataset_sources', 'mount_dataset_sources')]:
        assert audit_metadata[field] == draft_metadata[field] == spec[spec_field]
    for item in manifest['inputs']:
        assert sha(read(PIN, item['ref'])) == item['sha256']
    for path, digest in manifest['source_hashes'].items():
        assert sha(read(PIN, path)) == digest
    for path, text in audit['files'].items():
        assert text.encode() == read(PIN, path)
        assert sha(text.encode()) == spec['source_hashes'][path]
    for path, text in draft['files'].items():
        assert text.encode() == read(PIN, path)
        assert sha(text.encode()) == draft['spec']['source_hashes'][path]
    request_raw = (ROOT / 'outputs/lanes/c2/requests/paired_e2_p001_full_draft_v33.json').read_bytes()
    request = json.loads(request_raw)
    assert spec['request_sha256'] == draft['spec']['request_sha256'] == sha(request_raw)
    assert read(PIN, 'outputs/lanes/c3/requests/paired_e2_p001_full_draft_v33.json') == request_raw
    for key in ['items', 'candidate_arms', 'renderer_provenance_by_arm', 'paired_request_origins']:
        assert draft['spec'][key] == request[key]
        for component in draft['spec']['components'].values():
            assert component[key] == request[key]
    metric = json.loads(draft['files']['src/lanes/c3/eval/c1_metric_pins.json'])
    sources = json.loads(draft['files']['src/lanes/c3/eval/c1_sources.json'])
    source_bundle = json.loads(zlib.decompress(base64.b64decode(sources['payload'])))
    assets = [dict(path=pin['name'], sha256=pin['sha256'], unique_path=True)
              for pin in json.loads(source_bundle['metric-cache-manifest.json'])['files']]
    separator = json.loads(draft['files']['src/lanes/c3/eval/separator_pins.json'])
    assets += [dict(path='offline-wheels.bin', sha256=metric['offline_bootstrap']['archive_sha256'], unique_path=True),
               dict(path='visqol-build/visqol', sha256=metric['visqol']['binary_sha256']),
               dict(path='visqol-build/libsvm_nu_svr_model.txt', sha256=metric['visqol']['model_sha256']),
               dict(path='k0-stage/result.json', sha256=separator['runtime_sha256']),
               dict(path='v29-train-stage/result.json', sha256=separator['stage_sha256']),
               dict(path='analysis-wheels.bin', sha256=separator['analysis_wheels']['archive_sha256'])]
    assets += [dict(path=p['path'], sha256=p['sha256']) for p in separator['assets']]
    assets += [dict(path=p['file'], sha256=p['sha256']) for p in separator['demucs_checkpoints']]
    for item in request['items']:
        assets += [{key: pin[key] for key in ['path', 'sha256']}
                   for pin in [item['reference_record'], *item['arms'].values()]]
    expected = {(pin['path'], pin['sha256']): pin for pin in assets}
    assert len(expected) == len(spec['assets']) == 265
    assert expected == {(pin['path'], pin['sha256']): pin for pin in spec['assets']}
    raw = read(PIN, AUDIT + '/collected/' + manifest['result_path'])
    result = json.loads(raw)
    assert sha(raw) == 'dc3be3fa33a3b34af95a780c011809c4847909b7c0e9796e1575add33c09cbf8'
    assert result['status'] == 'PASS' and not result['numerical_runtime_validated']
    assert all(result[key] == 0 for key in ['model_calls', 'metric_calls', 'audio_decodes', 'gpu_calls'])
    assert result['request_sha256'] == sha(request_raw)
    assert result['source_hashes'] == spec['source_hashes']
    assert result['kernel_sources'] == spec['mount_kernel_sources']
    assert result['dataset_sources'] == spec['mount_dataset_sources']
    assert len(result['rows']) == len(expected)
    seen = set()
    for row in result['rows']:
        pin = row['pin']; identity = (pin['path'], pin['sha256'])
        assert identity not in seen and pin == expected[identity]
        assert row['status'] == 'PASS' and len(row['matching_paths']) == 1
        assert row['candidate_count'] >= 1
        if pin.get('unique_path'):
            assert row['candidate_count'] == 1
        assert not Path(row['matching_paths'][0]).is_absolute()
        seen.add(identity)
    assert seen == set(expected)
    api = authenticate(manifest['account'])
    observed = metadata(api, 'kernel', manifest['kernel_ref'])
    assert observed['private'] and observed['version'] == 1
    assert observed['source_sha256'] == manifest['script_sha256']
    assert remote_result(api, manifest['kernel_ref'], manifest['result_path'], sha(raw)) == raw
    proof = dict(status='VERIFIED_C3_FULL_AUDIT_INTAKE', utc=datetime.now(timezone.utc).isoformat(),
                 c3_pin=PIN, audit_job=AUDIT, draft_job=DRAFT,
                 audit_script_sha256=sha(script), draft_script_sha256=sha(draft_script),
                 result_sha256=sha(raw), request_sha256=sha(request_raw),
                 private_source=observed, exact_assets=len(expected),
                 kernel_sources=result['kernel_sources'], dataset_sources=result['dataset_sources'],
                 all_draft_assets_and_mounts_matched=True,
                 numerical_runtime_validated=False, actual_gpu_hardware_observed=False,
                 local_numerical_computation=False, full_submission_authorized=False)
    destination = ROOT / 'outputs/lanes/c2/full_runtime_audit_verified_v33.json'
    assert not destination.exists(), 'Preserve prior evidence'
    destination.write_text(json.dumps(proof, indent=2) + '\n')
    print(json.dumps(proof, indent=2))


if __name__ == '__main__':
    main()
