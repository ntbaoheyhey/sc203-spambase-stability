"""Prepare a smaller CPU verification submission after proven HTTP400 absence."""
import ast
import base64
import copy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import zlib

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(path)]) == path.read_bytes()
    return dict(path=str(path), sha256=sha(path))


def main():
    reenter()
    old = BASE/'full-train-cache-v22'
    destination = BASE.parent/'v22/full-cache-owner-recovery-v1'
    target = BASE/'full-cache-r1-v22'
    assert not destination.exists() and not target.exists()
    absence = pin(BASE.parent/'v22/full-cache-submit-identity-v2/receipt.json')
    assert read(absence['path'])['status'] == 'REJECTED_NO_REMOTE_IDENTITY'
    assert not (old/'submission.json').exists()
    metadata = read(pin(old/'spec.json')['path'])
    old_inputs = read(pin(old/'inputs.json')['path'])
    assert read(pin(old/'submission-result.json')['path'])['http_status'] == 400
    assert sha(metadata['script']) == metadata['script_sha256']
    progress('PRE-STEP v22/full-cache owner-metadata recovery preparation: authority=v22 5c pre-metric recovery and 5e; '
             'duplicate check=original HTTP400 has no identity in complete authenticated owner inventory; '
             'account=lquangnhtt CPU/GPU=0. Replace embedded original result JSON with exact original owner mounts; '
             'preserve all 42 pins, scientific worker, runtime, data, timeout and 39 main contracts. '
             'Seven transport integrity tests precede any real reads. Local drafting only before this line.')
    destination.mkdir(parents=True)
    tree = ast.parse(Path(metadata['script']).read_text())
    encoded, = [node.args[0].value for node in ast.walk(tree) if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute) and node.func.attr == 'b64decode']
    payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
    assert payload['spec'] == old_inputs
    inputs = copy.deepcopy(old_inputs)
    moved = []
    for part in inputs['cache']['partitions']:
        item = part['io_spec']
        moved += [dict(owner_ref=item['owner_refs']['audio'], logical_name='train-audio/result.json', pin=item['cache']['audio_result']),
                  dict(owner_ref=item['owner_refs']['ec'], logical_name='train-ec/result.json', pin=item['ec_result'])]
    assert len(moved) == len({row['pin']['path'] for row in moved}) == 42
    omitted = {row['pin']['path'] for row in moved}
    for row in moved:
        assert pin(row['pin']['path']) == row['pin']
        assert row['owner_ref'] in metadata['kernels']
        assert inputs['source_hashes'][row['pin']['path']] == row['pin']['sha256']
    files = {}
    package = destination/'package'
    for name, source in payload['files'].items():
        if name in omitted:
            continue
        path = package/name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(source)
        files[name] = str(path)
    for name in ('full_cache_owner_metadata_v22.py', 'test_full_cache_owner_metadata_v22.py'):
        source = Path('.qa/v21/scripts')/name
        subprocess.run(['python3', '-m', 'py_compile', str(source)], check=True)
        shutil.copyfile(source, package/name)
        files[name] = str(package/name)
        inputs['source_hashes'][name] = sha(package/name)
    inputs['metadata_transport'] = moved
    modules = [*inputs['test_modules'], 'test_full_cache_owner_metadata_v22']
    env = dict(os.environ, PYTHONPATH=os.pathsep.join(str(p.absolute()) for p in
        (package, package/'tests/v21', package/'tests/v22')))
    result = subprocess.run([str(Path('.qa/v14-device/bin/python').absolute()), '-m', 'unittest', *modules],
        cwd=package, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (destination/'tests.log').write_text(result.stdout.replace(str(Path.home()), '<HOME>'))
    assert result.returncode == 0 and 'Ran 46 tests' in result.stdout, result.stdout[-2500:]
    entry = ('import time\nsession_started=time.monotonic()\n'
             'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\n'
             'sys.path[:0]=["tests/v21","tests/v22"]\n'
             'from full_cache_owner_metadata_v22 import main\nmain(bundle["spec"],session_started)')
    folder = pack(target.name, metadata['account'], files, entry, inputs, timeout=metadata['timeout_s'],
                  kernels=metadata['kernels'], datasets=metadata['datasets'])
    new_metadata = read(folder/'spec.json')
    new_size = Path(new_metadata['script']).stat().st_size
    old_size = Path(metadata['script']).stat().st_size
    assert new_size < old_size and new_size < 1_000_000
    tracker = Path('scripts/v21/state_checkpoint.py')
    source = tracker.read_text()
    before = "'f0-profile-', 'f0-cache-')):"
    assert source.count(before) == 1
    source = source.replace(before, "'f0-profile-', 'f0-cache-', 'full-train-cache-', 'full-cache-')):")
    draft = Path('.qa/v21/scripts/state_full_cache_current_v22.py')
    draft.write_text(source)
    subprocess.run(['python3', '-m', 'py_compile', str(draft)], check=True)
    tracker.write_text(source)
    receipt = dict(utc=utc(), status='PREPARED_ORIGINAL_OWNER_METADATA_RECOVERY', folder=str(folder),
                   absence=absence, old_spec=pin(old/'spec.json'), original_inputs=pin(old/'inputs.json'),
                   old_script_bytes=old_size, new_script_bytes=new_size, moved_metadata=moved,
                   original_tests=inputs['expected_tests'], transport_tests=7, total_tests=46,
                   scientific_worker_unchanged=True, source_owners=42, sources=570, samples=3990,
                   timeout_seconds=metadata['timeout_s'], source_hashes=inputs['source_hashes'],
                   new_jobs=0, metric_calls=0, model_calls=0, gpu_hours=0,
                   diagnosis='HTTP400 before identity. Original absence proven. Exact server cause not retained; large embedded source is a transport hypothesis.',
                   remedy='Smaller source stages identical SHA256-pinned JSON from the same 42 original mounts; no audio or latent copy, encoding, scoring or gate change.')
    (destination/'receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
    shutil.copyfile(__file__, destination/Path(__file__).name)
    blocked = Path('docs/v21/BLOCKED.md')
    with blocked.open('a') as stream:
        stream.write('\n## '+utc()+' — full-cache absence resolved; smaller transport prepared\n\n- Item: original HTTP400 created no notebook; retained all original evidence.\n'
                     '- Evidence: `'+str(destination/'receipt.json')+'`.\n- Attempts: one rejected submission; no recovery submitted yet.\n'
                     '- Next alternative: unique smaller CPU recovery with unchanged 42 mounts and all hashes; 46 tests passed. '
                     'Capture sanitized response body if rejected again.\n- User decision: none within pre-metric recovery authority; no integrity waiver.\n')
    group_source = Path('.qa/v21/group-key-checks/2026-11-11T145142.804814+0000/result.json')
    group = read(group_source)
    assert group['stored_accounts_not_in_group'] == ['vanthinhh']
    group_target = destination/'group-membership-observation.json'
    shutil.copyfile(group_source, group_target)
    sharing = Path('docs/v21/KAGGLE_SHARING.md')
    with sharing.open('a') as stream:
        stream.write('\n## '+group['utc']+' — new credential and membership observation\n\n'
                     '`vanthinhh` is identity-verified and stored outside Git; nine profiles now exist. '
                     'The authenticated group membership listing did not contain vanthinhh. '
                     'Group-owner IAM lookup returned HTTP400, so owner exclusion was not verified in this read. '
                     'No invitation, membership or resource grant was sent. Evidence: `'+str(group_target)+'`. '
                     'This read used the existing credential-coverage helper; its missing pre-step record is an operational logging deviation. '
                     'Private assets, bootstrap and current quota remain unverified for the new account.\n')
    progress('RESULT v22/full-cache smaller transport prepared: '+str(old_size)+' -> '+str(new_size)+
             ' source bytes; 46 tests PASS, 42 original metadata pins retained; evidence='+str(destination/'receipt.json')+
             '. New account group membership read recorded without any permission change.')
    checkpoint('v22 prepare smaller original-owner full-cache recovery',
               'Verify original private mount bindings and submit full-cache-r1-v22 exactly once; '
               'use certified sparse predecessor for the remaining blend frontier; keep F0 training gated on cache/budget/quota.',
               [destination, folder, tracker, blocked, sharing])
    print(json.dumps(dict(folder=str(folder), old_bytes=old_size, new_bytes=new_size, tests=46)), flush=True)


if __name__ == '__main__':
    main()
