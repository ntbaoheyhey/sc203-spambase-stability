"""Use verified idle recipient slots for two never-submitted render partitions."""
import ast
import base64
import copy
import json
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
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    return dict(path=str(path), sha256=sha(path))


docs = reenter()
plan_pin = pin(BASE.parent / 'v23/f0-recipient-render-binding-v1/receipt.json')
plan = read(plan_pin['path'])
dest = BASE.parent / 'v23/f0-remaining-render-balance-v1'
assert not dest.exists()
progress('PRE-STEP v23/F0 remaining render distribution: authority=W.6/5b/5e; duplicate check=two original prepared partitions have no submission, intent, result or registry identity; accounts=tietietie/tnpham1710, preparation only/GPU=0. Reuse verified recipient/private asset/bootstrap receipts. Preserve original preparations and change only execution-account fields.')
dest.mkdir(parents=True)
jobs, paths = [], []
for index, account in [(18, 'tietietie'), (19, 'tnpham1710')]:
    original, = [row for row in plan['jobs'] if row['arm'] == 'DFT' and row['index'] == index]
    old = Path(original['folder'])
    meta = read(pin(old / 'spec.json')['path'])
    for name in ['submission.json', 'submission-intent.json', 'submission-result.json']:
        assert not (old / name).exists(), 'Preserve any original dispatch'
    assert not any(row['ref'] == meta['ref'] for row in read(BASE / 'kaggle-runs.json')['runs'])
    assert pin(meta['script'])['sha256'] == meta['script_sha256']
    source = Path(meta['script']).read_text()
    encoded, = [node.args[0].value for node in ast.walk(ast.parse(source)) if isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute) and node.func.attr == 'b64decode']
    payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
    assert payload['spec'] == read(pin(old / 'inputs.json')['path'])
    donor = next(row for row in plan['jobs'] if row['account'] == account and 'recipient' in row)
    probe_pin, bootstrap_pin = donor['recipient'], donor['bootstrap']
    assert pin(probe_pin['path']) == probe_pin and pin(bootstrap_pin['path']) == bootstrap_pin
    probe, bootstrap = read(probe_pin['path']), read(bootstrap_pin['path'])
    assert probe['status'] == 'PRIVATE_DEPENDENCY_METADATA_READ' and probe['account'] == account
    assert set(meta['datasets']) <= {row['ref'] for row in probe['datasets'] if row['status'].startswith('PRIVATE_')}
    assert set(meta['kernels']) <= {row['ref'] for row in probe['kernels'] if row['status'].startswith('PRIVATE_')}
    assert bootstrap['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP' and bootstrap['target_account'] == account
    for key in ['archive_sha256', 'expected_sha256']:
        assert bootstrap[key] == payload['spec']['offline_bootstrap'][key]
    files = {}
    for relative, body in payload['files'].items():
        path = dest / 'package' / str(index) / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body)
        files[relative] = str(path)
    spec = copy.deepcopy(payload['spec'])
    spec['account'] = spec['offline_bootstrap']['account'] = account
    reverted = copy.deepcopy(spec)
    reverted['account'] = payload['spec']['account']
    reverted['offline_bootstrap']['account'] = payload['spec']['offline_bootstrap']['account']
    assert reverted == payload['spec']
    entry = source.split('sys.path.insert(0,str(Path.cwd()))\n', 1)[1].rstrip('\n')
    folder = pack('dft-f0-render-' + str(index) + '-balance-v23', account, files, entry, spec,
                  timeout=meta['timeout_s'], datasets=meta['datasets'], kernels=meta['kernels'])
    row = dict(folder=str(folder), account=account, arm='DFT', index=index,
               original_spec=pin(old / 'spec.json'), bootstrap=bootstrap_pin, recipient=probe_pin,
               samples=len(spec['rows']), source_hashes_unchanged=True,
               changed_fields=['account', 'offline_bootstrap.account'])
    marker = old / 'superseded-unsubmitted.json'
    with marker.open('x') as stream:
        json.dump(dict(utc=utc(), status='PRESERVE_UNUSED_PREPARATION_DO_NOT_SUBMIT',
                       replacement=str(folder), evidence=str(dest / 'receipt.json')), stream, indent=2)
        stream.write('\n')
    jobs.append(row)
    paths += [folder, marker]
record = dict(utc=utc(), status='PREPARED_REMAINING_UNIQUE_RENDER_DISTRIBUTION', documents=docs,
              original_distribution=plan_pin, jobs=jobs, submissions=0, metrics=0, gpu_hours=0,
              remaining_existing=['dft-f0-render-17-r1-v23', 'fgd-f0-render-19-dist-v23'],
              warning='Do not submit superseded DFT partition 18/19 dist preparations; never interrupt any active owner.')
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
doc = Path('docs/v23/RECONCILE_v23.md')
with doc.open('a') as stream:
    stream.write('\n## ' + utc() + ' — remaining render ownership\n\n'
        'The unsubmitted DFT partitions 18/19 are routed to already verified tietietie/tnpham1710 recipients. Their former dist preparations remain preserved and must never be submitted. All scientific fields and source bytes remain unchanged; the original rejected-no-job partition 17 has a distinct prepared recovery. Both trained arms remain matched at 77 CPU steps. Full-dev quality and F1/F2 remain pending.\n\nEvidence: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/F0 last two unsubmitted DFT partitions redistributed without scientific changes; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 distribute remaining unique F0 render partitions',
           'Submit only dft-f0-render-17-r1-v23, fgd-f0-render-19-dist-v23 and the two balance-v23 owners once after fresh capacity checks; complete first FGD scorer access and original Pareto collection. Never submit superseded preparations.',
           [dest / 'receipt.json', dest / Path(__file__).name, doc, *paths])
print(json.dumps(dict(status=record['status'], jobs=[row['folder'] for row in jobs])), flush=True)
