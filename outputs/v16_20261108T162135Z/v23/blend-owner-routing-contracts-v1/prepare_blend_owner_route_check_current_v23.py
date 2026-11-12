"""Certify the inherited private-owner routing fix on Kaggle, without audio."""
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

documents = reenter()
dest = BASE.parent / 'v23/blend-owner-routing-contracts-v1'
name = 'blend-plan-routing-check-v23'
assert not dest.exists() and not (BASE / name).exists()
original = BASE / 'blend-parallel-check-v23'
meta = read(original / 'spec.json')
for p in [original / 'spec.json', original / 'inputs.json', Path(meta['script'])]:
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(p)]) == p.read_bytes()
progress('PRE-STEP v23/Pareto private-owner routing contracts: authority=W.6/V change 2/5b/5e; duplicate check=unsubmitted reserved suffix, original 403 readback and absent new contract identity; account=lquangnhtt/CPU/GPU=0. Certify inherited metadata-certificate routing change only; preserve every original reservation and numerical source. Tests execute on Kaggle only.')
dest.mkdir(parents=True)
tree = ast.parse(Path(meta['script']).read_text())
encoded, = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
bound = copy.deepcopy(payload['spec'])
assert bound == read(original / 'inputs.json')
package = dest / 'package'
files = {}
for key, body in payload['files'].items():
    path = package / key
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
    files[key] = str(path)
for target, source in [('sonic_panel/blend_parallel_render.py', 'src/sonic_panel/blend_parallel_render.py'),
                       ('test_blend_parallel_render.py', 'tests/v23/test_blend_parallel_render.py')]:
    shutil.copyfile(source, files[target])
    bound['parallel_source_hashes'][target] = sha(source)
worker = Path(files['parallel_contracts.py'])
body = worker.read_text()
assert body.count('result.testsRun==10') == 1
worker.write_text(body.replace('result.testsRun==10', 'result.testsRun==13'))
for key, digest in bound['source_hashes'].items():
    assert sha(files[key]) == digest, key
entry = ('from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\n'
         'from parallel_contracts import main\nmain(bundle["spec"])')
folder = pack(name, bound['account'], files, entry, bound, timeout=1800, datasets=meta['datasets'])
record = dict(utc=utc(), status='PREPARED_PRIVATE_OWNER_ROUTING_CONTRACTS', documents=documents,
              original_contract=dict(path=str(original / 'spec.json'), sha256=sha(original / 'spec.json')),
              folder=str(folder), parallel_source_hashes=bound['parallel_source_hashes'],
              original_source_hashes=bound['source_hashes'], expected_tests=13,
              local_tests=0, metric_calls=0, audio_processing=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
doc = Path('docs/v23/BLEND_EXECUTION_PARALLEL.md')
with doc.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — private source-owner route preparation\n\n'
                 'The ninth reserved render cannot read its private original source under lquangnhtt (403). '
                 'Preserve that unsubmitted bundle and every running render. The inherited routing fix '
                 'separates the execution account from the original metadata certificate account, while '
                 'keeping the dataset, version, hash and certificate status checks. Thirteen contracts '
                 'must pass on Kaggle before creating distinct source-owner render routes. No numerical '
                 'blend, reservation, metric recipe or gate changes. Evidence: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/Pareto owner routing contracts prepared; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 prepare private source-owner routing contracts',
           'Verify and first-submit blend-plan-routing-check-v23 on Kaggle; collect original F0 and blend reports. Route only never-submitted render reservations after the new contracts pass. Freeze unique request ownership before scoring.',
           [dest / 'receipt.json', dest / Path(__file__).name, folder, doc,
            'src/sonic_panel/blend_parallel_render.py', 'tests/v23/test_blend_parallel_render.py'])
print(json.dumps(record), flush=True)
