"""Bind the first frozen whole-source owner after original transport passes."""
import ast
import base64
import copy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zlib

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'src']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import pack, BASE
from sonic_panel.blend_frontier import CONTRACT
from sonic_panel.blend_frontier_execution import verify_inputs, verify_execution

ROOT = BASE.parent/'v22'
DEST = ROOT/'blend-first-binding-v1'


def pin(path):
    return dict(path=str(path), sha256=sha(path))


def committed(path):
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(path)]) == Path(path).read_bytes()


def payload(folder):
    spec = read(folder/'spec.json')
    assert sha(spec['script']) == spec['script_sha256']
    committed(folder/'spec.json')
    tree = ast.parse(Path(spec['script']).read_text())
    encoded, = [n.args[0].value for n in ast.walk(tree)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
    value = json.loads(zlib.decompress(base64.b64decode(encoded)))
    assert value['spec'] == read(folder/'inputs.json')
    return value


def main():
    reenter()
    assert not DEST.exists(), 'Preserve existing binding'
    plan_path = ROOT/'blend-ownership-v1/ownership.json'
    envelope_path = ROOT/'blend-ownership-v1/prospective-envelope.json'
    inventory_path = ROOT/'blend-original-metadata-cache-v1/members.json'
    transport_path = ROOT/'blend-metadata-transport-v1/manifest.json'
    verifier = BASE/'bootstrap-expanded-metadata-v22'
    certification = verifier/'collected-summary/expanded-metadata-bootstrap/result.json'
    collection = verifier/'summary-collection.json'
    runtime = BASE/'bootstrap-blend-signed-v22/collected/blend-execution-bootstrap/result.json'
    for path in (plan_path, envelope_path, inventory_path, transport_path, collection, certification, runtime):
        committed(path)
    assert all(sha(p['path']) == p['sha256'] for p in read(collection)['files'])
    proof = read(certification)
    assert proof['status'] == 'PASS_PINNED_EXPANDED_ORIGINAL_METADATA'
    assert proof['account'] == 'lquangnhtt' and proof['first']['files'] == 33096
    assert proof['wall_seconds'] < 1800, 'Diagnose setup feasibility before binding'
    plan, envelope, inventory, transport = map(read, (plan_path, envelope_path, inventory_path, transport_path))
    job = plan['jobs'][0]
    assert job['preferred_account'] == proof['account']
    assert not (BASE/job['name']).exists()
    original = BASE/job['source_baseline_owner']
    baseline = payload(original)
    signed = payload(BASE/'bootstrap-blend-signed-v22')
    assert read(runtime)['status'] == 'PASS_SYNTHETIC_BLEND_EXECUTION_CONTRACTS'
    assert read(runtime)['source_hashes'] == signed['spec']['source_hashes']
    progress('PRE-STEP v22/bind first fixed blend owner: authority=v22 V change 2 and section 5e; duplicate check=committed complete ownership, original endpoint seals, no blend bundle/submission, first owner has no predecessor; account='+proof['account']+', CPU/GPU=0. Bind original private waveform/metadata mounts, certified source bytes, and conservative session envelope. No scoring or remote launch in this step.')
    DEST.mkdir(parents=True, exist_ok=False)
    # Preserve exact metric sources from the successful original baseline;
    # overlay only the independently certified prospective blend modules.
    sources = copy.deepcopy(baseline['files'])
    for name, source in signed['files'].items():
        if name in baseline['spec']['metric_sources']:
            assert source == sources[name], 'Scientific source mismatch'
        sources[name] = source
    for name in ('stage_original_metadata_v22.py', 'stage_expanded_metadata_v22.py', 'blend_owner_entry_v22.py'):
        sources[name] = (Path('.qa/v21/scripts')/name).read_text()
    files = {}
    for name, source in sources.items():
        target = DEST/'package'/name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(source)
        files[name] = str(target)
    for name, wanted in signed['spec']['source_hashes'].items():
        assert sha(files[name]) == wanted
    for name, source in baseline['files'].items():
        if name in baseline['spec']['metric_sources']:
            assert sha(files[name]) == hashlib.sha256(source.encode()).hexdigest()
    feasibility = dict(envelope, status='PASS_CPU_BLEND_SCORING',
        measured_blend_runtime=False, metadata_certification=pin(certification),
        observed_metadata_stage_seconds=proof['wall_seconds'],
        justification='Conservative original-workload bound plus certified metadata setup; first source remains original final-support owner.')
    feasibility_path = DEST/'execution-feasibility.json'
    feasibility_path.write_text(json.dumps(feasibility, indent=2)+'\n')
    bindings = [owner['binding'] for owner in inventory['original_owners']]
    manifest = read(inventory['manifest']['path'])
    spec = copy.deepcopy(baseline['spec'])
    spec.update(account=proof['account'], contract=CONTRACT, manifest=inventory['manifest'],
        rows=[row for row in manifest['rows'] if row['id'] in job['sample_ids']],
        ownership_plan=pin(plan_path), owner_name=job['name'],
        baseline_owners=bindings, prior_blend_owners=[], alpha_indices=list(range(1,10)),
        selection=False, fresh_test=False, gpu=False,
        source_hashes=signed['spec']['source_hashes'], runtime_bootstrap=pin(runtime),
        execution_feasibility=pin(feasibility_path), metadata_certification=pin(certification),
        metadata_dataset=transport['dataset'], members_pin=dict(sha256=proof['members_sha256']),
        entry_source_hashes={name:sha(files[name]) for name in ('stage_original_metadata_v22.py',
            'stage_expanded_metadata_v22.py', 'blend_owner_entry_v22.py')})
    spec['offline_bootstrap']['account'] = proof['account']
    for path in (plan_path, feasibility_path, certification, runtime):
        files[str(path)] = str(path)
    # Verify using local original metadata only, never load or blend audio.
    checked = verify_inputs(spec)
    assert len(checked['samples']) == 7
    # verify_execution needs the package's runtime-relative source paths.
    for path, wanted in spec['source_hashes'].items():
        assert sha(files[path]) == wanted
    assert feasibility['setup_seconds_bound'] + 7*feasibility['sample_seconds_bound'] + feasibility['finalization_seconds_bound'] <= feasibility['session_limit_seconds']
    subprocess.run(['python3','-m','py_compile',*[p for n,p in files.items() if n.endswith('.py')]], check=True)
    previous = read(original/'spec.json')
    visqol = BASE/'visqol-setup-2-localefix'
    refs = [job['source_kernel_ref'], read(visqol/'submission.json')['ref'].removeprefix('/code/')]
    entry = ('import time\nsession_started = time.monotonic()\n'
        'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\n'
        'from blend_owner_entry_v22 import main\nmain(bundle["spec"], session_started)')
    folder = pack(job['name'], proof['account'], files, entry, spec,
        timeout=feasibility['session_limit_seconds'], datasets=list(dict.fromkeys(previous['datasets']+[transport['dataset']])), kernels=refs)
    receipt = dict(utc=utc(), status='BOUND_FIRST_BLEND_REQUIRES_PRIVATE_INPUT_VERIFICATION',
        folder=str(folder), plan=pin(plan_path), certification=pin(certification),
        original_endpoint_owner=job['source_baseline_owner'], sources=1, samples=7,
        new_interior_waveforms=63, endpoint_metric_calls=0, new_jobs=0, gpu_hours=0,
        specification=pin(folder/'spec.json'), runtime=pin(runtime), feasibility=pin(feasibility_path))
    (DEST/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    shutil.copyfile(__file__, DEST/Path(__file__).name)
    progress('RESULT v22/first blend owner bound to original verified metadata and sealed endpoints; evidence='+str(DEST/'receipt.json')+'; private input verification still required before submission.')
    checkpoint('v22 bind first original train-dev blend owner',
        'Verify explicit owner-local private inputs, then submit the first blend owner once; continue original Phase R collection without repeating metrics.', [DEST, folder])
    print(json.dumps(receipt), flush=True)


if __name__ == '__main__':
    main()
