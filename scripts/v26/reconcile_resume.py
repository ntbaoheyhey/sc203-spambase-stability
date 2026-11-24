"""One-time v26 resume: preserve STOP, poll exact refs, collect terminal evidence."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
sys.path[:0] = ['scripts/v25', 'scripts/v24']
from dispatch_io import read_status, read_json, write_json

root = Path('/Users/bao/Documents/ChatGPT/sc203/.worktrees/research-v5-panel')
assert Path.cwd() == root
assert subprocess.check_output(['git','branch','--show-current'],text=True).strip() == 'research-v5-panel'
assert shutil.disk_usage(root).free >= 50_000_000_000
for item in read_json('.qa/legacy_uncommitted_20261115T161236Z/SHA256.json'):
    raw = Path(item['path']).read_bytes()
    assert len(raw) == item['bytes'] and hashlib.sha256(raw).hexdigest() == item['sha256']
for required in ['REQUEST_v26.md','LEARNING_NOTES.md','STATE.md','AG_REQUESTS.md']:
    assert (Path('docs/v26')/required).is_file()
processes = subprocess.check_output(['ps','-axo','pid,command'],text=True).splitlines()
assert not any('scripts/v25/dispatch_mentor_cpu.py --watch' in r and ('Python' in r or 'python' in r) for r in processes)
now = datetime.now(timezone.utc)
stamp = now.strftime('%Y%m%dT%H%M%SZ')
receipt_path = Path('outputs/v26/provenance')/f'resume_v26_{stamp}.json'
stop_paths = [root/'STOP',root.parents[1]/'STOP']
stops = [dict(path=str(p),text=p.read_text(),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in stop_paths if p.exists()]
record = dict(utc=now.isoformat(),ordered_by='user',order='Pasted CODEX PROMPT v26 explicitly resumes the paused run',head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),request_sha256=hashlib.sha256(Path('docs/v26/REQUEST_v26.md').read_bytes()).hexdigest(),preserved_stops=stops,legacy_hashes_verified=5,disk_free_bytes=shutil.disk_usage(root).free,local_scientific_compute=0,submissions=0,polls=[],collected=[])
write_json(receipt_path,record)
for p in stop_paths:
    if p.exists():
        assert any(s['path']==str(p) and s['sha256']==hashlib.sha256(p.read_bytes()).hexdigest() for s in stops)
        p.unlink()
record['stop_removed_utc']=datetime.now(timezone.utc).isoformat()
write_json(receipt_path,record)
with Path('docs/v25/DISK_AUDIT.md').open('a') as f:
    f.write(f"\n- {now.isoformat()} — v26: SC203 97 GiB (du); free {record['disk_free_bytes']} bytes; 5 legacy SHA đúng; không xóa/tải audio/model; receipt {receipt_path}.\n")
refs=[]
for line in Path('docs/v25/HANDOFF_v25l_20261117T0305Z.md').read_text().splitlines():
    if line.startswith('| ') and '/sc203-v25-' in line and '| RUNNING |' in line:
        cells=[s.strip() for s in line.split('|')]
        refs.append((cells[1],cells[2]))
assert len(refs)==10
for job,ref in refs:
    p=Path('outputs/v25/jobs')/job/'manifest.json';m=read_json(p)
    assert m['kernel_ref']==ref
    status=read_status(m['account'],ref)
    r=dict(job=job,kernel_ref=ref,status=status,utc=datetime.now(timezone.utc).isoformat(),read_only=True)
    record['polls'].append(r);write_json(receipt_path,record)
    print(json.dumps(r),flush=True)
# All exact-ref reads finish before any collection/mutation of job manifests.
for row in record['polls']:
    folder=Path('outputs/v25/jobs')/row['job'];p=folder/'manifest.json';m=read_json(p)
    m.update(status=row['status'],last_checked_utc=row['utc']);write_json(p,m)
    if row['status'] not in {'COMPLETE','ERROR','CANCELLED','CANCEL_ACKNOWLEDGED'} or m.get('end_utc'):
        continue
    subprocess.run([sys.executable,'scripts/v25/job.py','collect',str(folder)],check=True)
    m=read_json(p)
    for out in m['outputs']:
        data=Path(out['path']).read_bytes()
        assert len(data)==out['bytes'] and hashlib.sha256(data).hexdigest()==out['sha256']
    if m['status']=='COMPLETE' and any(Path(o['path']).name=='RUN_REGISTRY.csv' for o in m['outputs']):
        subprocess.run([sys.executable,'-m','src.v25.toolkit.registry',str(p)],check=True)
    record['collected'].append(dict(job=row['job'],status=m['status'],hashes_verified=len(m['outputs'])))
    write_json(receipt_path,record)
record['completed_utc']=datetime.now(timezone.utc).isoformat()
write_json(receipt_path,record)
with Path('docs/v25/RECONCILE.md').open('a') as f:
    f.write(f"\n- {record['completed_utc']} — v26 resume theo yêu cầu mới: receipt trước gỡ STOP, 5 legacy SHA đúng; poll 10 exact refs, thu {len(record['collected'])} terminal/hash/registry; không resubmit. Ưu tiên mới inference-pipeline audit; receipt {receipt_path}.\n")
print(json.dumps(dict(receipt=str(receipt_path),collected=record['collected'],submissions=0)),flush=True)
