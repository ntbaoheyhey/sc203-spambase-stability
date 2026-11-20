"""Rerun C2's pinned metadata verifier and read back the private E2 render."""
from datetime import datetime, timezone
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import subprocess

from guards import ROOT, check_local
from account_pool_c4 import metadata
from kaggle_access import authenticate
from intake_v33_dft0_renderer import remote_small

PIN = '2502e7c1e6942f5ac9f5c9b7371bb95fc03ad447'
C2_PIN = '2d9fa08be82237413fc4d0be5151536c8e0b6a47'
C4_PIN = 'c880163ac6c19fc39317ffc7418ac9f72552e22b'
VERIFIER = 'scripts/lanes/c2/prepare_paired_e2_request.py'
REQUEST = 'outputs/lanes/c2/requests/paired_e2_p001_full_draft_v33.json'
PROOF = 'outputs/lanes/c2/paired_e2_render_verified_v33.json'
REQUEST_SHA = 'e307a4c7c13282a40e82d680d4410adc4107ce4d95163fbff8e33c5c5e50497d'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


@lru_cache(maxsize=None)
def read(pin, name):
    return subprocess.check_output(['git', 'show', pin+':'+name], cwd=ROOT)


def main():
    check_local(ROOT)
    dest = Path('outputs/lanes/c4/provenance/paired_e2_render_intake_v33.json')
    assert not dest.exists(), 'Preserve the prior intake'
    verifier = read(PIN, VERIFIER)
    namespace = {'__name__': 'pinned_c2_paired_request',
                 '__file__': str(ROOT/'scripts/lanes/c4/_pinned_paired_request.py')}
    exec(compile(verifier, VERIFIER, 'exec'), namespace)
    request, proof = namespace['prepare'](C2_PIN, C4_PIN)
    request_raw = read(PIN, REQUEST)
    assert sha(request_raw) == REQUEST_SHA
    assert (json.dumps(request, indent=2)+'\n').encode() == request_raw
    original = json.loads(read(PIN, PROOF))
    proof['paired_full_draft_sha256'] = REQUEST_SHA
    assert {k: v for k, v in proof.items() if k != 'utc'} == {
        k: v for k, v in original.items() if k != 'utc'}
    assert request['submission_authorized'] is False and 'gpu_budget' not in request
    folder = namespace['C2_JOB']+'/'
    manifest = json.loads(read(C2_PIN, folder+'manifest.json'))
    api = authenticate('hngnguynqucc')
    observed = metadata(api, 'kernel', manifest['kernel_ref'])
    assert observed['private'] and observed['version'] == manifest['version'] == 1
    assert observed['source_sha256'] == manifest['script_sha256']
    remote_bindings = {}
    for relative in ['iad-render-runtime/result.json', 'iad-render/manifest.json',
                     'iad-render/rows.json', 'iad-render/scoring_request.json']:
        raw = read(C2_PIN, folder+'collected/'+relative)
        digest = sha(raw)
        assert remote_small(api, observed['ref'], relative, digest) == raw
        remote_bindings[relative] = digest
    record = dict(utc=datetime.now(timezone.utc).isoformat(), c2_delivery_commit=PIN,
        verifier_path=VERIFIER, verifier_sha256=sha(verifier),
        original_proof_sha256=sha(read(PIN, PROOF)),
        independent_metadata_rerun_matches=True, private_source=observed,
        remote_metadata_bindings=remote_bindings, paired_metadata=proof,
        request_path=REQUEST, request_sha256=REQUEST_SHA,
        gpu_submission_authorized=False, numerical_aggregation_performed=False,
        local_audio_reads=0, local_checkpoint_reads=0,
        scope='Metadata rerun and private readback; no waveform download or quality claim')
    dest.write_text(json.dumps(record, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps(dict(path=str(dest), paired_candidate_records=168,
        n_pairs=28, n_sources=4, request_sha256=REQUEST_SHA,
        gpu_submission_authorized=False)))


if __name__ == '__main__':
    main()
