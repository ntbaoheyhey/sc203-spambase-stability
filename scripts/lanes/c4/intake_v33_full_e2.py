"""Intake the prospective shared E2 recipe and private TRAIN64 metadata only."""
import copy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from account_pool_c4 import metadata
from guards import check_local, ROOT
from kaggle_access import authenticate, output_pages
from src.lanes.c4.baselines.dft0_command import derive_dft0
from src.lanes.c4.baselines.v33_dft0_delivery import argv_from_spec, derive_spec, validate_delivery

C2 = 'ea80603f57467c87c047583848e05f122978fdb1'
C3 = '7144d9c52c72faa95f57f89c48a655abb816fd70'
RECIPE = 'outputs/lanes/c2/shared_e2_recipe_v33.json'
RECIPE_SHA = '4c3f190f135c640ccda7d401cf4eb0be0b0c132b9cecb0f3946007dc515ae23c'
DEST = Path('outputs/lanes/c4/inputs/v33/dft0_full_e2_delivery.json')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(commit, name):
    return subprocess.check_output(['git', 'show', commit+':'+name])


def main():
    check_local(ROOT)
    assert not DEST.exists(), 'Keep the prior immutable delivery'
    raw = read(C2, RECIPE); assert sha(raw) == RECIPE_SHA
    official = json.loads(raw)
    remote = subprocess.check_output(['git', 'ls-remote', 'origin', 'refs/heads/lane/c2-method-b'], text=True).split()[0]
    subprocess.run(['git', 'merge-base', '--is-ancestor', C2, remote], check=True)
    base_path = Path('outputs/lanes/c4/inputs/v33/dft0_e2a_smoke_delivery_mirror.json')
    delivery = copy.deepcopy(validate_delivery(json.loads(base_path.read_text())))
    before = delivery['c2_spec']
    assert official['code_commit'] == before['code_commit'] and official['devfit_outcomes_read_before_lock'] == 0
    changed = {key for key in before['recipe'] if before['recipe'][key] != official['recipe'][key]}
    assert changed == {'steps', 'require_sources', 'session_seconds'}
    assert official['recipe']['steps'] == 400 and official['recipe']['require_sources'] == 64
    assert official['recipe']['session_seconds'] == 3420 and official['server_timeout_s'] == 3600
    original = copy.deepcopy(before); original['recipe'] = official['recipe']; original['c3_data'] = official['c3_data']
    c3folder = 'outputs/lanes/c3/jobs/c3-v33-stage64-r1/'
    c3manifest = json.loads(read(C3, c3folder+'manifest.json'))
    stage_raw = read(C3, c3folder+'collected/c3-v33-waveforms/result.json')
    assert sha(stage_raw) == official['manifest_sha256'] == official['c3_data']['result_sha256']
    stage = json.loads(stage_raw); assert stage['status'] == 'COMPLETE' and not stage['failures']
    assert stage['n_complete'] == stage['n_requested'] == len(stage['rows']) == 64
    binding = copy.deepcopy(delivery['stage8_binding'])
    pool_raw = read(binding['pool_commit'], binding['pool_path']); assert sha(pool_raw) == binding['pool_file_sha256']
    pool = json.loads(pool_raw)
    source_ids = [row['source_id'] for row in stage['rows']]
    assert len(set(source_ids)) == 64 and stage['split_lock_sha256'] == binding['split_lock_sha256']
    # POOL_TRAIN's canonical source order is authoritative; no data-dependent selection.
    assert source_ids == pool['source_ids'][:64]
    api = authenticate('hoangan269'); ref = official['c3_data']['kernel_ref']
    pin = metadata(api, 'kernel', ref)
    assert pin['private'] and pin['version'] == c3manifest['version'] == 1
    assert pin['source_sha256'] == c3manifest['script_sha256']
    import requests
    found = []
    for page in output_pages(api, ref):
        for entry in page.files:
            if entry.file_name != 'c3-v33-waveforms/result.json':
                continue
            with requests.get(entry.url, stream=True, timeout=60) as response:
                response.raise_for_status(); payload = bytearray()
                for chunk in response.iter_content(65536):
                    payload.extend(chunk); assert len(payload) < 5000000
                found.append(bytes(payload))
    assert found == [stage_raw], 'Independent private TRAIN64 metadata differs'
    derived = derive_spec(original, 'c4-v33-dft0-e2a-full')
    contract = copy.deepcopy(delivery['training_contract'])
    contract.update(manifest_sha256=official['manifest_sha256'], c2_ack_message='C2-052/C2-054; C4-056 feasibility ACK',
                    iad_argv=argv_from_spec(original), server_timeout_s=3600, setup_allowance_s=180)
    contract['dft0_argv'] = derive_dft0(contract['iad_argv'], output=derived['output_name'])
    binding.update(result_sha256=sha(stage_raw), source_ids=source_ids, require_sources=64,
                   source={key:pin[key] for key in ['ref','version','private','source_sha256']})
    delivery.update(utc=datetime.now(timezone.utc).isoformat(), c2_delivery_commit=C2,
                    c2_remote_head_at_read=remote, c2_official_recipe_path=RECIPE,
                    c2_official_recipe_sha256=RECIPE_SHA, c2_spec=original, dft0_spec=derived,
                    training_contract=contract, stage_binding=binding,
                    full_e2_recipe=official, parent_smoke_delivery_sha256=sha(base_path.read_bytes()),
                    starting_state='FRESH_ORIGINAL_DECODER; no smoke warm start')
    delivery['kernel_sources'] = [r for r in delivery['kernel_sources'] if r != delivery['stage8_binding']['source']['ref']] + [ref]
    delivery['kernel_source_pins'] = [r for r in delivery['kernel_source_pins'] if r['ref'] != delivery['stage8_binding']['source']['ref']] + [pin]
    validate_delivery(delivery)
    stage_dest = DEST.with_name('pool_train64_release.json'); assert not stage_dest.exists()
    stage_dest.write_bytes(stage_raw)
    DEST.write_text(json.dumps(delivery, indent=2, allow_nan=False)+'\n')
    print(json.dumps(dict(path=str(DEST), sha256=sha(DEST.read_bytes()), sources=64,
                         steps=400, reserved_gpu_hours=2, local_audio_reads=0)))


if __name__ == '__main__':
    main()
