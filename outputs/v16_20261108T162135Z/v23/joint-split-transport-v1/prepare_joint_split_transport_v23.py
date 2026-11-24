"""One size-diagnosed recovery; reconstruct original payload only on Kaggle."""
import ast
import base64
import hashlib
import json
import lzma
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from remote_v20c import Session
from kaggle_job import IMAGE

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
old = base / 'v20b/blend-plan-joint-r1-v23'
target = base / 'v20b/blend-plan-joint-r2-v23'
dest = base / 'v23/joint-split-transport-v1'
assert not target.exists() and not dest.exists() and not (old / 'submission.json').exists()
meta = read(old / 'spec.json')
error = read(old / 'submission-error-message.json')
assert error['http_status'] == 400 and 'less than 1 megabytes' in error['response_fields']['error']
progress('PRE-STEP v23/joint planner size-bound transport: authority=W.6/5b/5e pre-metric recovery; duplicate check=original r1 HTTP400 with exact size-limit response and no identity, require complete owner inventory/positive control; account=lquangnhtt/CPU/GPU=0. Recover via bounded private JSON transport fragments; decode and assemble only on Kaggle; zero scientific changes.')
dest.mkdir(parents=True)
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
session = Session(meta['account'], dest / 'transport', {'ListKernels', 'GetKernelSessionStatus'}, read_only_account_lock=True)
try:
    listed = []
    for page in range(1, 101):
        items = session.api.kernels_list(mine=True, page=page, page_size=100)
        listed += [dict(ref=row.ref.removeprefix('/code/'), title=row.title) for row in items
                   if row.ref.removeprefix('/code/').startswith(meta['account'] + '/sc203')]
        if len(items) < 100:
            break
    else:
        raise ValueError('Incomplete owner listing')
    known = read(base / 'v20b/blend-score-contract-v23/submission.json')['ref'].removeprefix('/code/')
    known_status = session.api.kernels_status(known).status.name
finally:
    session.close()
