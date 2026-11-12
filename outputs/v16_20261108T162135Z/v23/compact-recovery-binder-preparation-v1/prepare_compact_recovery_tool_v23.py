"""Prepare a guarded binder using the verified compact frozen plan."""
from pathlib import Path
import shutil
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, reenter

reenter()
dest=Path('outputs/v16_20261108T162135Z/v23/compact-recovery-binder-preparation-v1')
assert not dest.exists()
progress('PRE-STEP v23/compact recovery binder: authority=W.6/5e/fix-1; duplicate check=original failed owners preserved, no recovery identity or metric request; account=none/GPU=0. Prepare an exact-path compact-plan transport adapter. Execution requires original ERROR before metrics and both original passing mount and compact-copy certificates. All numerical files and request ownership are preserved.')
source=Path('.qa/v21/scripts/prepare_scoped_pareto_direct_v23.py').read_text()
source=source.replace("+ '-r1-v23'", "+ '-scope-r1-v23'")
source=source.replace("'v23/scoped-pareto-recoveries'", "'v23/scoped-compact-pareto-recoveries'")
marker="original = read(original_input['path'])"
addition="""
compact = BASE / 'blend-plan-compact-v23'
compact_result = pin(compact / 'collected-summary/compact-plan-result.json')
compact_collection = read(pin(compact / 'summary-collection.json')['path'])
compact_certificate = read(compact_result['path'])
compact_inputs = read(pin(compact / 'inputs.json')['path'])
compact_identity = read(pin(compact / 'submission.json')['path'])
assert compact_collection['status'] == 'COMPLETE'
assert compact_certificate['status'] == 'VERIFIED_BYTE_IDENTICAL_COMPACT_PLAN'
assert compact_certificate['files'] == compact_inputs['pins']
assert compact_certificate['source_hashes'] == compact_inputs['source_hashes']
assert compact_certificate['original_request_ownership_unchanged'] is True
compact_ref = compact_identity['ref'].removeprefix('/code/')
joint_ref = compact_inputs['original_ref']
assert joint_ref in meta['kernels'] and compact_identity['version'] == 1
for field in original['mounted_joint_fields']:
    binding = original[field]
    member = compact / 'collected-summary/joint-request-plan' / Path(binding['path']).name
    assert pin(member)['sha256'] == binding['sha256']
"""
assert source.count(marker)==1
source=source.replace(marker,marker+addition)
marker="spec = copy.deepcopy(original)"
assert source.count(marker)==1
source=source.replace(marker,marker+"\nspec['compact_plan_transport'] = dict(owner_ref=compact_ref, original_ref=joint_ref, certificate=compact_result)\nfiles[compact_result['path']] = compact_result['path']")
marker="entry = entry.replace(old_call, new_call)"
addition='''
old_lookup = """        matches=[p for p in Path('/kaggle/input').rglob('joint-request-plan/'+leaf)
                 if hashlib.sha256(p.read_bytes()).hexdigest()==binding['sha256']]"""
new_lookup = """        compact=spec['compact_plan_transport']
        proof=compact['certificate']
        assert hashlib.sha256(Path(proof['path']).read_bytes()).hexdigest()==proof['sha256']
        assert json.loads(Path(proof['path']).read_text())['status']=='VERIFIED_BYTE_IDENTICAL_COMPACT_PLAN'
        exact=Path('/kaggle/input/notebooks')/compact['owner_ref']/'joint-request-plan'/leaf
        assert exact.is_file() and not exact.is_symlink()
        assert hashlib.sha256(exact.read_bytes()).hexdigest()==binding['sha256']
        matches=[exact]"""
assert entry.count(old_lookup)==1
entry=entry.replace(old_lookup,new_lookup)
'''
assert source.count(marker)==1
source=source.replace(marker,marker+addition)
source=source.replace("datasets=meta['datasets'], kernels=meta['kernels'])", "datasets=meta['datasets'], kernels=[compact_ref if ref == joint_ref else ref for ref in meta['kernels']])")
source=source.replace("mount_probe=probe_result,", "mount_probe=probe_result, compact_plan=compact_result,")
target=Path('.qa/v21/scripts/prepare_scoped_compact_pareto_v23.py')
assert not target.exists()
target.write_text(source)
dest.mkdir()
for path in (target,Path(__file__)):
    shutil.copyfile(path,dest/path.name)
progress('RESULT v23/compact recovery binder prepared, no remote execution; evidence='+str(dest))
checkpoint('v23 prepare scoped compact recovery binding',
           'Collect original mount and compact certificates; then bind one original pre-metric failed scorer, verify private access, and submit only after the original identities and frozen keys are checked.', [dest])
