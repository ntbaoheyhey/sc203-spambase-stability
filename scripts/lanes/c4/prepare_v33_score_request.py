"""Convert verified C4 render metadata into a request for the pinned C3 scorer.

No waveforms or metrics are read locally. C3 owns submission and evaluation.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from guards import ROOT, check_local, job_folder
from package_c4 import unpack
from plan_v33_shards import C3_COMMIT, C3_DIR, EXPECTED
from src.lanes.c4.baselines.v33_contract import canonical_hash, validate_fit


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--render-folder', type=Path, required=True)
    parser.add_argument('--references', type=Path, required=True)
    parser.add_argument('--harness-commit', required=True)
    parser.add_argument('--profile', choices=['fast', 'full'], required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    check_local(ROOT)
    assert args.output.parent == Path('outputs/lanes/c4/requests') and not args.output.exists()
    assert args.references.is_relative_to(Path('outputs/lanes/c4')) and '..' not in args.references.parts
    assert len(args.harness_commit) == 40
    folder = job_folder(ROOT, args.render_folder)
    manifest = json.loads((folder/'manifest.json').read_text())
    proof_path = Path('outputs/lanes/c4/provenance')/(folder.name+'_verified.json')
    proof = json.loads(proof_path.read_text())
    result_path = folder/'collected'/manifest['result_path']
    result = json.loads(result_path.read_text())
    assert manifest['status'] == 'COMPLETE' and manifest['private_verified']
    assert proof['all_pass'] and proof['private_verified'] and proof['kernel_ref'] == manifest['kernel_ref']
    assert proof['result_sha256'] == sha(result_path) and result['all_pass'] and result['split'] == 'DEV_FIT'
    assert proof['version'] == manifest['version'] and proof['script_sha256'] == sha(folder/'run.py')
    payload = unpack(folder/'run.py')
    fit = validate_fit(payload['spec']['input_manifest'])
    assert canonical_hash(fit) == result['input_manifest_sha256']
    assert result['source_hashes'] == proof['source_hashes'] == manifest['source_hashes']
    arm = manifest['authority']['arm']
    expected = {'BLEND_M1': {*(f'BLEND_{a:02d}' for a in range(11)), 'M1'},
                'POST': {'POST'}, 'D3': {'SEP_SM', 'SEP_SM_V'}}[arm]
    render_rows = result['rows']
    assert [r['pair_id'] for r in render_rows] == [r['pair_id'] for r in fit['rows']]
    refs = json.loads(args.references.read_text())
    assert refs['schema'] == 'sc203-c4-scoring-references-v1' and refs['split'] == 'DEV_FIT'
    by_id = {item['row_id']: item for item in refs['items']}
    assert len(by_id) == len(refs['items']) and set(by_id) == {r['pair_id'] for r in render_rows}
    raw = subprocess.check_output(['git', 'show', C3_COMMIT+':'+C3_DIR+'DEV_FIT_rows.jsonl'])
    assert hashlib.sha256(raw).hexdigest() == EXPECTED['DEV_FIT_rows.jsonl']
    membership = {r['row_id']: r for r in map(json.loads, raw.splitlines())}
    lock = subprocess.check_output(['git', 'show', C3_COMMIT+':'+C3_DIR+'lock.json'])
    assert hashlib.sha256(lock).hexdigest() == refs['split_lock_sha256']
    items = []
    aliases = {'BLEND_00': 'S', 'BLEND_10': 'X'} if arm == 'BLEND_M1' else {}
    candidate_arms = ['S', 'X', *(f'BLEND_{a:02d}' for a in range(1, 10)), 'M1'] if aliases else ['S', *sorted(expected)]
    for rendered, original in zip(render_rows, fit['rows']):
        item = copy.deepcopy(by_id[rendered['pair_id']])
        assert set(item['arms']) == {'C', 'X', 'S'}
        assert item['source_id'] == rendered['source_id'] == original['source_id']
        observed_inputs = {'S': rendered['input']} if arm == 'POST' else rendered['inputs']
        for role in ('X', 'S'):
            assert item['arms'][role]['sha256'] == original['inputs'][role]['sha256']
            assert item['arms'][role]['frames'] == 1323000
            if role in observed_inputs:
                observed = observed_inputs[role]
                assert observed['sha256'] == item['arms'][role]['sha256']
                if item['arms'][role].get('pcm_float32_sha256'):
                    assert item['arms'][role]['pcm_float32_sha256'] == observed['pcm_float32_sha256']
                item['arms'][role]['pcm_float32_sha256'] = observed['pcm_float32_sha256']
            assert len(item['arms'][role]['pcm_float32_sha256']) == 64
        assert item['arms']['S']['subtype'] == 'PCM_16'
        candidates = {'POST': rendered['output']} if arm == 'POST' else rendered['outputs']
        assert set(candidates) == expected
        for label, pin in candidates.items():
            assert pin['frames'] == 1320960 and pin['scoring_support'] == [0, 1320960]
            assert pin['sample_rate'] == 44100 and pin['channels'] == 2 and pin['subtype'] == 'FLOAT'
            assert len(pin['pcm_float32_sha256']) == 64
            if label in aliases:
                assert pin['pcm_float32_sha256'] == rendered['endpoint_prefix_pcm_sha256'][label]
            else:
                item['arms'][label] = pin
        items.append(item)
    kernels = list(dict.fromkeys([*refs['kernel_sources'], manifest['kernel_ref']]))
    datasets = list(refs.get('dataset_sources', []))
    for ref in kernels+datasets:
        assert len(ref.split('/')) == 2 and ref.split('/')[1].startswith('sc203-')
    request = dict(schema='c3-v33-devfit-v1', split='DEV_FIT', profile=args.profile,
        split_lock_sha256=refs['split_lock_sha256'], candidate_arms=candidate_arms,
        kernel_sources=kernels, dataset_sources=datasets, items=items,
        renderer=dict(kernel_ref=manifest['kernel_ref'], version=manifest['version'], private=True,
            submission_commit=manifest['submission_commit'], source_sha256=manifest['script_sha256'],
            result_sha256=sha(result_path), proof_sha256=sha(proof_path),
            reference_bundle_sha256=sha(args.references), endpoint_aliases=aliases),
        requested_harness_commit=args.harness_commit, gate_eligible=False,
        support=dict(reference_frames=1323000, candidate_frames=1320960, scoring_support=[0,1320960]),
        scope='C3 scoring request only; aliases reuse byte-verified decoded endpoint prefixes')
    # Execute only C3's small metadata validator from the requested immutable pin.
    name = 'src/lanes/c3/eval/manifest_v33.py'
    validator = subprocess.check_output(['git', 'show', args.harness_commit+':'+name])
    namespace = {'__name__': 'pinned_c3_manifest_metadata', '__file__': name}
    exec(compile(validator, name, 'exec'), namespace)
    namespace['validate_request'](request, membership)
    request['c3_manifest_validator_sha256'] = hashlib.sha256(validator).hexdigest()
    args.output.parent.mkdir(exist_ok=True)
    args.output.write_text(json.dumps(request, indent=2, allow_nan=False)+'\n')
    print(json.dumps(dict(path=str(args.output), sha256=sha(args.output),
        n_sources=len({r['source_id'] for r in items}), n_pairs=len(items),
        candidate_arms=candidate_arms, submitted=False)))


if __name__ == '__main__':
    main()
