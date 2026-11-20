"""Read a bound C3 diagnostic summary using its pinned metadata validator."""
import ast
import base64
import csv
from datetime import datetime, timezone
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import subprocess
import zlib

from guards import ROOT, check_local
from account_pool_c4 import metadata
from kaggle_access import authenticate
from dispatch_io import read_status
from intake_v33_dft0_renderer import remote_small

PIN = 'ec4c2a5dc55a25dfaedc06c481dc8ef037492f10'
JOB = 'c3-v33-iad-e2-diag-summary-r1'
RESULT = '3bcc7bad1a599e42d28cfb403240d34e51149f3fecf2cfbf04458499f48dca97'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


@lru_cache(maxsize=None)
def read(pin, path):
    return subprocess.check_output(['git', 'show', pin + ':' + path], cwd=ROOT)


def main():
    check_local(ROOT)
    dest = Path('outputs/lanes/c4/scores/v33_iad_wave_summary')
    assert not dest.exists(), 'Preserve prior intake'
    remote = subprocess.check_output(['git', 'ls-remote', 'origin',
                                     'refs/heads/lane/c3-verify'], text=True).split()[0]
    subprocess.run(['git', 'merge-base', '--is-ancestor', PIN, remote], check=True)
    folder = 'outputs/lanes/c3/jobs/' + JOB + '/'
    manifest = json.loads(read(PIN, folder + 'manifest.json'))
    assert manifest['status'] == 'COMPLETE' and manifest['version'] == 1 and manifest['private_verified']
    source = read(manifest['submission_commit'], folder + 'run.py')
    assert sha(source) == manifest['script_sha256']
    tree = ast.parse(source)
    blob = next(ast.literal_eval(node.value) for node in tree.body if isinstance(node, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == 'BLOB' for t in node.targets))
    payload = json.loads(zlib.decompress(base64.b64decode(blob)))
    spec = payload['spec']
    for name, body in payload['files'].items():
        assert sha(body.encode()) == spec['source_hashes'][name] == manifest['source_hashes'][name]
        assert body.encode() == read(spec['code_commit'], name)
    path = folder + 'collected/' + manifest['result_path']
    raw = read(PIN, path)
    output = next(p for p in manifest['outputs'] if p['path'] == path)
    assert sha(raw) == output['sha256'] == RESULT and len(raw) == output['bytes'] < 5_000_000
    result = json.loads(raw)
    assert result['status'] == 'COMPLETE' and result['source_hashes'] == spec['source_hashes']
    assert result['split_lock_sha256'] == spec['split_lock_sha256'] and result['gate_eligible'] is False
    assert result['seed'] == 20261120 and result['bootstrap_draws'] == 10000
    prior = json.loads(Path('outputs/lanes/c4/scores/v33_iad_wave_diagnostics/intake.json').read_text())
    original_raw = read(prior['c3_commit'], prior['result_path'])
    assert sha(original_raw) == prior['result_sha256'] == result['diagnostic_result']['sha256']
    original = json.loads(original_raw)
    assert result['original_rows'] == original['rows'] and result['request_sha256'] == prior['request_sha256']
    request_path = 'outputs/lanes/c3/requests/iad_e2_p001_fast_v33.json'
    request_raw = read(prior['c3_commit'], request_path)
    assert sha(request_raw) == prior['request_sha256']
    request = json.loads(request_raw)
    assert spec['items'] == request['items'] and spec['arms'] == request['candidate_arms']
    validator_path = 'scripts/lanes/c3/verify_cpu_supplement_v33.py'
    validator = read(PIN, validator_path)
    namespace = dict(__name__='c4_pinned_c3_metadata_validator')
    exec(compile(validator, validator_path, 'exec'), namespace)

    def bound_original(pin):
        assert pin == result['diagnostic_result']
        return original

    namespace['local_original'] = bound_original
    # Only this metadata-only function is called. The C3 file-writing entrypoint
    # and the embedded numerical worker are never executed on the Mac.
    checked = namespace['diagnostic_summary'](spec, result)
    c3_proof_path = 'outputs/lanes/c3/provenance/' + JOB + '_verified.json'
    proof_raw = read(PIN, c3_proof_path)
    proof = json.loads(proof_raw)
    assert all(proof[key] == value for key, value in checked.items())
    assert proof['result_sha256'] == RESULT and checked['n_rows'] == 140 and checked['n_sources'] == 4
    assert checked['tables'] == 350 and checked['source_rows'] == 840
    assert result['audio_reads'] == result['model_calls'] == result['scorer_calls'] == 0
    api = authenticate(manifest['account'])
    observed = metadata(api, 'kernel', manifest['kernel_ref'])
    assert observed['private'] and observed['version'] == 1 and observed['source_sha256'] == manifest['script_sha256']
    assert read_status(manifest['account'], manifest['kernel_ref']) == 'COMPLETE'
    assert remote_small(api, manifest['kernel_ref'], manifest['result_path'], RESULT) == raw
    dest.mkdir(parents=True)
    for name in ['tables', 'source_rows']:
        with (dest / (name + '.csv')).open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(result[name][0]))
            writer.writeheader()
            writer.writerows(result[name])
    metadata_result = {k: v for k, v in result.items() if k not in {'tables', 'source_rows', 'original_rows'}}
    metadata_result['overall'] = [row for row in result['tables'] if row['stratum_kind'] == 'all']
    (dest / 'summary.json').write_text(json.dumps(metadata_result, ensure_ascii=False, indent=2) + '\n')
    intake = dict(utc=datetime.now(timezone.utc).isoformat(), c3_commit=PIN, private_source=observed,
        result_path=path, result_sha256=RESULT, result_bytes=len(raw),
        original_diagnostic_result_sha256=prior['result_sha256'], original_rows_unchanged=True,
        c3_proof_path=c3_proof_path, c3_proof_sha256=sha(proof_raw),
        validator_path=validator_path, validator_sha256=sha(validator), validation=checked,
        n_pairs=28, seed=20261120, bootstrap_draws=10000, source_hashes=result['source_hashes'],
        files={p.name: sha(p.read_bytes()) for p in dest.iterdir()},
        local_numerical_aggregation=False, local_audio_reads=0, local_model_calls=0,
        alignment_or_gain_applied=False, gate_eligible=False,
        scope='Metadata readback and pinned C3 diagnostic validation; original IAD E2 five arms only, no method selection')
    (dest / 'intake.json').write_text(json.dumps(intake, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(dict(c3_commit=PIN, result_sha256=RESULT, **checked)))


if __name__ == '__main__':
    main()
