"""Extend the original audio transport with strict original-owner mount reuse."""
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import progress, reenter

reenter()
progress('PRE-STEP v22/prepare original train-shard reuse worker: authority=v22 section 2, amendment-2, section 5e; duplicate check=original layout fixes one owner per source/shard and existing no-reuse jobs retained; account=none/GPU=0. Add only pinned original-mount resolution, preserving the certified download/extraction functions and non-replay contracts; verify mount errors with synthetic tests before binding jobs.')
source = Path('.qa/v21/scripts/train_partition_audio_v22.py').read_text()
assert 'def original_mounts(' not in source
helper = '''
def original_mounts(layout, partition, input_root):
    """Resolve only exact original result identities; never replace a missing mount."""
    from sonic_panel.fgd_contracts import sha256_file
    from sonic_panel.fgd_train_shards import within
    owners = {owner['name']: owner for owner in layout['retained_owners']}
    if len(owners) != len(layout['retained_owners']):
        raise ValueError('Duplicate original owner identity')
    needed = sorted({layout['reuse_shards'][name]['owner'] for name in partition['reuse_shards']})
    roots = {}
    for name in needed:
        owner = owners[name]
        candidates = []
        for candidate in Path(input_root).rglob('fgd-audio/result.json'):
            relative = str(candidate.relative_to(input_root))
            checked = within(input_root, relative)
            if checked.is_file() and sha256_file(checked) == owner['result']['sha256']:
                candidates.append(checked)
        if len(candidates) != 1:
            raise ValueError('Missing or ambiguous original train-shard owner: ' + name)
        roots[name] = str(candidates[0].parent.parent)
    return roots

'''
source = source.replace('def main(spec):', helper + 'def main(spec):')
source = source.replace('from sonic_panel.fgd_contracts import pinned_json\n',
                        'from sonic_panel.fgd_contracts import pinned_json, require_codec_branch\n')
source = source.replace('from sonic_panel.fgd_train_shards import gated_partition\n',
                        'from sonic_panel.fgd_train_shards import gated_partition, validate_partition\n')
old = '''        resolved=gated_partition(cache,{})
        if resolved['partition']['reuse_shards']:
            raise ValueError('This first owner cannot replace original shard mounts')
        expected=pinned_json(cache['expected_lfs'])'''
new = '''        require_codec_branch(cache['phase_r_audit'], cache['phase_r_analysis'])
        expected=pinned_json(cache['expected_lfs'])
        layout=pinned_json(cache['layout'])
        partition, _=validate_partition(layout, pinned_json(cache['manifest']), expected, cache['partition'])
        mounts=original_mounts(layout, partition, '/kaggle/input')
        resolved=gated_partition(cache,mounts)'''
assert old in source
source = source.replace(old, new)
assert 'extract_partition(cache,{},paths' in source
source = source.replace('extract_partition(cache,{},paths', 'extract_partition(cache,mounts,paths')
source = source.replace('sources=result[\'sources\'],samples=result[\'samples\'],transfers=transfers,',
                        'sources=result[\'sources\'],samples=result[\'samples\'],transfers=transfers,\n            original_mounts=mounts, reused_shards=resolved[\'reused\'],')
source = source.replace('"""Fetch only new pinned train shards, then use certified extraction contracts."""',
                        '"""Reuse original pinned shards and fetch only uniquely owned new train shards."""')
target = Path('.qa/v21/scripts/train_partition_audio_reuse_v22.py')
with target.open('x') as stream:
    stream.write(source)
subprocess.run(['python3', '-m', 'py_compile', str(target)], check=True)
print(str(target), flush=True)
