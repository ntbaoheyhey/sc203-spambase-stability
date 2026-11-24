"""Versioned config compatibility repair; preserve audio and original configs."""
from common import *
import shutil
import yaml

ctx = launch('listening-config-repair','scripts/v15/listening_config_repair.py',device='local-packaging')
guard = mutex('listening-preparation')
root = OUT/'local-only/listening-kit/public/configs'
dest = OUT/'listening/package/config-repair'
dest.mkdir()
entries = []
for old in sorted(root.glob('sc203_*.yaml')):
    assert '_compat' not in old.stem
    original = old.read_text()
    fixed = original.replace('- - random','-\n  - random')
    assert fixed != original and yaml.safe_load(fixed) == yaml.safe_load(original)
    new = old.with_name(old.stem+'_compat.yaml')
    with new.open('x') as f:f.write(fixed)
    committed = dest/new.name
    shutil.copyfile(new,committed)
    entries.append({'original':artifact(old),'repaired':artifact(new),'tracked_copy':artifact(committed)})
put(dest/'result.json',{'utc':now(),'status':'repaired_pending_browser_qa',
    'reason':'Bundled YAML.js parses PyYAML compact nested list as string; explicit newline preserves semantics',
    'configs':entries,'audio_changed':False,'selection_changed':False,
    'initial_browser_error':'Type not specified','initial_browser_url':'http://127.0.0.1:8765/?config=sc203_training_vi.yaml'})
record(ctx,'v15_listening_config_repair',[dest/'result.json',*dest.glob('*.yaml')])
print('Six equivalent compatibility configs created; originals preserved')
