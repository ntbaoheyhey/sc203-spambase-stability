import hashlib,json,shutil,time
from pathlib import Path

def main(spec):
    started=time.monotonic()
    assert not Path('STOP').exists()
    source=Path('/kaggle/input/notebooks')/spec['original_ref']/'joint-request-plan'
    out=Path('joint-request-plan');out.mkdir(exist_ok=False)
    records=[]
    for item in spec['pins']:
        p=source/item['name']
        assert p.is_file() and not p.is_symlink()
        assert p.stat().st_size==item['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256']
        target=out/item['name'];shutil.copyfile(p,target)
        assert target.stat().st_size==item['bytes'] and hashlib.sha256(target.read_bytes()).hexdigest()==item['sha256']
        records.append(item)
        print(json.dumps(dict(phase='COPIED_ORIGINAL_FROZEN_JSON',**item)),flush=True)
    report=dict(status='VERIFIED_BYTE_IDENTICAL_COMPACT_PLAN',original_ref=spec['original_ref'],original_version=spec['original_version'],
        files=records,source_hashes=spec['source_hashes'],metric_calls=0,statistical_calls=0,model_calls=0,audio_calls=0,gpu_hours=0,
        original_request_ownership_unchanged=True,wall_seconds=time.monotonic()-started)
    Path('compact-plan-result.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report),flush=True)
