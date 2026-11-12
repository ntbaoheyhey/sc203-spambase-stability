"""Record an API pagination rejection; use the already-working transport."""
import json
from pathlib import Path
import shutil
import sys
sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z/v23')
failures = [base / 'selected-collections' / stamp / 'receipt.json' for stamp in ('2026-11-12T043156.409160+0000', '2026-11-12T043157.768402+0000')]
for path in failures:
    result = read(path)
    assert result['status'] == 'PARKED_SELECTED_OBSERVER' and result['http_status'] == 400
    assert result['remote_status'] == 'COMPLETE' and not result['files']
dest = base / 'pagination-rejection-v1'
dest.mkdir(exist_ok=False)
progress('PRE-STEP v23/metadata pagination remedy: authority=fix-1/W.6; duplicate check=two explicit page_size=1000 listing rejections, no downloaded report or score submit; accounts=tietietie/tnpham1710 read-only/GPU=0. Park the larger-page transport. Reuse original working default-pagination collector; preserve both failed requests and every COMPLETE remote owner.')
record = dict(utc=utc(), status='LARGE_PAGE_TRANSPORT_PARKED_USE_ORIGINAL_DEFAULT', documents=documents, failures=[dict(path=str(p), sha256=sha(p)) for p in failures], exact_server_limit='unknown; no further size probes', remedy='Unchanged original default-pagination collector already succeeded on other completed F0 owners', new_jobs=0, repeated_metrics=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
for name in ('close_pagination_rejection_v23.py', 'advance_remaining_render_account_v23.py', 'resume_blend_numpy_env_v23.py'):
    shutil.copyfile(Path('.qa/v21/scripts') / name, dest / name)
blocked = Path('docs/v21/BLOCKED.md')
with blocked.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — larger metadata pages parked\n\n- Item: page_size=1000 returned HTTP400 on two read-only output listings. No report bytes or remote compute were repeated.\n- Evidence: `' + str(dest / 'receipt.json') + '`.\n- Next alternative: retain the proven original default pagination and collect only missing JSON; no further page-size probes.\n- User decision: none for this transport remedy.\n')
checkpoint('v23 preserve rejected pagination and use original transport', 'Continue active original F0 collectors. Collect outstanding renders using the proven default and first-submit only absent score owners; preserve the active Pareto source-05 collector.', [dest, blocked])
print(json.dumps(record), flush=True)
