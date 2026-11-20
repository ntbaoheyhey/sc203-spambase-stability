"""CPU-only private input bootstrap; never decode audio or read score outputs."""
import hashlib
import json
from pathlib import Path
import time


def run(spec):
    started = time.monotonic()
    input_root = Path('/')/'kaggle'/'input'
    output = Path('/')/'kaggle'/'working'/'c2-bootstrap'
    output.mkdir(parents=True, exist_ok=True)
    mounts, pins = [], []
    located = {}
    for resource in spec['resources']:
        slug = resource['ref'].split('/')[1]
        candidates = set()
        for pattern in [slug, '*/'+slug, '*/*/'+slug]:
            candidates.update(p for p in input_root.glob(pattern) if p.is_dir())
        good = len(candidates) == 1
        if good:
            located[resource['ref']] = next(iter(candidates))
        mounts.append(dict(ref=resource['ref'], mount_count=len(candidates), pass_=good))
    for pin in spec['mount_pins']:
        root = located.get(pin['ref'])
        path = root/pin['relative_path'] if root else None
        digest = hashlib.sha256(path.read_bytes()).hexdigest() if path and path.is_file() else None
        pins.append(dict(ref=pin['ref'], relative_path=pin['relative_path'],
            expected_sha256=pin['sha256'], actual_sha256=digest, pass_=digest == pin['sha256']))
    passed = all(row['pass_'] for row in mounts+pins) and bool(pins)
    result = dict(status='COMPLETE_C2_BOOTSTRAP' if passed else 'FAILED_C2_BOOTSTRAP',
        account=spec['account'], mounts=mounts, manifest_hash_pins=pins,
        spec_sha256=hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest(),
        input_receipt_sha256=spec['input_receipt_sha256'], scientific_compute=False,
        audio_decoded=False, gpu_requested=False, cuda_validation='NOT_REQUIRED_CPU_ONLY',
        bootstrap_pass=passed, wall_s=time.monotonic()-started)
    (output/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(dict(event='C2_BOOTSTRAP_RESULT', account=spec['account'], pass_=passed)), flush=True)
    assert passed, 'Private input mount or manifest hash mismatch'


SPEC = {'account': 'sirvesta128', 'resources': [{'kind': 'dataset', 'ref': 'aajayagh/sc203-frozen-assets-20261104'}, {'kind': 'dataset', 'ref': 'aajayagh/sc203-v25-analysis-wheels'}, {'kind': 'dataset', 'ref': 'lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'}, {'kind': 'dataset', 'ref': 'lquangnhtt/sc203-v5-offline-assets-20261106'}, {'kind': 'kernel', 'ref': 'aajayagh/sc203-v25-k0-stage-aajayagh-r1'}, {'kind': 'kernel', 'ref': 'lquangnhtt/sc203-v29-train-stage-r1'}], 'input_receipt_sha256': '9880cbbb6549eaddfe0872770184378172dbf6269fc33d7cedbfd304275bd7cd', 'mount_pins': [{'ref': 'aajayagh/sc203-v25-k0-stage-aajayagh-r1', 'relative_path': 'k0-stage/result.json', 'sha256': '471b783b1eb2bea86cdf2bfcef70c3789632e8794c2013a26c7250c749925c99'}]}
run(SPEC)