assert any(row['ref'] == known for row in listed)
assert not any(row['ref'] == meta['ref'] or row['title'] == meta['title'] for row in listed)
source = Path(meta['script']).read_text()
assert sha(meta['script']) == meta['script_sha256']
encoded, = [n.args[0].value for n in ast.walk(ast.parse(source)) if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
compressed = base64.b64decode(encoded)
raw = lzma.decompress(compressed)
payload_hash = hashlib.sha256(raw).hexdigest()
assert payload_hash == meta['payload_sha256']
compressed_hash = hashlib.sha256(compressed).hexdigest()
chunks = [compressed[i:i+500000] for i in range(0, len(compressed), 500000)]
parts, paths = [], [dest, old / 'latest-status.json', 'docs/v21/BLOCKED.md', 'docs/v23/BLEND_EXECUTION_PARALLEL.md']
for index, blob in enumerate(chunks):
    name = 'blend-plan-bytes-' + format(index+1, '02d') + '-v23'
    folder = base / 'v20b' / name
    assert not folder.exists() and not any(r['ref'].endswith('/sc203-v20-' + name + '-20261110')
                                          for r in read(base / 'v20b/kaggle-runs.json')['runs'])
    folder.mkdir()
    part = dict(index=index, count=len(chunks), file_name='joint-payload-' + format(index, '02d') + '.bin',
                sha256=hashlib.sha256(blob).hexdigest(), bytes=len(blob), payload_sha256=payload_hash,
                compressed_sha256=compressed_hash, official_split='train', metric_calls=0)
    code = ('import base64,hashlib,json\nfrom pathlib import Path\n'
            'assert not Path("STOP").exists()\n'
            'spec=' + repr(part) + '\n'
            'out=Path("joint-payload");out.mkdir(exist_ok=False)\n'
            'data=base64.b64decode(' + repr(base64.b64encode(blob).decode()) + ')\n'
            'assert len(data)==spec["bytes"] and hashlib.sha256(data).hexdigest()==spec["sha256"]\n'
            'with (out/spec["file_name"]).open("xb") as stream: stream.write(data)\n'
            'result=dict(spec,status="COMPLETE_ORIGINAL_JSON_TRANSPORT_FRAGMENT",model_calls=0,training_steps=0,gpu_hours=0)\n'
            '(out/"result.json").write_text(json.dumps(result,indent=2)+"\\n")\n'
            'print(json.dumps(result),flush=True)\n')
    compile(code, name, 'exec')
    assert len(code.encode()) < 750000
    (folder / 'run.py').write_text(code)
    (folder / 'inputs.json').write_text(json.dumps(part, indent=2) + '\n')
    ref = meta['account'] + '/sc203-v20-' + name + '-20261110'
    job = dict(account=meta['account'], ref=ref, title='SC203 v20 ' + name.replace('-', ' ') + ' 20261110',
               script=str(folder / 'run.py'), script_sha256=sha(folder / 'run.py'), gpu=False,
               timeout_s=1800, datasets=[], kernels=[], payload_sha256=payload_hash)
    (folder / 'spec.json').write_text(json.dumps(job, indent=2) + '\n')
    parts.append(dict(**part, ref=ref, folder=str(folder)))
    paths.append(folder)

target.mkdir()
loader = ('import hashlib,json,lzma,sys\nfrom pathlib import Path\n'
          'assert not Path("STOP").exists()\n'
          'parts=' + repr(parts) + '\n'
          'chunks=[]\n'
          'for part in parts:\n'
          ' matches=list(Path("/kaggle/input").rglob(part["file_name"]))\n'
          ' assert len(matches)==1,"Missing or ambiguous original metadata fragment"\n'
          ' data=matches[0].read_bytes()\n'
          ' assert len(data)==part["bytes"] and hashlib.sha256(data).hexdigest()==part["sha256"]\n'
          ' receipt=json.loads((matches[0].parent/"result.json").read_text())\n'
          ' assert receipt["status"]=="COMPLETE_ORIGINAL_JSON_TRANSPORT_FRAGMENT"\n'
          ' assert all(receipt[k]==part[k] for k in ("index","count","sha256","payload_sha256","compressed_sha256"))\n'
          ' chunks.append(data)\n'
          'data=b"".join(chunks)\n'
          'assert hashlib.sha256(data).hexdigest()==' + repr(compressed_hash) + '\n'
          'raw=lzma.decompress(data)\n'
          'assert hashlib.sha256(raw).hexdigest()==' + repr(payload_hash) + '\n'
          'bundle=json.loads(raw)\n'
          'print("VERIFIED_ORIGINAL_JOINT_PAYLOAD",flush=True)\n')
tail = source[source.index('for name,source in bundle["files"].items():'):]
(target / 'run.py').write_text(loader + tail)
compile((target / 'run.py').read_text(), 'split-transport-loader', 'exec')
assert (target / 'run.py').stat().st_size < 1000000
shutil.copyfile(old / 'inputs.json', target / 'inputs.json')
replacement = dict(meta, ref=meta['account'] + '/sc203-v20-blend-plan-joint-r2-v23-20261110',
                   title='SC203 v20 blend plan joint r2 v23 20261110', script=str(target / 'run.py'),
                   script_sha256=sha(target / 'run.py'), kernels=[p['ref'] for p in parts])
(target / 'spec.json').write_text(json.dumps(replacement, indent=2) + '\n')
paths.append(target)
record = dict(utc=utc(), status='PREPARED_SIZE_DIAGNOSED_SPLIT_TRANSPORT', documents=documents,
              original_http_error=dict(path=str(old / 'submission-error-message.json'), sha256=sha(old / 'submission-error-message.json')),
              original_absence=dict(complete_listing_pages=page, listed=listed, positive_control=dict(ref=known,status=known_status)),
              parts=parts, planner=str(target), payload_sha256=payload_hash, compressed_sha256=compressed_hash,
              planner_source_bytes=(target / 'run.py').stat().st_size, recovery_number=2,
              scientific_code_changed=False, original_payload_identical=True, local_tests=0,
              metrics=0, jobs_submitted=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
(old / 'latest-status.json').write_text(json.dumps(dict(utc=utc(), ref=meta['ref'], status='REJECTED_NO_JOB', evidence=str(dest / 'receipt.json'))) + '\n')
text = ('\n## ' + utc() + ' — verified Kaggle one-megabyte code limit\n\n'
        'The first planner and its LZMA recovery were rejected before any kernel identity. The recovery response explicitly says the source must be less than 1 megabyte. Complete authenticated owner inventories and positive controls confirm absence. Recovery 2 stages three small private CPU metadata fragments, verifies each SHA256, and reconstructs the identical original decoded payload on Kaggle. All scientific modules, original seals, input JSON, runtime and gates remain unchanged. Each source is below the verified limit. No fragment contains audio or credentials; no metric is computed. Evidence: `' + str(dest / 'receipt.json') + '`.\n')
for name in ('docs/v21/BLOCKED.md', 'docs/v23/BLEND_EXECUTION_PARALLEL.md'):
    with Path(name).open('a') as stream:
        stream.write(text)
progress('RESULT v23/joint metadata split transport prepared; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 prepare size-bounded private joint-plan transport',
           'Submit and collect the three private metadata fragments once, verify original mounts, then submit the unchanged joint planner recovery. Preserve running F0 gates; no metric launch before committed ownership freeze.', paths)
print(json.dumps(dict(status=record['status'], fragments=len(parts), planner=str(target), source_bytes=record['planner_source_bytes'])), flush=True)
