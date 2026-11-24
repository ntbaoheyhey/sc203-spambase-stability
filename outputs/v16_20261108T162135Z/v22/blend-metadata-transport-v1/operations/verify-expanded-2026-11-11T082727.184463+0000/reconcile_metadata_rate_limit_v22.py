"""Preserve the failed paginated observer without sending another request."""
import json
from pathlib import Path
import shutil
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import reenter, progress, checkpoint, read, sha, utc

reenter()
root = Path('outputs/v16_20261108T162135Z/v22/blend-metadata-transport-v1')
dest = root/'operations/verify-expanded-2026-11-11T082727.184463+0000'
assert dest.is_dir() and not (dest/'result.json').exists()
transport = sorted((dest/'transport').glob('http-*.json'), key=lambda p: int(p.stem.split('-')[1]))
assert read(transport[-1])['http_status'] == 429
progress('PRE-STEP v22/reconcile metadata observer 429: authority=fix-1/5e; duplicate check=original observer exited, retained HTTP receipts, no retry or job; account=none/GPU=0. The remote guard inherits BaseException, so original observer exited before writing its summary; preserve that failure and park pagination.')
record = dict(utc=utc(), status='PARKED_PAGINATED_LISTING_HTTP_429', dataset=read(root/'manifest.json')['dataset'],
    observed_http_calls=len(transport), terminal_http=read(transport[-1]),
    transport_pins=[dict(path=str(p), sha256=sha(p)) for p in transport],
    completeness_verified=False, byte_verification=False, automatic_retries=0,
    new_jobs=0, metric_calls=0, gpu_hours=0,
    diagnosis='Owner/slug/1 local SDK path corrected without remote file-list retry. Pagination then reached HTTP 429; guard exited immediately. No subsequent request sent; in-memory page details were not persisted.',
    next='Keep API enumeration parked. After cooldown, use one owner-local CPU verifier of every pinned expanded file; no scientific metric before hash verification.')
(dest/'result.json').write_text(json.dumps(record, indent=2)+'\n')
for name in ('reconcile_metadata_rate_limit_v22.py', 'verify_expanded_metadata_v22.py'):
    shutil.copyfile(Path('.qa/v21/scripts')/name, dest/name)
with Path('docs/v21/BLOCKED.md').open('a') as stream:
    stream.write('\n## '+record['utc']+' — expanded metadata pagination rate limit\n\n- Item: original dataset private owner/version verified, complete API inventory unavailable after HTTP 429.\n- Evidence: `'+str(dest/'result.json')+'`; final HTTP receipt retained.\n- Attempts: original metadata readback, diagnosed expanded listing, one interrupted pagination; zero automatic retries and no scientific calls.\n- Next alternative: preserve pagination as incomplete; after cooldown run a single owner-local CPU mounted-byte verifier against every committed member hash. Do not repeat the upload or weaken integrity checks.\n- User decision: none for this allowed transport-only alternative.\n')
progress('RESULT v22/metadata 429 preserved and pagination parked; evidence='+str(dest/'result.json'))
checkpoint('v22 preserve rate-limited metadata observer',
    'Prepare original private expanded-mount verifier, wait for owner cooldown, then submit once. Continue independent Phase R monitoring; no training gate is open.',
    [dest, 'docs/v21/BLOCKED.md'])
print(json.dumps(dict(status=record['status'], requests=len(transport))), flush=True)
