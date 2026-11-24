"""Bind only never-submitted reserved renders after the original Kaggle certificate."""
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


documents = reenter()
dest = BASE.parent / 'v23/blend-reserved-render-binding-v1'
assert not dest.exists()
reservation_pin = pin(BASE.parent / 'v23/blend-parallel-render-plan-v2/reservation.json')
reservation = read(reservation_pin['path'])
certificate_pin = pin(BASE / 'blend-parallel-check-v23/collected-summary/blend-parallel-contracts/result.json')
certificate = read(certificate_pin['path'])
assert certificate['status'] == 'PASS_BLEND_PARALLEL_CONTRACTS'
assert certificate['tests'] == 10 and certificate['failures'] == certificate['errors'] == 0
parent = BASE / reservation['retained_owners'][-1]
meta, template = [read(pin(parent / name)['path']) for name in ['spec.json', 'inputs.json']]
assert pin(meta['script'])['sha256'] == meta['script_sha256']
assert certificate['original_source_hashes'] == template['source_hashes']
manifest = read(pin(template['manifest']['path'])['path'])
original = read(pin(template['ownership_plan']['path'])['path'])
assert reservation['original_plan'] == template['ownership_plan']
assert reservation['manifest'] == template['manifest']
assert reservation['retained_owners'] == [j['name'] for j in original['jobs'][:6]]
for job in original['jobs']:
    folder = BASE / job['name']
    if job['name'] in reservation['retained_owners']:
        pin(folder / 'submission.json')
    else:
        assert not folder.exists(), 'Never overlap another serial owner'
registered = {r['ref'].split('/')[-1] for r in read(BASE / 'kaggle-runs.json')['runs']}
for job in reservation['render_jobs']:
    assert not (BASE / job['name']).exists()
    assert 'sc203-v20-' + job['name'] + '-20261110' not in registered
progress('PRE-STEP v23/reserved Pareto render binding: authority=V change 2/W.6/5b/5e; duplicate check=committed six-source prefix, full untouched suffix and absent render identities; account=lquangnhtt/CPU/GPU=0. Original Kaggle ten-contract certificate passes. Package source and metadata only on Mac; all real audio rendering stays on Kaggle, with no metrics or endpoint rendering.')
dest.mkdir(parents=True)
tree = ast.parse(Path(meta['script']).read_text())
encoded, = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
assert payload['spec'] == template
package = dest / 'package'
files = {}
for name, body in payload['files'].items():
    path = package / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
    files[name] = str(path)
for name, digest in certificate['parallel_source_hashes'].items():
    source = BASE.parent / 'v23/blend-parallel-preparation-v1/package' / name
    assert sha(source) == digest
    path = package / name
    path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, path)
    files[name] = str(path)
for item in [reservation_pin, certificate_pin]:
    files[item['path']] = item['path']
entry = ('import time\nsession_started=time.monotonic()\n'
         'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\n'
         'from sonic_panel.blend_parallel_render import main\nmain(bundle["spec"],session_started)')
jobs, paths = [], []
for job in reservation['render_jobs']:
    spec = copy.deepcopy(template)
    spec.update(render_owner=job['name'], render_reservation=reservation_pin,
                parallel_certificate=certificate_pin,
                parallel_source_hashes=certificate['parallel_source_hashes'],
                rows=[r for r in manifest['rows'] if r['id'] in job['sample_ids']],
                purpose='Reserved interior blend rendering only; metric ownership must be frozen separately.')
    assert {r['id'] for r in spec['rows']} == set(job['sample_ids'])
    assert len(spec['rows']) <= 28
    assert all(r['official_split'] == 'train' and r['role'] == 'fgd-dev' for r in spec['rows'])
    for name, digest in {**spec['source_hashes'], **spec['parallel_source_hashes'], **spec['entry_source_hashes']}.items():
        assert sha(files[name]) == digest, name
    # The original metadata certificate is owner-bound. Keep that proven route;
    # recipient access and CPU capacity are checked separately before each launch.
    kernels = [job['source_kernel_ref']]
    folder = pack(job['name'], spec['account'], files, entry, spec,
                  timeout=7200, datasets=meta['datasets'], kernels=kernels)
    assert Path(read(folder / 'spec.json')['script']).stat().st_size < 1_000_000
    jobs.append(dict(account=spec['account'], folder=str(folder), source_refs=kernels,
                     datasets=meta['datasets'], sources=len({r['source_id'] for r in spec['rows']}),
                     samples=len(spec['rows']), maximum_output_bytes=2_000_000_000))
    paths.append(folder)
access = dict(jobs=jobs, private_only=True, metric_calls=0,
              reservation=reservation_pin, certificate=certificate_pin)
(dest / 'access-plan.json').write_text(json.dumps(access, indent=2) + '\n')
receipt = dict(utc=utc(), status='BOUND_RESERVED_UNSCORED_RENDERS', documents=documents,
               reservation=reservation_pin, certificate=certificate_pin, jobs=jobs,
               retained_owners=reservation['retained_owners'], sources=reservation['sources'],
               samples=reservation['samples'], gpu_hours=0, metric_calls=0,
               local_tests=0, local_audio_processing=0, new_jobs=0,
               dispatch='ONLY_AFTER_PRIVATE_INPUT_AND_CURRENT_CPU_CAPACITY_VERIFICATION')
(dest / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
doc = Path('docs/v23/BLEND_EXECUTION_PARALLEL.md')
with doc.open('a') as stream:
    stream.write('\n## ' + receipt['utc'] + ' — Kaggle contracts passed; reserved renders bound\n\n'
        'The original Kaggle certificate passes all ten contracts with zero metric/model calls. '
        'All 17 render bundles cover exactly the 58 reserved sources (406 variants), retain the '
        'six submitted serial sources and original numerical code, and cap each output below 2 GB. '
        'Each launch still requires private recipient access and a free CPU slot. There is no '
        'parallel scoring permission until the complete request/seal ownership plan is frozen. '
        'Evidence: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/reserved render binding: 17 unsubmitted CPU render bundles, no scoring; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 bind certified untouched Pareto renders',
           'Verify private inputs and current CPU capacity, then first-submit reserved render owners only. Preserve original F0 collector and six serial blends. Freeze global request ownership on Kaggle before any parallel scoring.',
           [dest / 'receipt.json', dest / 'access-plan.json', dest / Path(__file__).name, doc, *paths])
print(json.dumps(dict(status=receipt['status'], jobs=len(jobs), access_plan=str(dest / 'access-plan.json'))), flush=True)
